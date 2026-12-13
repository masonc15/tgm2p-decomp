import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from c_prefix import PrefixError, compile_prefix, validate_prefix


def words(*xs):
    return b''.join(x.to_bytes(2, 'big') for x in xs)


class PrefixValidationTests(unittest.TestCase):
    def check(self, code, *, compiled=None, end=6, entries=None):
        return validate_prefix(code if compiled is None else compiled, code, 0, end,
                               entries if entries is not None else {0: '_f_0', end: f'_f_{end:x}'})

    def test_cross_boundary_word(self):
        code = words(0x9003, 0x000b, 0x0009, 0x000b, 0x0009, 0x0364)
        self.assertEqual(self.check(code), [dict(pc=0, target=10, size=2, value='0364')])

    def test_cross_boundary_long(self):
        code = words(0xd102, 0x000b, 0x0009, 0x000b, 0x0009, 0xffff, 0x0606, 0x475a)
        self.assertEqual(self.check(code)[0]['value'], '0606475a')

    def test_changed_prefix_rejected(self):
        code = words(0xe000, 0x000b, 0x0009, 0xffff)
        with self.assertRaisesRegex(PrefixError, 'differs from ROM'):
            self.check(code, compiled=words(0xe001) + code[2:])

    def test_changed_discarded_pool_rejected(self):
        code = words(0x9003, 0x000b, 0x0009, 0x000b, 0x0009, 0x0364)
        with self.assertRaisesRegex(PrefixError, 'discarded literal differs'):
            self.check(code, compiled=code[:-2] + words(0x0365))

    def test_missing_pool_rejected(self):
        code = words(0x9003, 0x000b, 0x0009, 0xffff, 0xffff, 0x0364)
        with self.assertRaisesRegex(PrefixError, 'outside compiled context'):
            self.check(code, compiled=code[:6])

    def test_cut_inside_function_rejected(self):
        code = words(0xe000, 0x000b, 0x0009, 0xffff)
        with self.assertRaisesRegex(PrefixError, 'function boundaries'):
            self.check(code, entries={0: '_f_0'})

    def test_complete_function_code_range_accepts_only_reachable_body(self):
        code = words(0x000b, 0x0009, 0xffff)
        proofs = []
        self.assertEqual(validate_prefix(code, code, 0, 4, {0: '_f_0'},
                                         function_code_range=True,
                                         function_code_proofs=proofs), [])
        self.assertEqual(proofs[0]['instruction_pcs'], [0])
        self.assertEqual(proofs[0]['delay_slots'], [dict(pc=2, owners=[0])])
        self.assertTrue(proofs[0]['complete_single_entry'])

        with self.assertRaisesRegex(PrefixError, 'not completely reachable'):
            validate_prefix(code, code, 0, 6, {0: '_f_0'},
                            function_code_range=True)

    def test_complete_function_code_range_rejects_early_fallthrough_cut(self):
        code = words(0xe000, 0xe101, 0xffff)
        with self.assertRaisesRegex(PrefixError, 'falls through retained end'):
            validate_prefix(code, code, 0, 4, {0: '_f_0'},
                            function_code_range=True)

    def test_shared_pool_requires_complete_ownership(self):
        # Two routines, one alignment halfword, two longs, then the next entry.
        data = words(0xd103, 0x000b, 9, 0xd203, 9, 0x000b, 9, 0xffff, 1, 2, 3, 4, 0x000b, 9)
        roots = {0: '_f_0', 6: '_f_6', 24: '_f_18'}
        pools, code = [], []

        def check(blob=data, rom=None, entries=roots, bounds=(6, 14), **kw):
            return validate_prefix(blob, blob if rom is None else rom, 0, 24, entries,
                                   shared_pool=bounds, pool_proofs=pools,
                                   function_code_proofs=code, **kw)

        self.assertEqual(check(), [])
        self.assertEqual([d['target'] for d in pools[0]['loads']], [16, 20])
        self.assertEqual(code[0]['end'], 14)
        pools.clear()
        code.clear()
        for pc, value, reason in [(0, 0xd104, 'unreferenced'), (0, 9, 'both code'),
                                  (6, 9, 'both code'), (6, 0x9003, 'long loads'),
                                  (6, 0xd204, 'long loads'), (14, 0, 'alignment fill'),
                                  (10, 9, 'falls through'), (10, 0xa001, 'control-flow exit'),
                                  (0, 0x8906, 'control-flow exit'), (12, 0x000b, 'delay slot')]:
            with self.subTest(pc=pc, value=value), self.assertRaisesRegex(PrefixError, reason):
                check(data[:pc] + words(value) + data[pc + 2:])
        for off in range(14, 24):
            with self.assertRaisesRegex(PrefixError, 'differs from ROM'):
                check(data[:off] + bytes([data[off] ^ 1]) + data[off + 1:], rom=data)
        for entries in ({**roots, 16: '_f_10'}, {**roots, 24: '_f_16'}, {0: '_f_0', 6: '_f_6'}):
            with self.assertRaises(PrefixError):
                check(entries=entries)
        for bounds in [(6, 12), (6, 16), (6, 15), (4, 14), (6, 24)]:
            with self.assertRaises(PrefixError):
                check(bounds=bounds)
        with self.assertRaisesRegex(PrefixError, 'ordinary and complete-code'):
            check(guarded_switches=True)
        self.assertEqual((pools, code), ([], []))

    def test_shared_pool_header_is_range_scoped(self):
        import build
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / 'unit.c'
            src.write_text('/* shared-pool: 0x100,0x106,0x10e */')
            self.assertEqual(build.c_shared_pool(src, 0x100), (0x106, 0x10e))
            self.assertIsNone(build.c_shared_pool(src, 0x106))
            for marker in ('0x100', '0x100,0x101,0x10e', '0x100,0x100,0x10e',
                           '0x100,0x106,0x10e shared-pool: 0x100,0x106,0x10e'):
                src.write_text(f'/* shared-pool: {marker} */')
                with self.assertRaises(ValueError):
                    build.c_shared_pool(src, 0x100)

    def test_delay_slot_literal_rejected(self):
        code = words(0x000b, 0x9000, 0xffff, 0x1234)
        with self.assertRaisesRegex(PrefixError, 'delay-slot'):
            self.check(code, end=4)

    def test_indirect_jump_rejected(self):
        with self.assertRaisesRegex(PrefixError, 'indirect jump'):
            self.check(words(0x412b, 0x0009, 0xffff, 0xffff))

    def test_mova_rejected(self):
        with self.assertRaisesRegex(PrefixError, 'MOVA'):
            self.check(words(0xc701, 0x000b, 0x0009, 0xffff))

    def test_control_transfer_in_slot_rejected(self):
        with self.assertRaisesRegex(PrefixError, 'control transfer'):
            self.check(words(0x000b, 0x000b, 0x0009, 0xffff))

    def test_conditional_reaches_both_literal_loads(self):
        code = words(0x8902, 0x9005, 0xa001, 0x0009, 0x9104, 0x000b, 0x0009,
                     0x000b, 0x1234, 0xffff, 0x5678)
        self.assertEqual([v['target'] for v in self.check(code, end=14)], [16,20])

    def test_unknown_exit_rejected(self):
        code = words(0xa004, 0x0009, 0x0009, 0xffff, 0xffff, 0xffff, 0xffff)
        with self.assertRaisesRegex(PrefixError, 'unverified control-flow exit'):
            self.check(code)

    def test_misplaced_context_function_rejected(self):
        code = words(0xa001, 0x0009, 0x0009, 0x000b, 0x0009)
        with self.assertRaisesRegex(PrefixError, 'unverified control-flow exit'):
            self.check(code, entries={0: '_f_0', 6: '_f_8'})

    def test_verified_context_tailcall_allowed(self):
        code = words(0xa001, 0x0009, 0x0009, 0x000b, 0x0009)
        self.assertEqual(self.check(code), [])

    def test_unreachable_pool_not_decoded_as_code(self):
        code = words(0x000b, 0x0009, 0xc700, 0x412b, 0xffff)
        self.assertEqual(self.check(code, end=8), [])

    def middle(self, compiled=None, entries=None, context_start=0):
        code = words(0xe001, 0x000b, 0x0009, 0xbffb, 0x0009,
                     0x9003, 0x000b, 0x0009, 0xffff, 0xffff, 0x1234)
        return validate_prefix(code if compiled is None else compiled, code, 6, 16,
                               entries if entries is not None else
                               {0: '_f_0', 6: '_f_6', 16: '_f_10'},
                               context_start=context_start)

    def test_middle_range_verifies_backward_call_and_tail_literal(self):
        self.assertEqual(self.middle(), [dict(pc=10, target=20, size=2, value='1234')])

    def test_middle_range_ignores_unused_preceding_draft_bytes(self):
        code = words(0xe002, 0x000b, 0x0009, 0xbffb, 0x0009,
                     0x9003, 0x000b, 0x0009, 0xffff, 0xffff, 0x1234)
        self.assertEqual(len(self.middle(compiled=code)), 1)

    def test_middle_changed_retained_bytes_rejected(self):
        code = words(0xe001, 0x000b, 0x0009, 0xbffa, 0x0009,
                     0x9003, 0x000b, 0x0009, 0xffff, 0xffff, 0x1234)
        with self.assertRaisesRegex(PrefixError, 'differs from ROM'):
            self.middle(compiled=code)

    def test_middle_changed_external_literal_rejected(self):
        code = words(0xe001, 0x000b, 0x0009, 0xbffb, 0x0009,
                     0x9003, 0x000b, 0x0009, 0xffff, 0xffff, 0x1235)
        with self.assertRaisesRegex(PrefixError, 'discarded literal differs'):
            self.middle(compiled=code)

    def test_middle_misplaced_backward_call_entry_rejected(self):
        with self.assertRaisesRegex(PrefixError, 'unverified control-flow exit'):
            self.middle(entries={0: '_f_2', 6: '_f_6', 16: '_f_10'})

    def test_middle_invalid_context_origin_rejected(self):
        for origin in (-2, 1, 8):
            with self.subTest(origin=origin), self.assertRaisesRegex(PrefixError, 'context'):
                self.middle(context_start=origin)

    def test_middle_truncated_context_rejected(self):
        with self.assertRaisesRegex(PrefixError, 'shorter than prefix'):
            self.middle(compiled=words(0xe001, 0x000b, 0x0009, 0xbffb, 0x0009))

    def test_middle_indirect_jump_still_rejected(self):
        code = words(0x000b, 0x0009, 0x432b, 0x0009)
        with self.assertRaisesRegex(PrefixError, 'indirect jump'):
            validate_prefix(code, code, 4, 8, {4: '_f_4'}, context_start=0)


@unittest.skipUnless(os.environ.get('PREFIX_COMPILE_TESTS') == '1', 'requires nuada SHC/binutils')
class PrefixCompileTests(unittest.TestCase):
    def run_case(self, filename, start, end, mutation=None, context_start=None,
                 literal_tail_calls=False, canonical_functions=None, leaf_argument_tails=False,
                 function_code_range=False, genuine_rodata=False, boot_rom_tails=False,
                 shared_pool=None, field_flag_tails=False):
        import build
        from elftools.elf.elffile import ELFFile
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            source = (build.ROOT / 'src' / filename).read_text()
            if mutation:
                old, new = mutation
                self.assertIn(old, source)
                source = source.replace(old, new, 1)
            src = td / 'case.c'
            src.write_text(source)
            obj = td / 'kept.o'
            compile_prefix(src, obj, start, end, rom=build.fn.ROM, shcc=build.SHCC,
                           version=build.SHC_VERSION, flags=build.c_flags(src),
                           symbols=build.read_symbols(), assembler=build.AS,
                           context_start=context_start,
                           function_code_range=function_code_range, shared_pool=shared_pool,
                           **(dict(genuine_rodata=build.c_genuine_rodata(src)) if genuine_rodata else {}),
                           **(dict(boot_functions=build.reviewed_boot_functions()) if boot_rom_tails else {}),
                           **(dict(leaf_argument_tails=True) if leaf_argument_tails else {}),
                           **(dict(field_flag_tails=True) if field_flag_tails else {}),
                           **(dict(literal_tail_calls=True,
                                   canonical_functions=(build.reviewed_tail_functions() if canonical_functions is None
                                                        else canonical_functions))
                              if literal_tail_calls else {}))
            with obj.open('rb') as f:
                elf = ELFFile(f)
                self.assertEqual(elf.get_section_by_name('.text').data(), build.fn.ROM[start:end])
                names = {s.name for s in elf.get_section_by_name('.symtab').iter_symbols()}
            return names, json.loads(obj.with_suffix('.prefix.json').read_text())

    def test_ready_go_and_input_rotation_complete_unit(self):
        import build
        import hashlib
        names, manifest = self.run_case('field_7c08.c', 0x7c08, 0x7f38)
        self.assertEqual(manifest['functions'], ['_f_7c08'])
        self.assertIn('_f_7c08', names)
        self.assertEqual(manifest['kept_bytes'], 816)
        self.assertEqual(manifest['context_bytes'], 816)
        self.assertEqual(manifest['context_sha256'],
                         hashlib.sha256(build.fn.ROM[0x7c08:0x7f38]).hexdigest())
        self.assertFalse(manifest['literal_dependencies'])

    def test_ready_go_rejects_changed_schedule_index_and_rotation(self):
        for old, new, address in [
                ('if ((global = &g_6064880, f->mode) & 8)',
                 'global = &g_6064880; if (f->mode & 8)', 0x7c18),
                ('if (0) idx = id + id;', '', 0x7ec4),
                ('rotation + 3', 'rotation + 2', 0x7ef1)]:
            with self.subTest(old=old), self.assertRaisesRegex(
                    PrefixError, f'differs from ROM at {address:#x}'):
                self.run_case('field_7c08.c', 0x7c08, 0x7f38, mutation=(old, new))

    def test_settings_object_test_has_an_exact_complete_context(self):
        import build
        import hashlib
        names, manifest = self.run_case(
            'settings_reset_9c0c.c', 0xa608, 0xacdc,
            context_start=0x9c0c, genuine_rodata=True,
            literal_tail_calls=True, boot_rom_tails=True)
        self.assertEqual(manifest['functions'], ['_f_a608'])
        self.assertIn('_f_a608', names)
        self.assertNotIn('_f_a5d4', names)
        self.assertNotIn('_f_acdc', names)
        self.assertEqual(manifest['kept_bytes'], 1748)
        self.assertEqual(manifest['context_bytes'], 19268)
        self.assertEqual(manifest['context_sha256'],
                         hashlib.sha256(build.fn.ROM[0x9c0c:0xe750]).hexdigest())
        data = manifest['genuine_rodata']
        self.assertEqual((data['vma'], data['rom'], data['size']),
                         (0x603290c, 0x330ac, 2402))
        self.assertEqual(data['sha256'],
                         hashlib.sha256(build.fn.ROM[0x330ac:0x33a0e]).hexdigest())

    def test_settings_object_test_rejects_changed_exit_and_text(self):
        for before, after, error in [
                ('g_6061944 = 125;', 'g_6061944 = 124;', 'differs from ROM at 0xacbf'),
                ('ObjDt No.', 'ObjDT No.', r'genuine \.rodata differs from ROM')]:
            with self.subTest(before=before), self.assertRaisesRegex(PrefixError, error):
                self.run_case('settings_reset_9c0c.c', 0xa608, 0xacdc,
                              context_start=0x9c0c, genuine_rodata=True,
                              literal_tail_calls=True, boot_rom_tails=True,
                              mutation=(before, after))

    def test_settings_helpers_keep_readonly_predecessor_context_outside_package(self):
        names, reset = self.run_case('settings_reset_9c0c.c', 0xb2f4, 0xb352,
                                     context_start=0x9c0c, literal_tail_calls=True,
                                     genuine_rodata=True, boot_rom_tails=True)
        self.assertEqual(reset['functions'], ['_f_b2f4'])
        self.assertIn('_f_b2f4', names)
        self.assertNotIn('_f_af8c', names)
        self.assertNotIn('_f_b352', names)
        self.assertEqual(reset['kept_bytes'], 94)
        self.assertEqual(reset['context_bytes'], 19268)
        self.assertEqual(reset['discarded_readonly_sections'], [
            dict(name='.rodata', size=2402)])
        self.assertEqual(len(reset['literal_dependencies']), 2)

        names, copy = self.run_case('settings_reset_9c0c.c', 0xb352, 0xb36e,
                                    context_start=0x9c0c, literal_tail_calls=True,
                                    genuine_rodata=True, boot_rom_tails=True)
        self.assertEqual(copy['functions'], ['_f_b352'])
        self.assertIn('_f_b352', names)
        self.assertNotIn('_f_b2f4', names)
        self.assertNotIn('_f_b36e', names)
        self.assertEqual(copy['kept_bytes'], 28)
        self.assertEqual(copy['discarded_readonly_sections'], [
            dict(name='.rodata', size=2402)])
        self.assertEqual(copy['literal_dependencies'], [
            dict(pc=0xb354, target=0xb3b8, size=4, value='06032b6a'),
            dict(pc=0xb358, target=0xb3b0, size=4, value='06060034')])

    def test_settings_checksum_is_complete_function_code_range(self):
        names, manifest = self.run_case(
            'settings_reset_9c0c.c', 0xb36e, 0xb39a,
            context_start=0x9c0c, literal_tail_calls=True,
            function_code_range=True)
        self.assertEqual(manifest['functions'], ['_f_b36e'])
        self.assertIn('_f_b36e', names)
        self.assertEqual(manifest['kept_bytes'], 44)
        self.assertTrue(manifest['function_code_range'])
        proof = manifest['function_code_proofs'][0]
        self.assertEqual((proof['start'], proof['end']), (0xb36e, 0xb39a))
        self.assertEqual(len(proof['instruction_pcs']), 20)
        self.assertEqual(proof['delay_slots'], [
            dict(pc=0xb38e, owners=[0xb38c]),
            dict(pc=0xb398, owners=[0xb396]),
        ])
        tail = manifest['tail_proofs'][0]
        self.assertEqual(tail['proof_kind'], 'complete_function_code_tail')
        self.assertEqual((tail['load_pc'], tail['jump_pc'], tail['literal']),
                         (0xb390, 0xb396, 0xb3bc))
        self.assertEqual(tail['symbol'], '_f_3036e')

        with self.assertRaisesRegex(PrefixError, '(crosses prefix boundary|not completely reachable)'):
            self.run_case('settings_reset_9c0c.c', 0xb36e, 0xb398,
                          context_start=0x9c0c, literal_tail_calls=True,
                          function_code_range=True)

        with self.assertRaisesRegex(PrefixError, 'discarded literal differs'):
            self.run_case('settings_reset_9c0c.c', 0xb36e, 0xb39a,
                          ('\tf_3036e();', '\tf_2f36e();'),
                          context_start=0x9c0c, literal_tail_calls=True,
                          function_code_range=True)

    def test_settings_combined_pool_preserves_tail_and_both_owners(self):
        args = dict(context_start=0x9c0c, literal_tail_calls=True,
                    genuine_rodata=True, boot_rom_tails=True)
        def run(**kwargs):
            return self.run_case('settings_reset_9c0c.c', 0xacdc, 0xb3c0, **args, **kwargs)
        bounds = (0xb36e, 0xb39a)
        names, manifest = run(shared_pool=bounds)
        self.assertIn('_f_b36e', names)
        self.assertNotIn('_f_b3c0', names)
        self.assertEqual(manifest['literal_dependencies'], [])
        self.assertEqual(manifest['function_code_proofs'][0]['end'], 0xb39a)
        loads = manifest['shared_pool']['loads']
        self.assertEqual([r['pc'] for r in loads], [
            0xb250, 0xb258, 0xb260, 0xb272, 0xb27c, 0xb29e, 0xb2a4, 0xb2b2,
            0xb2c6, 0xb2f8, 0xb31c, 0xb354, 0xb358, 0xb374, 0xb390])
        self.assertEqual({r['target'] for r in loads}, set(range(0xb39c, 0xb3c0, 4)))
        tail, = [t for t in manifest['tail_proofs'] if t['jump_pc'] == 0xb396]
        self.assertEqual((tail['proof_kind'], tail['symbol'], tail['literal']),
                         ('complete_function_code_tail', '_f_3036e', 0xb3bc))
        with self.assertRaisesRegex(PrefixError, 'unproven literal tail'):
            run()
        with self.assertRaisesRegex(PrefixError, 'noncanonical literal tail'):
            run(shared_pool=bounds, canonical_functions={})
        with self.assertRaisesRegex(PrefixError, 'differs from ROM'):
            run(shared_pool=bounds, mutation=('\tf_3036e();', '\tf_2f36e();'))

    def test_complete_board_and_cross_range_reads(self):
        import build
        import hashlib
        src = 'board_255dc.c'
        roots = [0x255dc, 0x25658, 0x257f8, 0x25806, 0x25938, 0x259bc, 0x259ea,
                 0x25f6e, 0x25fde, 0x26098, 0x26156, 0x2616a, 0x2622c, 0x26264, 0x2631a]
        names, full = self.run_case(src, 0x255dc, 0x2635c)
        self.assertEqual(set(full['functions']), {f'_f_{addr:x}' for addr in roots})
        self.assertTrue(set(full['functions']) <= names)
        self.assertEqual((full['kept_bytes'], full['context_bytes']), (3456, 3456))
        self.assertEqual(full['prefix_sha256'],
                         '1adabfc85758c5e0e91c508a502a21105866e5bb483c382840b44498559e4df2')
        self.assertEqual(full['literal_dependencies'], [])
        for start, end, reads in [
                (0x255dc, 0x259ea, [(0x2593c, 0x25a74, 2), (0x2593e, 0x25a70, 2),
                                    (0x25940, 0x25a78, 4), (0x25944, 0x25a72, 2),
                                    (0x259bc, 0x25a7c, 4), (0x259c6, 0x25a80, 4),
                                    (0x259c8, 0x25a8c, 4), (0x259d0, 0x25a88, 4),
                                    (0x259d4, 0x25a84, 4)]),
                (0x25f6e, 0x26264, [(0x26238, 0x26354, 4)]),
                (0x26264, 0x2631a, [(0x2626c, 0x26352, 2), (0x26270, 0x26358, 4),
                                    (0x262b4, 0x26352, 2), (0x262bc, 0x26358, 4),
                                    (0x262c0, 0x26354, 4)]),
                (0x2631a, 0x2635c, [])]:
            with self.subTest(start=hex(start)):
                _, part = self.run_case(src, start, end, context_start=0x255dc)
                self.assertEqual(set(part['functions']),
                                 {f'_f_{addr:x}' for addr in roots if start <= addr < end})
                self.assertEqual(part['kept_bytes'], end - start)
                self.assertEqual(part['context_sha256'], full['prefix_sha256'])
                self.assertEqual(part['prefix_sha256'],
                                 hashlib.sha256(build.fn.ROM[start:end]).hexdigest())
                self.assertEqual(part['literal_dependencies'], [
                    dict(pc=pc, target=target, size=size, value=build.fn.ROM[target:target+size].hex())
                    for pc, target, size in reads])

    def test_board_rejects_changed_slot_read_cursor_or_duration(self):
        deletion = ('first_slot = *&f->a24[0];', '')
        with self.assertRaisesRegex(PrefixError, 'compiled context shorter than prefix'):
            self.run_case('board_255dc.c', 0x255dc, 0x2635c, mutation=deletion)
        with self.assertRaisesRegex(PrefixError, 'differs from ROM at 0x26239'):
            self.run_case('board_255dc.c', 0x25f6e, 0x26264, context_start=0x255dc,
                          mutation=deletion)
        for old, new, address in [
                ('first_slot = *&f->a24[0];', 'first_slot = f->a24[0];', 0x262b2),
                ('first_slot = *&f->a24[0];', 'first_slot = *&f->a56[0];', 0x262bf),
                ('e = ae;\n\tg_60ad228[id].l20 = 0;',
                 'g_60ad228[id].l20 = 0;\n\te = ae;', 0x262d8),
                ('e->a->w6 * e->n;', 'e->a->w4 * e->n;', 0x262e7)]:
            with self.subTest(old=old), self.assertRaisesRegex(
                    PrefixError, f'differs from ROM at {address:#x}'):
                self.run_case('board_255dc.c', 0x255dc, 0x2635c, mutation=(old, new))

    def test_shuffle_whole_unit_and_pool_ownership(self):
        names, full = self.run_case('shuffle_21d94.c', 0x21d94, 0x2261c)
        self.assertEqual(full['functions'], ['_f_21d94', '_f_225e4'])
        self.assertTrue(set(full['functions']) <= names)
        self.assertEqual((full['kept_bytes'], full['context_bytes']), (2184, 2184))
        self.assertEqual(full['prefix_sha256'],
                         'cce7101eacf0d2cf492a17e452e69e1f70b1e4971552fc5c73092356abace147')
        self.assertEqual(full['literal_dependencies'], [])

        # Prove the mixed word and long pool from the two original entries.
        names, head = self.run_case('shuffle_21d94.c', 0x21d94, 0x225e4)
        self.assertEqual(head['functions'], ['_f_21d94'])
        self.assertNotIn('_f_225e4', names)
        self.assertEqual(head['kept_bytes'], 2128)
        self.assertEqual(head['literal_dependencies'], [
            dict(pc=0x22560, target=0x225fa, size=2, value='00df'),
            dict(pc=0x22564, target=0x225fc, size=2, value='0314'),
            dict(pc=0x2257c, target=0x225fe, size=2, value='00de'),
            dict(pc=0x22580, target=0x22600, size=2, value='0316'),
            dict(pc=0x225b8, target=0x22608, size=4, value='00068490'),
            dict(pc=0x225ba, target=0x22602, size=2, value='00b2'),
            dict(pc=0x225bc, target=0x2260c, size=4, value='0602a7de'),
            dict(pc=0x225c2, target=0x22610, size=4, value='00068550'),
            dict(pc=0x225c4, target=0x22604, size=2, value='00b3'),
            dict(pc=0x225c6, target=0x2260c, size=4, value='0602a7de'),
            dict(pc=0x225cc, target=0x22606, size=2, value='0128'),
        ])
        _, copy = self.run_case('shuffle_21d94.c', 0x225e4, 0x225fa,
                                context_start=0x21d94, function_code_range=True)
        reads = head['literal_dependencies'] + copy['literal_dependencies']
        covered = {b for ld in reads for b in range(ld['target'], ld['target'] + ld['size'])}
        self.assertEqual(covered, set(range(0x225fa, 0x2261c)))

    def test_shuffle_rejects_changed_order_groups_and_coordinates(self):
        for old, new, address in [
                ('if (0) order[0] = 0;', '', 0x21f4e),
                ('if (0) { pos[i] = 13; y = 2; }', '', 0x21ee2),
                ('if (q == p) continue;', 'if (q != p) continue;', 0x21f4a),
                ('f_2e6fc(15);', 'f_2e6fc(14);', 0x21edd),
                ('y += 3;', 'y += 7;', 0x221fd),
                ('gap[n] + y;', 'gap[n] - y;', 0x22237),
                ('ROWY(f, 21);', 'ROWY(f, 20);', 0x222b9),
                ('f->width / 2 * 8 + 24;', 'f->width / 2 * 8 + 26;', 0x22343)]:
            with self.subTest(old=old), self.assertRaisesRegex(
                    PrefixError, f'differs from ROM at {address:#x}'):
                self.run_case('shuffle_21d94.c', 0x21d94, 0x2261c, mutation=(old, new))

    def test_shuffle_copy_uses_genuine_context_and_exact_external_literals(self):
        names, manifest = self.run_case(
            'shuffle_21d94.c', 0x225e4, 0x225fa,
            context_start=0x21d94, function_code_range=True)
        self.assertEqual(manifest['functions'], ['_f_225e4'])
        self.assertIn('_f_225e4', names)
        self.assertNotIn('_f_21d94', names)
        self.assertEqual(manifest['kept_bytes'], 22)
        self.assertEqual(manifest['context_bytes'], 2184)
        self.assertTrue(manifest['function_code_range'])
        self.assertEqual(manifest['literal_dependencies'], [
            dict(pc=0x225e8, target=0x22614, size=4, value='06035670'),
            dict(pc=0x225ec, target=0x22618, size=4, value='060308ec'),
        ])
        proof = manifest['function_code_proofs'][0]
        self.assertEqual((proof['start'], proof['end']), (0x225e4, 0x225fa))
        self.assertTrue(proof['complete_single_entry'])
        self.assertFalse(proof['falls_through_end'])

        with self.assertRaisesRegex(PrefixError, 'discarded literal differs'):
            self.run_case(
                'shuffle_21d94.c', 0x225e4, 0x225fa,
                ('\tx = g_6035670;', '\tx = *(const struct s76 *)&g_6035618;'),
                context_start=0x21d94, function_code_range=True)

    def test_weighted_item_unit_includes_both_callbacks(self):
        names, manifest = self.run_case('item_8164.c', 0x7fa0, 0x81cc,
                                        literal_tail_calls=True, field_flag_tails=True)
        self.assertEqual(manifest['functions'], ['_f_7fa0', '_f_8156', '_f_8164'])
        self.assertTrue(set(manifest['functions']).issubset(names))
        self.assertNotIn('_f_81cc', names)
        self.assertEqual(manifest['kept_bytes'], 556)
        self.assertEqual(manifest['context_bytes'], 556)
        self.assertEqual(manifest['context_sha256'],
                         'c640bca694c4983b1515bc92910c00c7df5dc8afd12e7afb60b6b71ff3e98b10')
        self.assertEqual([(t['proof_kind'], t['target_rom']) for t in manifest['tail_proofs']],
                         [('field_flag_tail', 0x21d94)])

    def test_weighted_item_rejects_threshold_draw_or_pool_mutation(self):
        for old, new, addr in [
                ('pick = 50;', 'pick = 49;', '0x80dd'),
                ('acc >= pick', 'acc > pick', '0x810d'),
                ('f_2beca(4750)', 'f_2beca(4749)', '0x8199'),
                ('0xfffdbfff', '0xfffdbffe', '0x81c3')]:
            with self.subTest(addr=addr):
                with self.assertRaisesRegex(PrefixError, 'differs from ROM at ' + addr):
                    self.run_case('item_8164.c', 0x7fa0, 0x81cc, mutation=(old, new),
                                  literal_tail_calls=True, field_flag_tails=True)

    def test_item_callback_middle_range_uses_genuine_context(self):
        names, manifest = self.run_case('item_8164.c', 0x8164, 0x81cc, context_start=0x7fa0)
        self.assertIn('_f_8164', names)
        self.assertNotIn('_f_7fa0', names)
        self.assertNotIn('_f_8156', names)
        self.assertEqual(manifest['kept_bytes'], 104)
        self.assertEqual(manifest.get('tail_proofs', []), [])

    def test_gfx_callback_middle_range_uses_genuine_context(self):
        names, manifest = self.run_case('gfx_2ab56.c', 0x2ab56, 0x2ac4c, context_start=0x2a0d4)
        exports = {'_f_2ab56', '_f_2abce', '_f_2abd6', '_f_2abde'}
        self.assertEqual(set(manifest['functions']), exports)
        self.assertTrue(exports.issubset(names))
        self.assertNotIn('_f_2a0d4', names)
        self.assertEqual(manifest['kept_bytes'], 246)
        self.assertEqual(manifest['literal_dependencies'], [])
        self.assertEqual(manifest.get('tail_proofs', []), [])

    def test_complete_ranking_code(self):
        src = 'rankcode_238fc.c'
        names, proof = self.run_case(src, 0x238fc, 0x23f08)
        self.assertTrue({'_f_238fc', '_f_23e3e'} <= names)
        self.assertEqual(proof['functions'], ['_f_238fc', '_f_23e3e'])
        self.assertEqual(proof['context_bytes'], 1548)
        self.assertEqual(proof['kept_bytes'], 1548)
        self.assertEqual(proof['context_sha256'],
                         'b74e4d167b8294e12e8e736c82ba4f69d4300f506b25ce66f3fc0519f10d3665')
        self.assertEqual(proof['literal_dependencies'], [])
        self.assertFalse(proof.get('tail_proofs'))
        _, draw = self.run_case(src, 0x23e3e, 0x23f08, context_start=0x238fc)
        self.assertEqual(draw['functions'], ['_f_23e3e'])
        self.assertEqual(draw['kept_bytes'], 202)
        self.assertEqual(draw['context_sha256'], proof['context_sha256'])
        self.assertEqual(draw['literal_dependencies'], [])

    def test_ranking_code_rejects_ring_checksum_mode_and_drawing_changes(self):
        closure = ('ring = &g_6077608.nodes;\n'
                   '\tg_6077608.nodes[15].next = &(*ring)[0];')
        for old, new, address in [
                (closure, 'g_6077608.nodes[15].next = g_6077608.nodes;', '0x239d8'),
                ('r = f_2beca(32);', 'r = f_2beca(31);', '0x239f3'),
                ('/* k still holds w38a here, as in the ROM */', 'k = 1;', '0x23901'),
                ('x = x + 10;', 'x += 10;', '0x23e42')]:
            with self.subTest(old=old), self.assertRaisesRegex(
                    PrefixError, 'differs from ROM at ' + address):
                self.run_case('rankcode_238fc.c', 0x238fc, 0x23f08, mutation=(old, new))
        for old, new in [('i = i + 1', 'i++'), ('sum += c[2]', 'sum += c[1]')]:
            with self.subTest(old=old), self.assertRaisesRegex(
                    PrefixError, 'prefix must start/end at contextual function boundaries'):
                self.run_case('rankcode_238fc.c', 0x238fc, 0x23f08, mutation=(old, new))

    def test_complete_rankcode_splice(self):
        names, proof = self.run_case('rankcode_splice_238a8.c', 0x238a8, 0x238fc)
        self.assertIn('_f_238a8', names)
        self.assertEqual(proof['functions'], ['_f_238a8'])
        self.assertEqual(proof['kept_bytes'], 84)
        self.assertEqual(proof['context_bytes'], 84)
        self.assertEqual(proof['context_sha256'],
                         '5253e4e52141c5be45733b31b9c797d435419c5cf67cbc7cd9f31f4c2868e5cc')
        self.assertEqual(proof['literal_dependencies'], [])
        self.assertFalse(proof.get('tail_proofs'))

    def test_rankcode_splice_rejects_base_width_and_link_changes(self):
        for old, new, address in [
                ('register int n', 'int n', '0x238a8'),
                ('(&g_6077608[0].v)', 'g_6077608', '0x238a8'),
                ('(unsigned char)', '(unsigned short)', '0x238c3'),
                ('g_6077608[13]', 'g_6077608[12]', '0x238bf')]:
            with self.subTest(old=old), self.assertRaisesRegex(
                    PrefixError, 'differs from ROM at ' + address):
                self.run_case('rankcode_splice_238a8.c', 0x238a8, 0x238fc, mutation=(old, new))

    def test_complete_palette_blend_and_task_setter(self):
        names, proof = self.run_case('gfxblend_2ac4c.c', 0x2ac4c, 0x2afc0)
        self.assertEqual(proof['functions'], ['_f_2ac4c', '_f_2af5e'])
        self.assertTrue(set(proof['functions']).issubset(names))
        self.assertEqual(proof['kept_bytes'], 884)
        self.assertEqual(proof['context_bytes'], 884)
        self.assertEqual(proof['context_sha256'],
                         'e170af49459860770d200df9d69a71f6e484a98ce3a93c3fd21b2c9d8241fc45')
        self.assertEqual(proof['literal_dependencies'], [])
        self.assertFalse(proof.get('tail_proofs'))
        names, proof = self.run_case('gfxblend_2ac4c.c', 0x2af5e, 0x2afc0, context_start=0x2ac4c)
        self.assertEqual(proof['functions'], ['_f_2af5e'])
        self.assertIn('_f_2af5e', names)
        self.assertNotIn('_f_2ac4c', names)
        self.assertEqual(proof['kept_bytes'], 98)
        self.assertEqual(proof['literal_dependencies'], [])

    def test_palette_blend_rejects_allocation_channel_base_and_stride_changes(self):
        for old, new, address in [
                ('register long b', 'long b', '0x2ac94'),
                ('register unsigned char n =', 'unsigned char n =', '0x2ac94'),
                ('0xfc000000', '0xf8000000', '0x2ad52'),
                ('0xfc0000;', '0xf80000;', '0x2ad52'),
                ('0xfc00;', '0xf800;', '0x2ad90'),
                ('0x24040000', '0x24040040', '0x2afb3'),
                ('s1 += 16;', 's1 += 15;', '0x2af37'),
                ('s2 += 16;', 's2 += 15;', '0x2af45')]:
            with self.subTest(old=old), self.assertRaisesRegex(
                    PrefixError, 'differs from ROM at ' + address):
                self.run_case('gfxblend_2ac4c.c', 0x2ac4c, 0x2afc0, mutation=(old, new))

    def test_gfx_blend_task_setter_retains_only_real_callback(self):
        names, manifest = self.run_case('fixtures/gfxblend_2af5e.c', 0x2af5e, 0x2afc0,
                                        context_start=0x2ac4c)
        self.assertEqual(manifest['functions'], ['_f_2af5e'])
        self.assertIn('_f_2af5e', names)
        self.assertNotIn('_f_2ac4c', names)
        self.assertEqual(manifest['kept_bytes'], 98)
        self.assertEqual(manifest['context_bytes'], 884)
        self.assertEqual(manifest['literal_dependencies'], [])
        self.assertEqual(manifest.get('tail_proofs', []), [])
        with self.assertRaisesRegex(PrefixError, 'differs from ROM'):
            self.run_case('fixtures/gfxblend_2af5e.c', 0x2ac4c, 0x2afc0,
                          context_start=0x2ac4c)

    def test_board_setters_use_genuine_toggle_pool_context(self):
        names, manifest = self.run_case('fixtures/board_setters_2774a.c', 0x2774a, 0x277d0,
                                        context_start=0x276e8)
        exports = ['_f_2774a', '_f_2775c', '_f_2776e', '_f_27780',
                   '_f_27792', '_f_277ac', '_f_277be']
        self.assertEqual(manifest['functions'], exports)
        self.assertTrue(set(exports).issubset(names))
        self.assertNotIn('_f_276e8', names)
        self.assertNotIn('_f_277d0', names)
        self.assertNotIn('_f_27862', names)
        self.assertEqual(manifest['kept_bytes'], 134)
        self.assertEqual(manifest['context_bytes'], 476)
        self.assertEqual(len(manifest['literal_dependencies']), 14)
        self.assertEqual(manifest.get('tail_proofs', []), [])

    def test_save_statistics_reset_counter_use_real_writer_context(self):
        names, manifest = self.run_case('savestats_211a2.c', 0x211a2, 0x21206,
                                        context_start=0x21170)
        self.assertEqual(manifest['functions'], ['_f_211a2', '_f_211e8'])
        self.assertTrue({'_f_211a2', '_f_211e8'}.issubset(names))
        self.assertNotIn('_f_21170', names)
        self.assertNotIn('_f_21206', names)
        self.assertNotIn('_f_213da', names)
        self.assertEqual(manifest['kept_bytes'], 100)
        self.assertEqual(manifest['context_bytes'], 732)
        self.assertEqual(len(manifest['literal_dependencies']), 8)
        self.assertEqual(manifest.get('tail_proofs', []), [])
        with self.assertRaisesRegex(PrefixError, 'differs from ROM'):
            self.run_case('savestats_211a2.c', 0x21170, 0x21206,
                          context_start=0x21170)

    def test_complete_board_tile_writer(self):
        for start, functions in [(0x27310, ['_f_274c0', '_f_27310', '_f_2733a']),
                                 (0x274c0, ['_f_274c0'])]:
            with self.subTest(start=hex(start)):
                names, proof = self.run_case('fixtures/board_tiles_27310.c', start, 0x2769e,
                                            context_start=0x27310)
                self.assertEqual(proof['functions'], functions)
                self.assertTrue(set(functions) <= names)
                self.assertNotIn('_f_2769e', names)
                self.assertEqual(proof['kept_bytes'], 0x2769e - start)
                self.assertEqual(proof['context_bytes'], 984)
                self.assertEqual(proof['context_sha256'],
                                 'ddbf5357f63ce0d5d0e80fd151fbd5ac9a15013397dce272fb77d2ecc03f5574')
                self.assertEqual(proof['literal_dependencies'], [
                    dict(pc=0x275b8, target=0x276dc, size=2, value='03ff'),
                    dict(pc=0x275c0, target=0x276e0, size=4, value='060305c0'),
                    dict(pc=0x275cc, target=0x276e0, size=4, value='060305c0')])
                self.assertFalse(proof.get('tail_proofs'))

    def test_board_scroll_with_strip_calls(self):
        names, proof = self.run_case('board_redraw_2657c.c', 0x2657c, 0x26cb0,
                                     context_start=0x2657c)
        self.assertEqual(proof['functions'], ['_f_2657c'])
        self.assertIn('_f_2657c', names)
        for other in ('_f_26cb0', '_f_26e18', '_f_26ff0', '_f_2722c'):
            self.assertNotIn(other, names)
        self.assertEqual(proof['kept_bytes'], 1844)
        self.assertEqual(proof['prefix_sha256'],
                         '9a95df95f737cc3ec25b668a3be5844920120f1bfe42bb777c142cdb9c4dd2a4')
        self.assertEqual(proof['literal_dependencies'], [])
        self.assertFalse(proof.get('tail_proofs'))

    def test_board_scroll_rejects_shifted_strip_entries(self):
        for old, new in [('if (0) x = x + px;', ''),
                         ('c = l->w56[k] / 16;', 'c = l->w56[k] >> 4;')]:
            with self.subTest(old=old), self.assertRaisesRegex(
                    PrefixError, '^prefix must start/end at contextual function boundaries$'):
                self.run_case('board_redraw_2657c.c', 0x2657c, 0x26cb0,
                              mutation=(old, new), context_start=0x2657c)

    def test_board_scroll_rejects_changed_origin_steps_and_storage(self):
        for old, new, address in [
                ('f->w16 ? 28 : 20', 'f->w16 ? 27 : 20', '0x26617'),
                ('if (f_26098() && f && f->w16 && f->w6)',
                 'if (f_26098() && f && f->w16)', '0x2659e'),
                ('n16 = n << 4;', 'n16 = n << 3;', '0x266c1'),
                ('if (0) f_26098();', '', '0x26749'),
                ('px, row, py, x);', 'px, row, x, py);', '0x26690'),
                ('if (l->w90[k] == -1)', 'if (l->w90[k] == 1)', '0x26749'),
                ('l->w60[k] >> 4) < -20', 'l->w60[k] >> 4) < -19', '0x26837'),
                ('(-l->l32[k] + l->w60[k]) >> 4) - 2',
                 '(-l->l32[k] + l->w60[k]) >> 4) - 1', '0x269bd'),
                ('cc -= 1;', 'cc -= 2;', '0x26a9b'),
                ('l->w56[k] >> 4) > 14', 'l->w56[k] >> 4) > 13', '0x26c01'),
                ('l->w56[k] %= 16;', 'l->w56[k] %= 8;', '0x26bdd')]:
            with self.subTest(old=old), self.assertRaisesRegex(
                    PrefixError, 'differs from ROM at ' + address):
                self.run_case('board_redraw_2657c.c', 0x2657c, 0x26cb0,
                              mutation=(old, new), context_start=0x2657c)

    def test_board_strip_writers_at_their_original_entries(self):
        for start, end, functions, digest in [
                (0x26cb0, 0x26e18, ['_f_26cb0'],
                 '3096bcd2ee62ca6c9cb22338561b9ccda48166b87221389d482a09dadba13ff7'),
                (0x26e18, 0x26f64, ['_f_26e18'],
                 '8ab5ec80580a9ea7e6e65b20c9c7f1d42984e25edf398d188ec60ea2bc4ae4c8'),
                (0x26cb0, 0x26f64, ['_f_26cb0', '_f_26e18'],
                 '8c4bb428d60cc974a7b3751d790d4ba152632970da44ff79b22b6184c339ec76')]:
            with self.subTest(start=hex(start), end=hex(end)):
                names, proof = self.run_case('board_redraw_2657c.c', start, end,
                                             context_start=0x2657c)
                self.assertEqual(set(proof['functions']), set(functions))
                self.assertTrue(set(functions) <= names)
                self.assertNotIn('_f_2722c', names)
                self.assertEqual(proof['kept_bytes'], end - start)
                self.assertEqual(proof['prefix_sha256'], digest)
                self.assertFalse(proof['literal_dependencies'])
                self.assertFalse(proof.get('tail_proofs'))

    def test_board_strip_writers_reject_changed_coordinates_and_allocation(self):
        for old, new, address in [
                ('l->l32[k] - 32', 'l->l32[k] - 16', '0x26ce3'),
                ('n = -2;', 'n = -3;', '0x26d47'),
                ('ix += ae->a->w4;', 'ix -= ae->a->w4;', '0x26d95'),
                ('off &= 31;', 'off &= 15;', '0x26e38'),
                ('if (0) count = 15;', 'if (0) count = 14;', '0x26e6a'),
                ('if (dx) return;', '', '0x26e39'),
                ('x0 = x - 1;', 'x0 = x - 2;', '0x26e7f'),
                ('sx = px - 1;', 'sx = px - 2;', '0x26e85')]:
            with self.subTest(old=old), self.assertRaisesRegex(
                    PrefixError, 'differs from ROM at ' + address):
                self.run_case('board_redraw_2657c.c', 0x26cb0, 0x26f64,
                              mutation=(old, new), context_start=0x2657c)

    def test_complete_board_redraw_unit(self):
        import build
        from c_prefix import compile_prefix
        from elftools.elf.elffile import ELFFile
        src = build.ROOT / 'src/board_redraw_2657c.c'
        points = (0x2657c, 0x26cb0, 0x26e18, 0x26f64, 0x26faa, 0x26ff0, 0x2722c, 0x27310, 0x2733a,
                  0x274c0, 0x2769e, 0x276e8, 0x2774a, 0x2775c, 0x2776e,
                  0x27780, 0x27792, 0x277ac, 0x277be, 0x277d0, 0x27862)
        # Exercise the original range proofs on the unified ordinary C source.
        with tempfile.TemporaryDirectory() as td:
            for start, end, loads in [(0x2657c, 0x26cb0, 0),
                                      (0x26cb0, 0x26f64, 0),
                                      (0x26f64, 0x27310, 0), (0x27310, 0x2769e, 3),
                                      (0x2769e, 0x276e8, 0), (0x276e8, 0x27862, 0),
                                      (0x27862, 0x278c0, 0)]:
                with self.subTest(start=hex(start)):
                    out = Path(td) / f'kept_{start:x}.o'
                    compile_prefix(src, out, start, end, rom=build.fn.ROM, shcc=build.SHCC,
                                   version=build.SHC_VERSION, flags=build.c_flags(src),
                                   symbols=build.read_symbols(), assembler=build.AS,
                                   context_start=0x2657c, callback_tails=start == 0x2769e)
                    proof = json.loads(out.with_suffix('.prefix.json').read_text())
                    self.assertEqual(out.with_suffix('.prefix.bin').read_bytes(),
                                     build.fn.ROM[start:end])
                    self.assertEqual(out.with_suffix('.context.bin').read_bytes(),
                                     build.fn.ROM[0x2657c:0x278c0])
                    self.assertEqual(proof['kept_bytes'], end - start)
                    self.assertEqual(proof['context_bytes'], 4932)
                    self.assertEqual(proof['context_sha256'],
                                     '7ff7064d27b1e95cdde538e62dabc3de83bfbfa42e38419db11267c5a3750fba')
                    self.assertEqual(len(proof['literal_dependencies']), loads)
                    self.assertEqual(set(proof['functions']),
                                     {f'_f_{a:x}' for a in points if start <= a < end})
                    if start == 0x2769e:
                        self.assertEqual(proof['callback_proofs'][0]['proof_kind'],
                                         'record_callback_tail')
                    with out.with_suffix('.context.o').open('rb') as stream:
                        symbols = ELFFile(stream).get_section_by_name('.symtab').iter_symbols()
                        roots = {s.name: s['st_value'] + 0x2657c for s in symbols
                                 if s['st_info']['type'] == 'STT_FUNC' and s['st_shndx'] != 'SHN_UNDEF'}
                    self.assertEqual(roots, {f'_f_{a:x}': a for a in points})

    def test_redraw_rejects_changed_storage_wrap_format_and_remainders(self):
        hint = '    if (0) {\n        if (sx < 0) return;\n    }\n'
        for old, new, address in [
                (hint, '', '0x2706b'),
                ('((sy + yy) & 31)', '((sy + yy) & 15)', '0x270f5'),
                ('cx += ae->a->w4;', 'cx -= ae->a->w4;', '0x27147'),
                ('0x100000) {\n                register', '0x200000) {\n                register', '0x27179'),
                ('l->w56[k] %= 16;\n    l->w60[k] %= 16;',
                 'l->w56[k] %= 8;\n    l->w60[k] %= 16;', '0x27201')]:
            with self.subTest(old=old), self.assertRaisesRegex(
                    PrefixError, 'differs from ROM at ' + address):
                self.run_case('board_redraw_2657c.c', 0x26f64, 0x27310,
                              mutation=(old, new), context_start=0x2657c)

    def test_board_cache_uses_local_redraw_call(self):
        names, proof = self.run_case('board_redraw_2657c.c', 0x27862, 0x278c0,
                                     context_start=0x2657c)
        self.assertEqual(proof['functions'], ['_f_27862'])
        self.assertIn('_f_27862', names)
        for other in ('_f_26f64', '_f_26ff0', '_f_2769e', '_f_277d0'):
            self.assertNotIn(other, names)
        self.assertEqual(proof['kept_bytes'], 94)
        self.assertEqual(proof['context_bytes'], 4932)
        self.assertEqual(proof['context_sha256'],
                         '7ff7064d27b1e95cdde538e62dabc3de83bfbfa42e38419db11267c5a3750fba')
        self.assertEqual(proof['prefix_sha256'],
                         '79aea5f25700043345dca4f69c4d93422de718224ea48dc5b929b3527115a4ac')
        self.assertEqual(proof['literal_dependencies'], [])
        self.assertFalse(proof.get('tail_proofs'))

    def test_board_cache_rejects_changed_register_lock_or_mode(self):
        for old, new, address in [
                ('pad0[0x52]', 'pad0[0x50]', '0x27863'),
                ('g_60b13b2 = g_606005c->regs[idx]',
                 'g_60b13b2 = g_606005c->regs[idx+1]', '0x2787c'),
                ('g_60b13ae = 1;\n    f_26f64', 'g_60b13ae = 2;\n    f_26f64', '0x27887'),
                ('f_26f64(player, 0)', 'f_26f64(player, 1)', '0x2788a'),
                ('g_60b13ae = 0;\n}\n', 'g_60b13ae = 2;\n}\n', '0x278a3')]:
            with self.subTest(old=old), self.assertRaisesRegex(
                    PrefixError, 'differs from ROM at ' + address):
                self.run_case('board_redraw_2657c.c', 0x27862, 0x278c0, mutation=(old, new),
                              context_start=0x2657c)

    def test_board_tile_writer_rejects_decode_bounds_and_stride_changes(self):
        for old, new, address in [
                ('y = ((raw = it->y) & 0x200)', 'raw = it->y;\n        y = (raw & 0x200)', '0x27592'),
                ('(unsigned short)it->y >> 10', '(unsigned short)it->y >> 9', '0x27513'),
                ('xx <=', 'xx <', '0x27601'),
                ('clip + 16', 'clip + 15', '0x2762f'),
                ('tile++;', 'tile += 2;', '0x27667'),
                ('n++, it++', 'n++, it += 2', '0x27683')]:
            with self.subTest(old=old), self.assertRaisesRegex(
                    PrefixError, 'differs from ROM at ' + address):
                self.run_case('fixtures/board_tiles_27310.c', 0x27310, 0x2769e, mutation=(old, new))
        with self.assertRaisesRegex(PrefixError, 'contextual function boundaries'):
            self.run_case('fixtures/board_tiles_27310.c', 0x27310, 0x2769e,
                          mutation=('(px & 15) << 5', '(px & 15) << 4'))

    def test_board_tile_callback_uses_real_queue_and_writer_context(self):
        names, manifest = self.run_case('fixtures/board_tile_callback_27310.c', 0x27310, 0x2733a,
                                        context_start=0x27310)
        self.assertEqual(manifest['functions'], ['_f_27310'])
        self.assertIn('_f_27310', names)
        self.assertNotIn('_f_2733a', names)
        self.assertNotIn('_f_274c0', names)
        self.assertNotIn('_f_2769e', names)
        self.assertEqual(manifest['kept_bytes'], 42)
        self.assertEqual(manifest['context_bytes'], 980)
        self.assertEqual(manifest['literal_dependencies'], [])
        self.assertEqual(manifest.get('tail_proofs', []), [])
        # The callback must sign-extend the packed high word for the helper's
        # long selector argument. Removing it shortens the compiled callback,
        # so the nominal 42-byte end is no longer a function boundary.
        with self.assertRaisesRegex(PrefixError, 'contextual function boundaries'):
            self.run_case('fixtures/board_tile_callback_27310.c', 0x27310, 0x2733a,
                          context_start=0x27310, mutation=(
                              '(short)(packed >> 16)', 'packed >> 16'))
        with self.assertRaisesRegex(PrefixError, 'differs from ROM'):
            self.run_case('fixtures/board_tile_callback_27310.c', 0x27310, 0x274c0,
                          context_start=0x27310)

    def test_board_queue_address_carrier_agrees_with_retained_vm_caller(self):
        import build
        caller = (build.ROOT / 'src/vm_f0e8.c').read_text()
        declaration = next(line for line in caller.splitlines()
                           if line.startswith('extern void f_2733a('))
        # Compile the genuine producer with its independently retained caller's
        # declaration. Equal ABI widths do not make incompatible C types valid.
        names, manifest = self.run_case(
            'fixtures/board_tile_callback_27310.c', 0x27310, 0x2733a,
            context_start=0x27310,
            mutation=('void f_2733a(', declaration + '\nvoid f_2733a('))
        self.assertEqual(manifest['functions'], ['_f_27310'])
        self.assertEqual(manifest['kept_bytes'], 42)
        self.assertEqual(manifest['context_bytes'], 980)
        self.assertEqual(manifest['literal_dependencies'], [])
        self.assertNotIn('_f_2733a', names)

    def test_field_preparation_completes_shared_pool(self):
        names, manifest = self.run_case('field_85d8.c', 0x8b20, 0x8c96, context_start=0x85d8,
                                       literal_tail_calls=True)
        self.assertEqual(manifest['functions'], ['_f_8b20', '_f_8b7c', '_f_8b86'])
        self.assertTrue(set(manifest['functions']).issubset(names))
        self.assertEqual(manifest['kept_bytes'], 374)
        self.assertEqual(manifest['context_bytes'], 5560)
        self.assertFalse(manifest['literal_dependencies'])
        self.assertEqual([p['symbol'] for p in manifest['tail_proofs']], ['_f_20250'])

        names, earlier = self.run_case('field_85d8.c', 0x8b20, 0x8b86, context_start=0x85d8,
                                      literal_tail_calls=True)
        self.assertNotIn('_f_8b86', names)
        self.assertEqual(earlier['functions'], ['_f_8b20', '_f_8b7c'])
        self.assertEqual(earlier['tail_proofs'], manifest['tail_proofs'])
        self.assertEqual(earlier['literal_dependencies'], [
            dict(pc=0x8b22, target=0x8c3c, size=4, value='06064898'),
            dict(pc=0x8b24, target=0x8c2a, size=2, value='03b4'),
            dict(pc=0x8b28, target=0x8c2c, size=2, value='0308'),
            dict(pc=0x8b3c, target=0x8c40, size=4, value='06064884'),
            dict(pc=0x8b40, target=0x8c44, size=4, value='06064880'),
            dict(pc=0x8b42, target=0x8c2e, size=2, value='bffe'),
            dict(pc=0x8b4a, target=0x8c30, size=2, value='0802'),
            dict(pc=0x8b50, target=0x8c32, size=2, value='f8ff'),
            dict(pc=0x8b56, target=0x8c48, size=4, value='00013004'),
            dict(pc=0x8b58, target=0x8c2c, size=2, value='0308'),
            dict(pc=0x8b5e, target=0x8c4c, size=4, value='fff9bfff'),
            dict(pc=0x8b68, target=0x8c50, size=4, value='060188f4'),
            dict(pc=0x8b70, target=0x8c54, size=4, value='0601fad0'),
            dict(pc=0x8b7c, target=0x8c58, size=4, value='06060036'),
            dict(pc=0x8b80, target=0x8c5c, size=4, value='0003a8cc'),
        ])

    def test_field_preparation_breaks_pool_with_changed_assignment(self):
        for old, new, addr in [
                ('f_331a(f = &g_6064898[id]);', 'f = &g_6064898[id]; f_331a(f);', '0x8b23'),
                ('g_6064880 &= ~0xc6;\n\tg_6064880 |= 1;',
                 'g_6064880 = g_6064880 & ~0xc6 | 1;', '0x8b25')]:
            with self.subTest(addr=addr):
                with self.assertRaisesRegex(PrefixError, 'differs from ROM at ' + addr):
                    self.run_case('field_85d8.c', 0x8b20, 0x8b86, context_start=0x85d8,
                                  mutation=(old, new), literal_tail_calls=True)

    def test_round_judge_owns_complete_shared_pool(self):
        names, manifest = self.run_case('field_85d8.c', 0x8b20, 0x9180, context_start=0x85d8,
                                        literal_tail_calls=True)
        self.assertEqual(manifest['functions'], [
            '_f_8b20', '_f_8b7c', '_f_8b86', '_f_8c96', '_f_907c', '_f_9098'])
        self.assertTrue(set(manifest['functions']).issubset(names))
        self.assertNotIn('_f_9180', names)
        self.assertEqual(manifest['kept_bytes'], 1632)
        self.assertEqual(manifest['context_bytes'], 5560)
        self.assertEqual(manifest['prefix_sha256'],
                         'a5fd9f61ded159f1cfaea9149f8e7f6cb89c606d13e359737ab11d522bc966dd')
        self.assertFalse(manifest['literal_dependencies'])
        self.assertEqual([t['symbol'] for t in manifest['tail_proofs']], ['_f_20250'])

    def test_round_judge_rejects_changed_level_read_or_shared_mask(self):
        for old, new, addr in [
                ('s1 = g_6064898[cur].w322;', 's1 = level_of(cur);', '0x8dd4'),
                ('g_6064884.w2 = 120;', 'g_6064884.w2 = 121;', '0x8e87'),
                ('section[k].b & 0xfffff;', 'section[k].b & 0xffffe;', '0x90cb')]:
            with self.subTest(addr=addr):
                with self.assertRaisesRegex(PrefixError, 'differs from ROM at ' + addr):
                    self.run_case('field_85d8.c', 0x8b20, 0x9180, context_start=0x85d8,
                                  mutation=(old, new), literal_tail_calls=True)

    def test_field_flag_counter_uses_genuine_consumed_id_context(self):
        names, manifest = self.run_case('field_flag_counter_907c.c', 0x907c, 0x9098,
                                        context_start=0x8b20)
        self.assertEqual(manifest['functions'], ['_f_907c'])
        self.assertIn('_f_907c', names)
        self.assertNotIn('_f_8b20', names)
        self.assertNotIn('_f_8b86', names)
        self.assertNotIn('_f_8c96', names)
        self.assertNotIn('_f_9098', names)
        self.assertNotIn('_f_9180', names)
        self.assertEqual(manifest['kept_bytes'], 28)
        self.assertEqual(manifest['context_bytes'], 4180)
        self.assertEqual(manifest['literal_dependencies'], [
            dict(pc=0x907c, target=0x90d0, size=4, value='06064880'),
            dict(pc=0x907e, target=0x90be, size=2, value='dfff'),
            dict(pc=0x9086, target=0x90c0, size=2, value='4000'),
            dict(pc=0x908e, target=0x90d4, size=4, value='0606488a')])
        self.assertEqual(manifest.get('tail_proofs', []), [])
        with self.assertRaisesRegex(PrefixError, 'differs from ROM'):
            self.run_case('field_flag_counter_907c.c', 0x907c, 0x9180,
                          context_start=0x8b20)

    def test_field_match_9098_authenticates_predecessor_owned_pool(self):
        names, manifest = self.run_case('field_match_9098.c', 0x9098, 0x9180,
                                        context_start=0x8b20)
        self.assertEqual(manifest['functions'], ['_f_9098'])
        self.assertIn('_f_9098', names)
        self.assertNotIn('_f_8c96', names)
        self.assertNotIn('_f_907c', names)
        self.assertNotIn('_f_9180', names)
        self.assertEqual(manifest['kept_bytes'], 232)
        self.assertEqual(manifest['context_bytes'], 4180)
        self.assertEqual(manifest['literal_dependencies'], [])
        self.assertEqual(manifest.get('tail_proofs', []), [])
        with self.assertRaisesRegex(PrefixError, 'differs from ROM'):
            self.run_case('field_match_9098.c', 0x9098, 0x9180,
                          context_start=0x8b20,
                          mutation=('0x06065698;', '0xfffff;'))

    def test_save_checksum_uses_complete_real_writer_reader_context(self):
        names, manifest = self.run_case('save_checksum_131e8.c', 0x131e8, 0x1326c,
                                        context_start=0x131e8)
        self.assertEqual(manifest['functions'], ['_f_131e8'])
        self.assertIn('_f_131e8', names)
        self.assertNotIn('_f_1326c', names)
        self.assertNotIn('_f_13378', names)
        self.assertNotIn('_f_13380', names)
        self.assertEqual(manifest['kept_bytes'], 132)
        self.assertEqual(manifest['context_bytes'], 668)
        self.assertEqual(manifest['literal_dependencies'], [
            dict(pc=0x131f0, target=0x132c4, size=4, value='06065650'),
            dict(pc=0x13220, target=0x132be, size=2, value='00dc'),
            dict(pc=0x13244, target=0x132c0, size=2, value='00f4')])
        self.assertEqual(manifest.get('tail_proofs', []), [])

    def test_save_writer_matches_only_with_correct_shift_and_mask(self):
        names, manifest = self.run_case('save_checksum_131e8.c', 0x131e8, 0x13378,
                                        context_start=0x131e8)
        self.assertEqual(manifest['functions'], ['_f_131e8', '_f_1326c'])
        self.assertIn('_f_1326c', names)
        self.assertNotIn('_f_13378', names)
        self.assertNotIn('_f_13380', names)
        self.assertEqual(manifest['kept_bytes'], 400)
        self.assertEqual(manifest['context_bytes'], 668)
        with self.assertRaisesRegex(PrefixError, 'contextual function boundaries'):
            self.run_case('save_checksum_131e8.c', 0x131e8, 0x13378,
                          context_start=0x131e8,
                          mutation=('if (0) mask = mask & bit;', ''))
        for mutation in [('if (0) mask = mask & bit;', 'if (0) mask &= bit;'),
                         ('bit = 1;', 'bit = 2;')]:
            with self.subTest(mutation=mutation):
                with self.assertRaisesRegex(PrefixError, 'differs from ROM'):
                    self.run_case('save_checksum_131e8.c', 0x131e8, 0x13378,
                                  context_start=0x131e8, mutation=mutation)

    def test_save_dirty_setter_keeps_real_direct_branch_destination(self):
        names, manifest = self.run_case('save_checksum_131e8.c', 0x13378, 0x13380,
                                        context_start=0x131e8)
        self.assertEqual(manifest['functions'], ['_f_13378'])
        self.assertIn('_f_13378', names)
        self.assertNotIn('_f_131e8', names)
        self.assertNotIn('_f_1326c', names)
        self.assertNotIn('_f_13380', names)
        self.assertEqual(manifest['kept_bytes'], 8)
        self.assertEqual(manifest['context_bytes'], 668)
        self.assertEqual(manifest['literal_dependencies'], [
            dict(pc=0x13378, target=0x13414, size=4, value='0007ffff'),
            dict(pc=0x1337a, target=0x13418, size=4, value='060794bc')])
        self.assertEqual(manifest.get('tail_proofs', []), [])

    def test_save_reader_retains_only_dirty_setter_and_reader(self):
        names, manifest = self.run_case('save_checksum_131e8.c', 0x13378, 0x13484,
                                        context_start=0x131e8)
        self.assertEqual(manifest['functions'], ['_f_13378', '_f_13380'])
        self.assertIn('_f_13378', names)
        self.assertIn('_f_13380', names)
        self.assertNotIn('_f_131e8', names)
        self.assertNotIn('_f_1326c', names)
        self.assertEqual(manifest['kept_bytes'], 268)
        self.assertEqual(manifest['context_bytes'], 668)
        self.assertEqual(manifest['literal_dependencies'], [])
        with self.assertRaisesRegex(PrefixError, 'differs from ROM'):
            self.run_case('save_checksum_131e8.c', 0x13378, 0x13484,
                          context_start=0x131e8,
                          mutation=('f_3068c(o, (unsigned char *)(p), 8);',
                                    'f_3068c(o, (unsigned char *)(p), 6);'))

    def test_reviewed_effect_tail_target_has_real_entry_and_context(self):
        import build
        self.assertEqual(build.reviewed_tail_functions()['_f_20250'], 0x20250)
        names, manifest = self.run_case('effect_20250.c', 0x20250, 0x202b0)
        self.assertEqual(manifest['functions'], ['_f_20250'])
        self.assertIn('_f_20250', names)
        self.assertNotIn('_f_202b0', names)
        self.assertEqual(manifest['kept_bytes'], 96)
        self.assertEqual(manifest['context_bytes'], 928)
        self.assertEqual(len(manifest['literal_dependencies']), 7)
        self.assertEqual(manifest.get('tail_proofs', []), [])

    def test_vs_music_unit_covers_all_entries_and_both_tails(self):
        import build
        import hashlib
        from elftools.elf.elffile import ELFFile
        points = (0x85d8, 0x87b8, 0x881a, 0x88b4, 0x88fe, 0x8b20, 0x8b7c, 0x8b86,
                  0x8c96, 0x907c, 0x9098, 0x9180, 0x95b8, 0x9648, 0x966c, 0x96ac)
        src = build.ROOT / 'src/field_85d8.c'
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'reset.o'
            compile_prefix(src, out, 0x88fe, 0x8b20, rom=build.fn.ROM, shcc=build.SHCC,
                           version=build.SHC_VERSION, flags=build.c_flags(src),
                           symbols=build.read_symbols(), assembler=build.AS, context_start=0x85d8)
            self.assertEqual(out.with_suffix('.prefix.bin').read_bytes(),
                             build.fn.ROM[0x88fe:0x8b20])
            data = out.with_suffix('.context.bin').read_bytes()
            self.assertEqual(data, build.fn.ROM[0x85d8:0x9b90])
            self.assertEqual(len(data), 5560)
            self.assertEqual(hashlib.sha256(data).hexdigest(),
                             'c878bef2469bb21cab6c9ab1273c5c74dd9bb3a04e6e632a05d0c3510e7c21f2')
            with out.with_suffix('.context.o').open('rb') as stream:
                symbols = ELFFile(stream).get_section_by_name('.symtab').iter_symbols()
                roots = {s.name: s['st_value'] + 0x85d8 for s in symbols
                         if s['st_info']['type'] == 'STT_FUNC' and s['st_shndx'] != 'SHN_UNDEF'}
            self.assertEqual(roots, {f'_f_{a:x}': a for a in points})
            music = data[0x96ac-0x85d8:]
            self.assertEqual(len(music), 1252)
            self.assertEqual(hashlib.sha256(music).hexdigest(),
                             '7f21ecb17da52bb861c53ad659ea571fe18a95b4bfeea0d13e1b3365e4a630ec')
            for load, jump, register in [(0x458, 0x468, 2), (0x4a8, 0x4b8, 3)]:
                self.assertEqual(music[load], 0xd0 | register)
                literal = (load & ~3) + 4 + 4 * music[load+1]
                self.assertEqual(int.from_bytes(music[literal:literal+4], 'big'), 0x0602e72a)
                self.assertEqual(int.from_bytes(music[jump:jump+2], 'big'), 0x402b | register << 8)

    def test_music_rejects_changed_selection_and_fade_order(self):
        import build
        src = build.ROOT / 'src/field_85d8.c'
        for old, new, address in [
                ('if (0) b->w304 = 1;', '', 0x96bb),
                ('if (0) g_607929a = 2;', '', 0x96c7),
                ('if (0) {}\n\t\tif (a->w304)', 'if (a->w304)', 0x97ca),
                ('if (0) {}\n\t\tif (b->w304)', 'if (b->w304)', 0x9920),
                ('v > 500)\n\t\t\tv = 500;', 'v > 500)\n\t\t\tv = 499;', 0x97fe),
                ('v > 500)\n\t\t\t\tv = 500;', 'v > 500)\n\t\t\t\tv = 499;', 0x994a),
                ('f_2eeaa(g_6079296);\n\t\tbreak;', 'f_2eeaa(g_6079296);\n\t\treturn;', 0x9b18),
                ('case 9:\n\t\t\t\ttrk = 5;', 'case 9:\n\t\t\t\ttrk = 6;', 0x9a8e),
                ('g_6079296--;', 'g_6079296++;', 0x9a7f),
                ('g_6079296++;', 'g_6079296--;', 0x9b41),
                ('extern void f_2eeaa(char);', 'extern void f_2eeaa(int);', 0x9a09),
                ('extern void f_2e5aa(char);', 'extern void f_2e5aa(int);', 0x96c3)]:
            with self.subTest(old=old), tempfile.TemporaryDirectory() as td:
                source = src.read_text()
                self.assertIn(old, source)
                case = Path(td) / 'case.c'
                case.write_text(source.replace(old, new, 1))
                out = Path(td) / 'reset.o'
                compile_prefix(case, out, 0x88fe, 0x8b20, rom=build.fn.ROM, shcc=build.SHCC,
                               version=build.SHC_VERSION, flags=build.c_flags(case),
                               symbols=build.read_symbols(), assembler=build.AS, context_start=0x85d8)
                data = out.with_suffix('.context.bin').read_bytes()
                self.assertNotEqual(data, build.fn.ROM[0x85d8:0x9b90])
                self.assertEqual(data[:address-0x85d8], build.fn.ROM[0x85d8:address])
                self.assertNotEqual(data[address-0x85d8], build.fn.ROM[address])

    def test_field_setup_helpers_use_genuine_vs_context(self):
        names, manifest = self.run_case('field_85d8.c', 0x881a, 0x88fe,
                                        context_start=0x85d8)
        self.assertEqual(manifest['functions'], ['_f_881a', '_f_88b4'])
        self.assertTrue({'_f_881a', '_f_88b4'}.issubset(names))
        self.assertNotIn('_f_85d8', names)
        self.assertNotIn('_f_87b8', names)
        self.assertNotIn('_f_88fe', names)
        self.assertEqual(manifest['kept_bytes'], 228)
        self.assertEqual(manifest['context_bytes'], 5560)
        self.assertEqual(manifest['literal_dependencies'], [
            dict(pc=0x88b4, target=0x8990, size=4, value='06079292'),
            dict(pc=0x88b8, target=0x8994, size=4, value='06079290'),
            dict(pc=0x88be, target=0x8998, size=4, value='06064880'),
            dict(pc=0x88c0, target=0x8984, size=2, value='ff3f'),
            dict(pc=0x88c4, target=0x8988, size=2, value='1000'),
            dict(pc=0x88ca, target=0x8986, size=2, value='02f4'),
            dict(pc=0x88d8, target=0x8986, size=2, value='02f4'),
            dict(pc=0x88dc, target=0x898a, size=2, value='0308')])
        self.assertEqual(manifest.get('tail_proofs', []), [])

    def test_vs_controller_keeps_one_entry_with_nine_shared_loads(self):
        names, manifest = self.run_case('field_85d8.c', 0x9180, 0x95b8,
                                        context_start=0x85d8)
        self.assertEqual(manifest['functions'], ['_f_9180'])
        self.assertIn('_f_9180', names)
        self.assertNotIn('_f_9098', names)
        self.assertNotIn('_f_95b8', names)
        self.assertEqual(manifest['kept_bytes'], 1080)
        self.assertEqual(manifest['context_bytes'], 5560)
        self.assertEqual(manifest['context_sha256'],
                         'c878bef2469bb21cab6c9ab1273c5c74dd9bb3a04e6e632a05d0c3510e7c21f2')
        self.assertEqual(manifest['literal_dependencies'], [
            dict(pc=0x9544, target=0x9610, size=2, value='04a8'),
            dict(pc=0x9546, target=0x9620, size=4, value='0602b74a'),
            dict(pc=0x954c, target=0x9624, size=4, value='060657a0'),
            dict(pc=0x955c, target=0x9628, size=4, value='06029546'),
            dict(pc=0x956e, target=0x962c, size=4, value='0602ad68'),
            dict(pc=0x9578, target=0x9630, size=4, value='0602406e'),
            dict(pc=0x9588, target=0x9634, size=4, value='06012aec'),
            dict(pc=0x958e, target=0x9630, size=4, value='0602406e'),
            dict(pc=0x9594, target=0x9638, size=4, value='0602e586'),
        ])
        self.assertEqual(manifest.get('tail_proofs', []), [])

    def test_vs_controller_rejects_changed_state_results_and_time_literal(self):
        for old, new, address in [
                ('0x06064750', '0x06064754', '0x9283'),
                ('>= 180)', '>= 181)', '0x9525'),
                ('f_29cc6(2, 30, 72, 6);', 'f_29cc6(2, 30, 73, 6);', '0x9561'),
                ('switch (r) {\n\tcase 2:\n\tdefault:',
                 'switch (r) {\n\tcase 3:\n\tdefault:', '0x959d')]:
            with self.subTest(address=address):
                with self.assertRaisesRegex(PrefixError, 'differs from ROM at ' + address):
                    self.run_case('field_85d8.c', 0x9180, 0x95b8,
                                  context_start=0x85d8, mutation=(old, new))
        with self.assertRaisesRegex(PrefixError, 'discarded literal differs at 0x9610'):
            self.run_case('field_85d8.c', 0x9180, 0x95b8,
                          context_start=0x85d8, mutation=('0x4a8', '0x4a9'))

    def test_field_bgm_thresholds_use_genuine_picker_context(self):
        names, manifest = self.run_case('field_85d8.c', 0x95b8, 0x96ac,
                                        context_start=0x85d8)
        self.assertEqual(manifest['functions'], ['_f_95b8', '_f_9648', '_f_966c'])
        self.assertTrue({'_f_95b8', '_f_9648', '_f_966c'}.issubset(names))
        self.assertNotIn('_f_9180', names)
        self.assertNotIn('_f_96ac', names)
        self.assertEqual(manifest['kept_bytes'], 244)
        self.assertEqual(manifest['context_bytes'], 5560)
        self.assertEqual(manifest['literal_dependencies'], [
            dict(pc=0x963c, target=0x970e, size=2, value='0384'),
            dict(pc=0x9648, target=0x9710, size=2, value='0118'),
            dict(pc=0x9656, target=0x9712, size=2, value='012c'),
            dict(pc=0x9660, target=0x9712, size=2, value='012c'),
            dict(pc=0x966c, target=0x9710, size=2, value='0118'),
            dict(pc=0x967a, target=0x9712, size=2, value='012c'),
            dict(pc=0x9680, target=0x9712, size=2, value='012c'),
            dict(pc=0x9686, target=0x9714, size=2, value='01e0'),
            dict(pc=0x9690, target=0x9714, size=2, value='01e0'),
            dict(pc=0x9696, target=0x9716, size=2, value='01f4'),
            dict(pc=0x96a0, target=0x9716, size=2, value='01f4'),
        ])
        self.assertEqual(manifest.get('tail_proofs', []), [])

    def test_menu_lookup_uses_real_menu_table_context(self):
        names, manifest = self.run_case('menu_lookup_be04.c', 0xbe04, 0xbe28)
        self.assertEqual(manifest['functions'], ['_f_be04'])
        self.assertIn('_f_be04', names)
        self.assertNotIn('_f_be28', names)
        self.assertNotIn('_f_c21a', names)
        self.assertEqual(manifest['kept_bytes'], 36)
        self.assertEqual(manifest['context_bytes'], 3220)
        self.assertEqual(manifest['literal_dependencies'],
                         [dict(pc=0xbe04, target=0xbf00, size=4, value='0003a8e8')])
        self.assertEqual(manifest.get('tail_proofs', []), [])

    def test_hud_middle_ranges_preserve_real_exports_and_literal_dependencies(self):
        cases = [
            (0x103d0, 0x1050e, ['_f_103d0'],
             [dict(pc=0x104f0, target=0x105f0, size=4, value='000a6d4c')]),
            (0x1065e, 0x10788, ['_f_1065e', '_f_106a6', '_f_106ee'], []),
            (0x10942, 0x10b28, ['_f_10942'], []),
            (0x10d94, 0x11254, ['_f_10d94', '_f_10de6'], []),
        ]
        for start, end, exports, dependencies in cases:
            with self.subTest(start=hex(start)):
                names, manifest = self.run_case('hud_ranges_f958.c', start, end,
                                                context_start=0xf958)
                self.assertEqual(manifest['functions'], exports)
                self.assertTrue(set(exports).issubset(names))
                self.assertNotIn('_f_f958', names)
                self.assertNotIn('_f_1050e', names)
                self.assertNotIn('_f_10788', names)
                self.assertEqual(manifest['kept_bytes'], end - start)
                self.assertEqual(manifest['context_bytes'], 7104)
                self.assertEqual(manifest['literal_dependencies'], dependencies)
                self.assertEqual(manifest.get('tail_proofs', []), [])

    def test_field_dispatch_full_width_return_and_real_context(self):
        import build
        names, manifest = self.run_case('field_85d8.c', 0x87b8, 0x881a,
                                       context_start=0x85d8)
        self.assertEqual(manifest['functions'], ['_f_87b8'])
        self.assertIn('_f_87b8', names)
        self.assertNotIn('_f_85d8', names)
        self.assertNotIn('_f_9180', names)
        self.assertEqual(manifest['kept_bytes'], 98)
        self.assertEqual(manifest['context_bytes'], 5560)
        self.assertEqual(manifest['literal_dependencies'], [
            dict(pc=0x87c8, target=0x8880, size=4, value='06060008'),
            dict(pc=0x87cc, target=0x887c, size=4, value='06064878'),
            dict(pc=0x8808, target=0x8884, size=4, value='06079538'),
        ])
        self.assertEqual(manifest.get('tail_proofs', []), [])
        source = (build.ROOT / 'src/field_85d8.c').read_text()
        self.assertEqual(source.count('int f_9180(void)'), 2)
        # Change both declaration and complete definition, preserving C type
        # consistency. Narrowing inserts EXTS.W at87ec and must fail raw matching.
        with self.assertRaisesRegex(PrefixError, 'differs from ROM at 0x87ec'):
            self.run_case('field_85d8.c', 0x87b8, 0x881a,
                          context_start=0x85d8, mutation=(source,
                              source.replace('int f_9180(void)', 'short f_9180(void)')))

    def test_startup_reset_retains_exact_leaf_and_following_literals(self):
        names, manifest = self.run_case('startup_reset_1896.c', 0x1896, 0x18ca,
                                       context_start=0x1278)
        self.assertEqual(manifest['functions'], ['_f_1896'])
        self.assertIn('_f_1896', names)
        self.assertNotIn('_f_18ca', names)
        self.assertEqual(manifest['kept_bytes'], 52)
        self.assertEqual(manifest['context_bytes'], 1692)
        self.assertEqual(manifest['literal_dependencies'], [
            dict(pc=0x1898, target=0x18f6, size=2, value='02fc'),
            dict(pc=0x18b0, target=0x18f8, size=2, value='0300'),
        ])
        self.assertEqual(manifest.get('tail_proofs', []), [])
        with self.assertRaises(PrefixError):
            self.run_case('startup_reset_1896.c', 0x1896, 0x18ca,
                          mutation=('void f_1896(struct field *f)\n{\n\tshort i;\n\n\tfor (i = 0; i < 4; i++)\n\t\tf->b2fc[i] = 0;',
                                    'void f_1896(struct field *f)\n{\n\tshort i;\n\n\tfor (i = 0; i < 4; i++)\n\t\tf->b2fc[i] = 1;'),
                          context_start=0x1278)

    def test_startup_input_complete_pair_and_shared_pool(self):
        names, manifest = self.run_case('startup_input_2efc.c', 0x2e4c, 0x2f3c,
                                       context_start=0x2e4c, literal_tail_calls=True)
        self.assertEqual(manifest['functions'], ['_f_2e4c', '_f_2efc'])
        self.assertIn('_f_2e4c', names)
        self.assertIn('_f_2efc', names)
        self.assertEqual(manifest['kept_bytes'], 240)
        self.assertEqual(manifest['context_bytes'], 240)
        self.assertEqual(manifest['literal_dependencies'], [])
        self.assertEqual(len(manifest['tail_proofs']), 1)
        self.assertEqual(manifest['tail_proofs'][0]['function_root'], 0x2e4c)
        self.assertEqual(manifest['tail_proofs'][0]['target_rom'], 0x2e6fc)
        with self.assertRaisesRegex(PrefixError, 'differs from ROM'):
            self.run_case('startup_input_2efc.c', 0x2e4c, 0x2f3c,
                          mutation=('f->mode |= 0x200;', 'f->mode |= 0x100;'),
                          context_start=0x2e4c, literal_tail_calls=True)

    def test_startup_input_predecessor_mutation_is_rejected(self):
        with self.assertRaisesRegex(PrefixError, 'differs from ROM'):
            self.run_case('startup_input_2efc.c', 0x2e4c, 0x2f3c,
                          mutation=('count /= 10L;', 'count /= 9L;'),
                          context_start=0x2e4c, literal_tail_calls=True)

    def test_hud_marker_preserves_export_and_external_y_literal(self):
        names, manifest = self.run_case('hud_ranges_f958.c', 0x105ba, 0x1065e,
                                       context_start=0xf958)
        self.assertEqual(manifest['functions'], ['_f_105ba'])
        self.assertIn('_f_105ba', names)
        self.assertNotIn('_f_1050e', names)
        self.assertNotIn('_f_1065e', names)
        self.assertEqual(manifest['kept_bytes'], 164)
        self.assertEqual(manifest['context_bytes'], 7104)
        self.assertEqual(manifest['literal_dependencies'],
                         [dict(pc=0x10644, target=0x1076c, size=2, value='011d')])
        self.assertEqual(manifest.get('tail_proofs', []), [])

    def test_hud_counter_selection_checks_marker_pool(self):
        names, manifest = self.run_case('hud_ranges_f958.c', 0x1050e, 0x105ba,
                                       context_start=0xf958)
        self.assertEqual(manifest['functions'], ['_f_1050e'])
        self.assertIn('_f_1050e', names)
        self.assertNotIn('_f_105ba', names)
        self.assertNotIn('_f_10788', names)
        self.assertEqual(manifest['kept_bytes'], 172)
        self.assertEqual(manifest['context_bytes'], 7104)
        self.assertEqual(manifest['literal_dependencies'], [
            dict(pc=0x10516, target=0x105f4, size=4, value='06060008'),
            dict(pc=0x10520, target=0x105f8, size=4, value='06010e1c'),
            dict(pc=0x10524, target=0x105e8, size=2, value='030e'),
            dict(pc=0x10528, target=0x105fc, size=4, value='0602d310'),
            dict(pc=0x10534, target=0x10600, size=4, value='06060040'),
            dict(pc=0x1053c, target=0x105e8, size=2, value='030e'),
            dict(pc=0x10548, target=0x105ea, size=2, value='0314'),
            dict(pc=0x1054c, target=0x10604, size=4, value='000a6ecc'),
            dict(pc=0x10554, target=0x105ea, size=2, value='0314'),
            dict(pc=0x10558, target=0x10608, size=4, value='000a6ed8'),
            dict(pc=0x10566, target=0x1060c, size=4, value='06064760'),
            dict(pc=0x10568, target=0x10610, size=4, value='06064761'),
            dict(pc=0x1056c, target=0x10614, size=4, value='0606003e'),
            dict(pc=0x1057c, target=0x105e8, size=2, value='030e'),
            dict(pc=0x10594, target=0x105ea, size=2, value='0314'),
            dict(pc=0x10598, target=0x10618, size=4, value='000a6f20'),
            dict(pc=0x105a0, target=0x105ea, size=2, value='0314'),
            dict(pc=0x105a4, target=0x1061c, size=4, value='000a6efc'),
        ])
        self.assertEqual(manifest.get('tail_proofs', []), [])

    def test_hud_player_counters_match_entire_context(self):
        import build
        import hashlib
        names, manifest = self.run_case('hud_ranges_f958.c', 0x10788, 0x10942,
                                       context_start=0xf958)
        self.assertEqual(manifest['functions'], ['_f_10788'])
        self.assertIn('_f_10788', names)
        self.assertNotIn('_f_10942', names)
        self.assertNotIn('_f_106ee', names)
        self.assertEqual(manifest['kept_bytes'], 442)
        self.assertEqual(manifest['context_bytes'], 7104)
        self.assertEqual(manifest['context_sha256'],
                         hashlib.sha256(build.fn.ROM[0xf958:0x11518]).hexdigest())
        self.assertEqual(manifest['literal_dependencies'], [
            dict(pc=0x108e0, target=0x10990, size=4, value='06064763'),
            dict(pc=0x108ea, target=0x10986, size=2, value='010b'),
            dict(pc=0x108f4, target=0x10994, size=4, value='06064761'),
            dict(pc=0x1090c, target=0x10998, size=4, value='06064764'),
            dict(pc=0x10918, target=0x10988, size=2, value='0087'),
        ])
        self.assertEqual(manifest.get('tail_proofs', []), [])

    def test_hud_player_counters_reject_both_register_changes(self):
        for statement, address in [('pp->w16 = c;', '0x107cc'),
                                   ('g_6064763 = g_6064761;', '0x108b4')]:
            with self.subTest(statement=statement):
                with self.assertRaisesRegex(PrefixError, 'differs from ROM at ' + address):
                    self.run_case('hud_ranges_f958.c', 0x10788, 0x10942,
                                  mutation=(statement, ''), context_start=0xf958)

    def test_hud_unmatched_predecessor_stays_rejected(self):
        # Reproduce the old four differing bytes before the marker.
        with self.assertRaisesRegex(PrefixError, 'differs from ROM at 0x10566'):
            self.run_case('hud_ranges_f958.c', 0x1050e, 0x1065e,
                          mutation=('((short *)p)[0x314 / sizeof(short)]', 'p->pos[0]'),
                          context_start=0xf958)

    def test_complete_rom_checksum_unit(self):
        names, proof = self.run_case('checksum_30880.c', 0x30880, 0x30d40)
        self.assertEqual(proof['functions'], ['_f_30c2e', '_f_30880', '_f_30a44'])
        self.assertTrue(set(proof['functions']).issubset(names))
        self.assertEqual(proof['kept_bytes'], 1216)
        self.assertEqual(proof['context_bytes'], 1216)
        self.assertEqual(proof['context_sha256'],
                         'a1f02f777f012747aadb78b2a92dfa94f866fa73398c750ed73548f88fc8876c')
        self.assertEqual(proof['literal_dependencies'], [])
        self.assertFalse(proof.get('tail_proofs'))
        self.assertFalse(proof.get('switch_proofs'))

    def test_rom_checksum_rejects_sound_bank_and_comparison_changes(self):
        for old, new, address in [
                ('OPL_REG = 6;', 'OPL_REG = 7;', '0x308e3'),
                ('0x400000', '0x400001', '0x309c7'),
                ('0x20000;', '0x10000;', '0x30913'),
                ('0x2405fff3', '0x2405fff4', '0x309db'),
                ('g_60b19a8++', 'g_60b19a8--', '0x3095b'),
                ('lo += word;', 'lo -= word;', '0x3096f'),
                ('p->w6 != q->w6', 'p->w6 != q->w4', '0x309f7')]:
            with self.subTest(old=old), self.assertRaisesRegex(
                    PrefixError, 'differs from ROM at ' + address):
                self.run_case('checksum_30880.c', 0x30880, 0x30d40, mutation=(old, new))

    def test_checksum_callback_middle_range_uses_genuine_context(self):
        names, manifest = self.run_case('checksum_30880.c', 0x30c2e, 0x30d40, context_start=0x30880)
        self.assertEqual(manifest['functions'], ['_f_30c2e'])
        self.assertIn('_f_30c2e', names)
        self.assertNotIn('_f_30880', names)
        self.assertNotIn('_f_30a44', names)
        self.assertEqual(manifest['kept_bytes'], 274)
        self.assertEqual(manifest['literal_dependencies'], [])
        self.assertEqual(manifest.get('tail_proofs', []), [])

    def test_vm_rotation_unit_preserves_both_commands_and_all_callbacks(self):
        names, manifest = self.run_case('vm_f200.c', 0xf200, 0xf5cc,
                                        literal_tail_calls=True, leaf_argument_tails=True)
        entries = [0xf200, 0xf292, 0xf296, 0xf29a, 0xf3a2, 0xf4c6,
                   *range(0xf4dc, 0xf518, 4), 0xf518, 0xf574]
        self.assertEqual(manifest['functions'], [f'_f_{a:x}' for a in entries])
        self.assertTrue(set(manifest['functions']).issubset(names))
        self.assertNotIn('_f_f5cc', names)
        self.assertEqual(manifest['kept_bytes'], 972)
        self.assertEqual(manifest['context_bytes'], 972)
        self.assertEqual(manifest['context_sha256'],
                         '2e83e8a96e31bb688a463aa0b609716f9d76014630d3ef914a8e1afd974803be')
        self.assertEqual(manifest['literal_dependencies'], [])
        self.assertEqual([(t['proof_kind'], t['target_rom']) for t in manifest['tail_proofs']],
                         [('whole_leaf_argument_tail', 0x29c50),
                          ('whole_leaf_argument_tail', 0x2c6fc)])

    def test_vm_rotation_rejects_changed_fields_and_shared_literals(self):
        for old, new, addr in [
                ('0xff0000)', '0xfe0000)', '0xf329'),
                ('0xffff0000)', '0xfffe0000)', '0xf449'),
                ('0xff - distance;', '0xfe - distance;', '0xf431'),
                ('(0xff - distance);', '(0xfe - distance);', '0xf5a3'),
                ('*(&p1)', 'p1', '0xf371'),
                ('*(&p0)', 'p0', '0xf354')]:
            with self.subTest(addr=addr):
                with self.assertRaisesRegex(PrefixError, 'differs from ROM at ' + addr):
                    self.run_case('vm_f200.c', 0xf200, 0xf5cc, mutation=(old, new),
                                  literal_tail_calls=True, leaf_argument_tails=True)

    def test_real_vm_renderer_prefix_preserves_allocator_and_pool_context(self):
        names, manifest = self.run_case(
            'vm_empty_f292.c', 0xf200, 0xf292,
            literal_tail_calls=True, leaf_argument_tails=True)
        self.assertEqual(manifest['functions'], ['_f_f200'])
        self.assertIn('_f_f200', names)
        self.assertNotIn('_f_f292', names)
        self.assertEqual(manifest['kept_bytes'], 146)
        self.assertEqual(manifest['context_bytes'], 972)
        self.assertEqual(manifest['literal_dependencies'], [
            dict(pc=0xf204, target=0xf310, size=4, value='0606005c'),
            dict(pc=0xf20c, target=0xf30a, size=2, value='0080'),
            dict(pc=0xf240, target=0xf314, size=4, value='06060004'),
            dict(pc=0xf252, target=0xf318, size=4, value='0602bc4a'),
            dict(pc=0xf258, target=0xf31c, size=4, value='0602c6d4'),
            dict(pc=0xf268, target=0xf320, size=4, value='0602b8c2'),
            dict(pc=0xf270, target=0xf324, size=4, value='0606006c')])
        self.assertEqual(manifest.get('tail_proofs', []), [])
        with self.assertRaisesRegex(PrefixError, 'differs from ROM'):
            self.run_case(
                'vm_empty_f292.c', 0xf200, 0xf292,
                mutation=('register short t = (a & 0xff0000) >> 16;',
                          'short t = (a & 0xff0000) >> 16;'),
                literal_tail_calls=True, leaf_argument_tails=True)

    def test_real_vm_whole_leaf_argument_tails(self):
        for start, end, size in [(0xf4c6, 0xf4dc, 22), (0xf574, 0xf5cc, 88),
                                 (0xf4c6, 0xf5cc, 262)]:
            with self.subTest(start=hex(start), end=hex(end)):
                names, manifest = self.run_case('vm_empty_f292.c', start, end,
                    context_start=0xf200, literal_tail_calls=True, leaf_argument_tails=True)
                self.assertEqual(manifest['kept_bytes'], size)
                self.assertTrue(manifest['leaf_argument_tails'])
                self.assertEqual(len(manifest['tail_proofs']), 2 if size == 262 else 1)
                self.assertTrue(all(p['proof_kind'] == 'whole_leaf_argument_tail'
                                    for p in manifest['tail_proofs']))

    def test_vm_argument_tails_require_separate_mode_and_reviewed_targets(self):
        for start, end in [(0xf4c6, 0xf4dc), (0xf574, 0xf5cc)]:
            for literal in (False, True):
                with self.subTest(start=hex(start), literal=literal), self.assertRaises(PrefixError):
                    self.run_case('vm_empty_f292.c', start, end, context_start=0xf200,
                                  literal_tail_calls=literal)
            with self.subTest(start=hex(start)), self.assertRaises(PrefixError):
                self.run_case('vm_empty_f292.c', start, end, context_start=0xf200,
                              literal_tail_calls=True, leaf_argument_tails=True, canonical_functions={})

    def test_title_screen_extends_rank_range_with_original_tail(self):
        names, proof = self.run_case('rank_tail_149b4.c', 0x14bce, 0x15794,
                                     context_start=0x149b4, literal_tail_calls=True)
        self.assertEqual(proof['functions'],
                         ['_f_14bce', '_f_14d50', '_f_14f1c', '_f_15104', '_f_152d4'])
        self.assertTrue(set(proof['functions']).issubset(names))
        self.assertNotIn('_f_15794', names)
        self.assertEqual(proof['kept_bytes'], 3014)
        self.assertEqual(proof['context_bytes'], 5468)
        self.assertEqual(proof['prefix_sha256'],
                         '5811da0fce68f5d2cc6cc2667fb4612237d07a94fead46ab785b4a38b5963632')
        self.assertEqual(proof['literal_dependencies'], [])
        self.assertEqual(len(proof['tail_proofs']), 1)
        tail = proof['tail_proofs'][0]
        self.assertEqual((tail['function_symbol'], tail['jump_pc'], tail['symbol']),
                         ('_f_14bce', 0x14cf4, '_f_12fa8'))
        self.assertTrue(tail['load_dominates_jump'])

    def test_title_screen_rejects_timing_animation_and_transition_changes(self):
        for old, new, addr in [
                ('timer = 600;', 'timer = 601;', '0x153ed'),
                ('0x67910', '0x67914', '0x15433'),
                ('frame &= 15;', 'frame &= 14;', '0x154db'),
                ('blinkTicks % 64', 'blinkTicks % 32', '0x15649'),
                ('g_6065680 < frameCount', 'g_6065680 <= frameCount', '0x1570b'),
                ('return 13;', 'return 14;', '0x15715')]:
            with self.subTest(addr=addr):
                with self.assertRaisesRegex(PrefixError, 'differs from ROM at ' + addr):
                    self.run_case('rank_tail_149b4.c', 0x14bce, 0x15794, context_start=0x149b4,
                                  literal_tail_calls=True, mutation=(old, new))
        with self.assertRaisesRegex(PrefixError, 'prefix must start/end at contextual function boundaries'):
            self.run_case('rank_tail_149b4.c', 0x14bce, 0x15794, context_start=0x149b4,
                          literal_tail_calls=True, mutation=('frame * 2]', 'frame * 3]'))

    def test_demo_replay_and_complete_attract_unit(self):
        names, proof = self.run_case('rank_tail_149b4.c', 0x15794, 0x15f10, context_start=0x149b4)
        self.assertEqual(proof['functions'], ['_f_15794'])
        self.assertIn('_f_15794', names)
        self.assertEqual(proof['kept_bytes'], 1916)
        self.assertEqual(proof['context_bytes'], 5468)
        self.assertEqual(proof['prefix_sha256'],
                         'dd1811faa668f1b18f056d7452ac0ab1c3b89b412c3053d97eae6f729d0443a0')
        self.assertEqual(proof['context_sha256'],
                         'c8fdc601551aee45caa9b5b1da968b06af7140d7d361dc95c35dc6e88aa1eb44')
        self.assertEqual(proof['literal_dependencies'], [])

    def test_demo_rejects_replay_timing_and_transition_changes(self):
        for old, new, addr in [
                ('if (0)\n\t\t;', '', '0x15848'),
                ('else if (0)\n\t\tg_607953c = 0;', '', '0x1585c'),
                ('seed1 = 615;', 'seed1 = 616;', '0x158b4'),
                ('seed0 < 10', 'seed0 < 9', '0x158f6'),
                ('POLL_DEMO(inputs)',
                 'f_2ba08(&inputs->input[1][g_6060008], &inputs->input[0][g_6060008])', '0x15aea'),
                ('input[2][1260]', 'input[2][1259]', '0x15b2b'),
                ('elapsed <= 1140', 'elapsed <= 1139', '0x15e25'),
                ('return 10;', 'return 11;', '0x157cd')]:
            with self.subTest(old=old), self.assertRaisesRegex(PrefixError, 'differs from ROM at ' + addr):
                self.run_case('rank_tail_149b4.c', 0x15794, 0x15f10, context_start=0x149b4,
                              mutation=(old, new))

    def test_complete_rank_unit_and_medal_loader(self):
        entries = [0x120c0, 0x121fe, 0x12252, 0x122cc, 0x12380, 0x124a8, 0x12530,
                   0x12570, 0x125c8, 0x12608, 0x12a58, 0x12ad4, 0x12fa8]
        for file, roots, end, digest in [
                ('f_120c0.c', entries, 0x131e8,
                 'be8cb5bcbfa35cd6b562e625b9862fa5bd081bf52420863432ad72d0edd0c018'),
                ('medal_strip.c', [0x21454, 0x214ec, 0x2164e], 0x216d0,
                 'aa1eb6e7a360e9d0b86b81dd3e3bb8bba801a1db1044b8dc970eb7dd54f6f5d8')]:
            with self.subTest(file=file):
                names, proof = self.run_case(file, roots[0], end)
                self.assertEqual(proof['functions'], [f'_f_{addr:x}' for addr in roots])
                self.assertTrue(set(proof['functions']).issubset(names))
                self.assertEqual(proof['kept_bytes'], end - roots[0])
                self.assertEqual(proof['context_bytes'], end - roots[0])
                self.assertEqual(proof['context_sha256'], digest)
                self.assertEqual(proof['literal_dependencies'], [])

    def test_rank_controller_rejects_constant_order_timeout_and_draw_changes(self):
        for old, new, addr in [
                ('if (0)\n\t\t\t\tt = (short)RANK_HEADER;', '', '0x12fd1'),
                ('return 11;', 'return 10;', '0x12ff3'),
                ('} else if (t >= 360)', '}\n\t\t\tif (t >= 360)', '0x13028'),
                ('t >= 360', 't >= 362', '0x13061'),
                ('#define RANK_HEADER 0xa767c', '#define RANK_HEADER 0xa7678', '0x1306f'),
                ('f_12570(37, 0);', 'f_12570(38, 0);', '0x13185')]:
            with self.subTest(addr=addr):
                with self.assertRaisesRegex(PrefixError, 'differs from ROM at ' + addr):
                    self.run_case('f_120c0.c', 0x120c0, 0x131e8, mutation=(old, new))

    def test_active_piece_unit_preserves_all_entries_and_literal_pools(self):
        names, manifest = self.run_case('f_2f68.c', 0x2f68, 0x44d4)
        # SHC lists the forward declaration of f_3f92 before f_3e2e.
        entries = [0x2f68, 0x2f7a, 0x2fa2, 0x2fc0, 0x30d0, 0x3108, 0x31dc, 0x32fc,
                   0x331a, 0x3510, 0x3574, 0x35a0, 0x35f0, 0x3a02, 0x3c88, 0x3f92,
                   0x3e2e, 0x4044]
        self.assertEqual(manifest['functions'], [f'_f_{a:x}' for a in entries])
        self.assertTrue(set(manifest['functions']).issubset(names))
        self.assertNotIn('_f_44d4', names)
        self.assertEqual(manifest['kept_bytes'], 5484)
        self.assertEqual(manifest['context_bytes'], 5484)
        self.assertEqual(manifest['context_sha256'],
                         'f38b99f5f34fe2ed699809314ed9bfed8dee1991355c974138a53774cd11757b')
        self.assertEqual(manifest['literal_dependencies'], [])
        self.assertEqual(manifest.get('tail_proofs', []), [])

    def test_active_piece_rejects_wrong_input_turn_count_and_drop(self):
        for old, new, addr in [
                ('f->idx * 76', 'f->idx * 75', '0x4105'),
                ('f_2beca(7) + 2;', 'f_2beca(7) + 3;', '0x423f'),
                ('f->turns++;', 'f->turns += 2;', '0x42bf'),
                ('g_606475e[id] & 4', 'g_606475e[id] & 2', '0x42e7'),
                ('if (0)\n\t\tgravity = 0x140000;', '', '0x409e'),
                ('drop < 0', 'drop <= 0', '0x444d'),
                ('drop > g_6079286', 'drop >= g_6079286', '0x445f')]:
            with self.subTest(addr=addr):
                with self.assertRaisesRegex(PrefixError, 'differs from ROM at ' + addr):
                    self.run_case('f_2f68.c', 0x2f68, 0x44d4, mutation=(old, new))
        with self.assertRaisesRegex(PrefixError, 'prefix must start/end at contextual function boundaries'):
            self.run_case('f_2f68.c', 0x2f68, 0x44d4,
                          mutation=('drop = (short)(drop >> 16);', 'drop = (short)(drop >> 15);'))

    def test_rotation_prefix_has_no_das_export(self):
        names, manifest = self.run_case('f_2f68.c', 0x2f68, 0x3c88)
        self.assertIn('_f_3a02', names)
        self.assertNotIn('_f_3c88', names)
        self.assertEqual(manifest['kept_bytes'], 3360)
        self.assertEqual(manifest['literal_dependencies'],
                         [dict(pc=0x3c4c, target=0x3d14, size=2, value='0364')])

    def test_das_context_includes_rotation_and_gravity(self):
        import build
        import hashlib
        names, manifest = self.run_case('f_2f68.c', 0x3c88, 0x3e2e, context_start=0x2f68)
        self.assertEqual(manifest['functions'], ['_f_3c88'])
        self.assertIn('_f_3c88', names)
        self.assertNotIn('_f_3a02', names)
        self.assertNotIn('_f_3e2e', names)
        self.assertEqual(manifest['kept_bytes'], 422)
        self.assertEqual(manifest['context_bytes'], 5484)
        self.assertEqual(manifest['context_sha256'],
                         hashlib.sha256(build.fn.ROM[0x2f68:0x44d4]).hexdigest())
        self.assertEqual(manifest['literal_dependencies'],
                         [dict(pc=0x3e18, target=0x3f0c, size=2, value='0364')])

    def test_das_rejects_wrong_delay_index_or_key_read(self):
        for old, new in [('delay = 9;', 'delay = 7;'),
                         ('unsigned char idx;\n  char rot;', 'char idx;\n  char rot;'),
                         ('(&g_606475a[0])[idx]', 'g_606475a[idx]')]:
            with self.subTest(old=old), self.assertRaisesRegex(PrefixError, 'differs from ROM'):
                self.run_case('f_2f68.c', 0x3c88, 0x3e2e, context_start=0x2f68,
                              mutation=(old, new))

    def test_das_removed_delay_use_shifts_gravity(self):
        with self.assertRaisesRegex(PrefixError, 'prefix must start/end at contextual function boundaries'):
            self.run_case('f_2f68.c', 0x3c88, 0x3e2e, context_start=0x2f68,
                          mutation=('if (0) { if (delay) dir = 0x10; }', ''))

    def test_draw_piece_context_matches_both_bodies_and_shared_pool(self):
        import build
        import hashlib
        names, manifest = self.run_case('draw_15f10.c', 0x15fae, 0x163fc, context_start=0x15f10)
        self.assertEqual(manifest['functions'], ['_f_15fae'])
        self.assertIn('_f_15fae', names)
        self.assertNotIn('_f_15f10', names)
        self.assertNotIn('_f_163fc', names)
        self.assertEqual(manifest['kept_bytes'], 1102)
        self.assertEqual(manifest['context_bytes'], 1260)
        self.assertEqual(manifest['context_sha256'],
                         hashlib.sha256(build.fn.ROM[0x15f10:0x163fc]).hexdigest())
        self.assertFalse(manifest['literal_dependencies'])

    def test_draw_piece_rejects_changed_preview_and_palette(self):
        for old, new in [('state == 8', 'state == 9'), ('palette = 48;', 'palette = 47;'),
                         ('if (0) color = color + color;', '')]:
            with self.subTest(old=old), self.assertRaisesRegex(PrefixError, 'differs from ROM'):
                self.run_case('draw_15f10.c', 0x15fae, 0x163fc,
                              context_start=0x15f10, mutation=(old, new))

    def test_draw_prefix_has_no_context_export(self):
        names, manifest = self.run_case('draw_15f10.c', 0x15f10, 0x15fae)
        self.assertIn('_f_15f10', names)
        self.assertNotIn('_f_15fae', names)
        self.assertEqual(manifest['kept_bytes'], 158)
        self.assertEqual(len(manifest['literal_dependencies']), 13)

    def test_changed_field_layout_fails(self):
        # This changes an earlier copy of the offset as well as the external
        # pool word, so the retained-byte check rejects it first.
        with self.assertRaisesRegex(PrefixError, 'compiled prefix differs'):
            self.run_case('f_2f68.c', 0x2f68, 0x3c88, ('char pad6;', 'char pad6[5];'))

    def test_corrupt_compiler_literal_fails(self):
        import subprocess
        real_run = subprocess.run
        def corrupt_pool(command, **kwargs):
            result = real_run(command, **kwargs)
            if command[0] == 'sh-elf-objcopy':
                output = Path(command[-1])
                data = bytearray(output.read_bytes())
                data[0x3d14 - 0x2f68] ^= 1
                output.write_bytes(data)
            return result
        with patch('c_prefix.subprocess.run', side_effect=corrupt_pool):
            with self.assertRaisesRegex(PrefixError, 'discarded literal differs'):
                self.run_case('f_2f68.c', 0x2f68, 0x3c88)

    def test_changed_retained_c_fails(self):
        with self.assertRaisesRegex(PrefixError, 'compiled prefix differs'):
            self.run_case('f_2f68.c', 0x2f68, 0x3c88, ('k &= 15;', 'k &= 7;'))

    def test_middle_ranges_export_only_selected_functions(self):
        for start, end, name, loads in [(0x1e64, 0x1ede, '_f_1e64', 16),
                                       (0x1fce, 0x2058, '_f_1fce', 0)]:
            with self.subTest(start=start):
                names, manifest = self.run_case('startup_tail.c', start, end,
                                                context_start=0x1278)
                self.assertEqual({n for n in names if n.startswith('_f_')}, {name})
                self.assertEqual(manifest['functions'], [name])
                self.assertEqual(manifest['context_start'], 0x1278)
                self.assertEqual(manifest['kept_bytes'], end-start)
                self.assertEqual(len(manifest['literal_dependencies']), loads)
                self.assertEqual(manifest['mode'], 'c-range')

    def test_middle_full_candidate_still_rejects_indirect_jumps(self):
        with self.assertRaisesRegex(PrefixError, 'indirect jump'):
            self.run_case('startup_tail.c', 0x1c8c, 0x20be, context_start=0x1278)

    def test_player_input_retains_five_functions_with_reviewed_hud_target(self):
        names, manifest = self.run_case('startup_tail.c', 0x29ea, 0x2e4c,
                                        context_start=0x1278, literal_tail_calls=True)
        expected = {'_f_29ea', '_f_2a92', '_f_2c0a', '_f_2d06', '_f_2d54'}
        self.assertEqual({n for n in names if n.startswith('_f_')}, expected)
        self.assertEqual(set(manifest['functions']), expected)
        self.assertEqual(manifest['kept_bytes'], 1122)
        self.assertEqual(manifest['context_bytes'], 7364)
        self.assertEqual(manifest['prefix_sha256'],
                         '145cfb9ae22103251d6c981171c315e7bf065df217e9a9cd49839bba182b7591')
        self.assertEqual(manifest['literal_dependencies'], [])
        self.assertEqual([(p['load_pc'], p['jump_pc'], p['register'], p['literal'],
                           p['symbol'], p['addend'], p['target_rom'])
                          for p in manifest['tail_proofs']],
                         [(0x2bf8, 0x2c06, 1, 0x2cc0, '_f_10788', 0, 0x10788)])

    def test_player_input_rejects_missing_hud_proof_or_changed_logic(self):
        import build
        reviewed = build.reviewed_tail_functions().copy()
        del reviewed['_f_10788']
        with self.assertRaisesRegex(PrefixError, 'noncanonical literal tail function at 0x2cc0'):
            self.run_case('startup_tail.c', 0x29ea, 0x2e4c, context_start=0x1278,
                          literal_tail_calls=True, canonical_functions=reviewed)
        for old, new, address in [
                ('f->b349 < 14', 'f->b349 < 15', '0x2a1b'),
                ('0x63) &&', '0x62) &&', '0x2af3'),
                ('f->w322 >= 100)', 'f->w322 >= 101)', '0x2c2f'),
                ('if (i == j)', 'if (i != j)', '0x2e22')]:
            with self.subTest(address=address):
                with self.assertRaisesRegex(PrefixError, 'differs from ROM at ' + address):
                    self.run_case('startup_tail.c', 0x29ea, 0x2e4c, context_start=0x1278,
                                  mutation=(old, new), literal_tail_calls=True)

    def test_full_startup_range_has_three_proven_literal_tails(self):
        names, manifest = self.run_case('startup_tail.c', 0x1c8c, 0x20be,
                                       context_start=0x1278, literal_tail_calls=True)
        self.assertEqual({n for n in names if n.startswith('_f_')},
                         {'_f_1c8c', '_f_1e64', '_f_1ede', '_f_1fce', '_f_2058'})
        self.assertEqual(manifest['kept_bytes'], 1074)
        self.assertEqual([(p['jump_pc'], p['target_rom']) for p in manifest['tail_proofs']],
                         [(0x1e0e, 0x10942), (0x1fbc, 0x2e6fc), (0x20ba, 0x2e6fc)])
        self.assertTrue(all(p['load_dominates_jump'] and p['single_entry_spine']
                            for p in manifest['tail_proofs']))
        self.assertIn(dict(pc=0x20b8, target=0x2164, size=4, value='0602df7c'),
                      manifest['literal_dependencies'])

    def test_effect_prefix_has_proven_r1_tail(self):
        names, manifest = self.run_case('effect_209a4.c', 0x209a4, 0x20a9c,
                                       literal_tail_calls=True)
        self.assertEqual({n for n in names if n.startswith('_f_')},
                         {'_f_209a4', '_f_20a32'})
        self.assertEqual(manifest['kept_bytes'], 248)
        self.assertEqual([(p['jump_pc'],p['register'],p['target_rom'])
                          for p in manifest['tail_proofs']], [(0x20a90,1,0x17638)])
        self.assertIn(dict(pc=0x20a8c, target=0x20b1c, size=4, value='06016eb8'),
                      manifest['literal_dependencies'])

    def test_gravity_getter_caller_preserves_fixed_point_high_word(self):
        import build
        import subprocess
        from elftools.elf.elffile import ELFFile
        from difftest import sh2emu as emu
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            source = td / 'gravity.c'
            source.write_text((build.ROOT / 'src/field_81cc.c').read_text() +
                              '\nlong gravity_api_probe(struct field *f) { return f_837a(f) >> 16; }\n')
            obj = td / 'gravity.o'
            subprocess.run([str(build.SHCC), build.SHC_VERSION, str(obj), str(source),
                            *build.c_flags(source)], check=True)
            with obj.open('rb') as stream:
                elf = ELFFile(stream)
                text = elf.get_section_by_name('.text').data()
                symbols = {x.name: x['st_value'] for x in elf.get_section_by_name('.symtab').iter_symbols()
                           if x['st_info']['type'] == 'STT_FUNC'}
            base = 0x1000
            entry, callee = base + symbols['_gravity_api_probe'], base + symbols['_f_837a']
            # These inputs model actual ROM table values, independently of
            # the C declaration: 1G and 20G must survive a C caller's ABI.
            for value, expected in [(0x4000, 0), (0x10000, 1), (0x140000, 20)]:
                with self.subTest(value=hex(value)):
                    memory = emu._FlatMem(b'')
                    for i, byte in enumerate(text):
                        memory.w8(base + i, byte, 0)
                    cpu = emu.CPU(memory, memory.r16)
                    cpu.region = (entry, base + len(text))
                    cpu.in_region = lambda pc: False
                    cpu.on_leave = lambda pc: None
                    calls = []
                    def getter(target, ret, pc):
                        self.assertEqual(target, callee)
                        calls.append(target)
                        cpu.R[0] = value
                        return ret
                    cpu.on_call = getter
                    cpu.R[4], cpu.R[15], cpu.pr = 0x50000, 0x100000, 0x4000
                    cpu.run(entry, 100)
                    self.assertEqual(calls, [callee])
                    self.assertEqual(cpu.R[0], expected)
                    self.assertEqual(cpu.R[15], 0x100000)

    def test_real_palette_completed_prefix(self):
        exports, manifest = self.run_case('palette_29bf8.c', 0x29bf8, 0x29f94,
                                         literal_tail_calls=True)
        self.assertEqual(manifest['kept_bytes'], 924)
        self.assertEqual(manifest['literal_dependencies'], [])
        self.assertIn('_f_29cc6', exports)
        self.assertNotIn('_f_29f94', exports)
        self.assertEqual(len(manifest['functions']), 11)
        self.assertEqual(len(manifest['tail_proofs']), 2)

    def test_real_vm_callbacks_and_drawing_range(self):
        exports, manifest = self.run_case('vm_empty_f292.c', 0xf4dc, 0xf574,
                                         context_start=0xf200)
        expected = {f'_f_{a:x}' for a in range(0xf4dc, 0xf518, 4)} | {'_f_f518'}
        self.assertEqual({n for n in exports if n.startswith('_f_')}, expected)
        self.assertEqual(manifest['kept_bytes'], 152)
        self.assertEqual(len(manifest['literal_dependencies']), 4)
        self.assertEqual(manifest.get('tail_proofs', []), [])
        old_exports, old = self.run_case('vm_empty_f292.c', 0xf292, 0xf29a,
                                        context_start=0xf200)
        self.assertEqual({n for n in old_exports if n.startswith('_f_')},
                         {'_f_f292', '_f_f296'})
        self.assertEqual(old['kept_bytes'], 8)

    def test_real_palette_middle_with_reviewed_task_cleanup(self):
        exports, manifest = self.run_case('palette_29bf8.c', 0x29e8c, 0x29f94,
                                         context_start=0x29bf8, literal_tail_calls=True)
        self.assertEqual({n for n in exports if n.startswith('_f_')},
                         {'_f_29e8c', '_f_29ede', '_f_29f24', '_f_29f70'})
        self.assertEqual(manifest['kept_bytes'], 264)
        self.assertEqual(manifest['literal_dependencies'], [])
        self.assertEqual([(p['jump_pc'], p['register'], p['target_rom'])
                          for p in manifest['tail_proofs']],
                         [(0x29eb6, 1, 0x247b0), (0x29ec4, 1, 0x247b0)])

    def test_real_palette_middle_requires_opt_in_and_reviewed_target(self):
        with self.assertRaisesRegex(PrefixError, 'indirect jump'):
            self.run_case('palette_29bf8.c', 0x29e8c, 0x29f94, context_start=0x29bf8)
        with self.assertRaisesRegex(PrefixError, 'noncanonical literal tail function'):
            self.run_case('palette_29bf8.c', 0x29e8c, 0x29f94, context_start=0x29bf8,
                          literal_tail_calls=True, canonical_functions={})

    def test_round_result_completes_the_field_unit(self):
        names, manifest = self.run_case('field_7004.c', 0x7004, 0x7658,
                                        literal_tail_calls=True)
        self.assertEqual(manifest['functions'], ['_f_7004', '_f_7264', '_f_7324'])
        self.assertTrue(set(manifest['functions']).issubset(names))
        self.assertNotIn('_f_7658', names)
        self.assertEqual(manifest['kept_bytes'], 1620)
        self.assertEqual(manifest['context_bytes'], 1620)
        self.assertEqual(manifest['context_sha256'],
                         'e572524fe96a3a64d8f825cadecd20596200abaac9d008b21a951338c9a59d90')
        self.assertEqual([(t['form'], t['stack_increment']) for t in manifest['tail_proofs']],
                         [('A', 32)])

    def test_round_result_rejects_changed_draw_keys_or_mask(self):
        for old, new, addr in [
                ('f->column[0] + x - 13', 'f->column[0] + x - 14', '0x742b'),
                ('f_2e6fc(39);', 'f_2e6fc(38);', '0x747d'),
                (' else {\n\t\t}', '', '0x754e'),
                ('0xfffdbfff', '0xfffdbffe', '0x7643')]:
            with self.subTest(addr=addr):
                with self.assertRaisesRegex(PrefixError, 'differs from ROM at ' + addr):
                    self.run_case('field_7004.c', 0x7004, 0x7658, literal_tail_calls=True,
                                  mutation=(old, new))

    def test_real_ordered_long_tail_ranges(self):
        for filename,start,end,origin,names,form,stack in [
                ('field_7004.c',0x7004,0x7264,None,{'_f_7004'},'A',32),
                ('field_7004.c',0x7004,0x7324,None,{'_f_7004','_f_7264'},'A',32),
                ('field_81cc.c',0x8430,0x8518,0x81cc,{'_f_8430'},'B',12),
                ('field_85d8.c',0x85d8,0x87b8,None,{'_f_85d8'},'C',16)]:
            with self.subTest(start=start,end=end):
                exports,manifest=self.run_case(filename,start,end,context_start=origin,
                                               literal_tail_calls=True)
                self.assertEqual({n for n in exports if n.startswith('_f_')},names)
                self.assertEqual(manifest['kept_bytes'],end-start)
                self.assertEqual([(p['form'],p['stack_increment'])
                                  for p in manifest['tail_proofs']],[(form,stack)])

    def test_real_ordered_long_tails_default_rejected(self):
        for filename,start,end,origin in [('field_7004.c',0x7004,0x7324,None),
                                          ('field_81cc.c',0x8430,0x8518,0x81cc),
                                          ('field_85d8.c',0x85d8,0x87b8,None)]:
            with self.subTest(start=start), self.assertRaisesRegex(PrefixError,'indirect jump'):
                self.run_case(filename,start,end,context_start=origin)

    def test_real_form_c_tail_needs_reviewed_frame_driver(self):
        _, manifest = self.run_case('field_85d8.c', 0x85d8, 0x87b8,
                                    literal_tail_calls=True)
        self.assertEqual([(p['jump_pc'], p['register'], p['literal'], p['target_rom'])
                          for p in manifest['tail_proofs']],
                         [(0x87b4, 3, 0x8878, 0x2b4e8)])
        with self.assertRaisesRegex(PrefixError, 'noncanonical literal tail function'):
            self.run_case('field_85d8.c', 0x85d8, 0x87b8, literal_tail_calls=True,
                          canonical_functions={})

    def test_proof_mode_preserves_previous_middle_spans(self):
        for start, end in [(0x1e64, 0x1ede), (0x1fce, 0x2058)]:
            _, old = self.run_case('startup_tail.c', start, end, context_start=0x1278)
            _, new = self.run_case('startup_tail.c', start, end, context_start=0x1278,
                                   literal_tail_calls=True)
            self.assertEqual(new['tail_proofs'], [])
            for key in ('prefix_sha256', 'functions', 'literal_dependencies'):
                self.assertEqual(old[key], new[key])

    def test_proof_mode_corrupt_discarded_tail_literal_rejected(self):
        import subprocess
        real_run = subprocess.run
        def corrupt_pool(command, **kwargs):
            result = real_run(command, **kwargs)
            if command[0] == 'sh-elf-objcopy':
                output = Path(command[-1])
                data = bytearray(output.read_bytes())
                data[0x2164 - 0x1278 + 3] ^= 1
                output.write_bytes(data)
            return result
        with patch('c_prefix.subprocess.run', side_effect=corrupt_pool):
            with self.assertRaisesRegex(PrefixError, 'discarded literal differs'):
                self.run_case('startup_tail.c', 0x1c8c, 0x20be,
                              context_start=0x1278, literal_tail_calls=True)

    def test_original_elf_tail_relocation_identity_rejected(self):
        # Compile a fresh genuine object for every mutation. Restore a prior
        # compiler-generated linked context in the test-only objcopy hook so
        # byte inequality cannot hide an incomplete provenance check.
        import build
        import io
        import struct
        import subprocess
        from elftools.elf.elffile import ELFFile
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            source = build.ROOT / 'src/startup_tail.c'
            kwargs = dict(rom=build.fn.ROM, shcc=build.SHCC, version=build.SHC_VERSION,
                          flags=build.c_flags(source), symbols=build.read_symbols(),
                          assembler=build.AS, context_start=0x1278, literal_tail_calls=True,
                          canonical_functions=build.reviewed_tail_functions())
            baseline = td / 'baseline.o'
            compile_prefix(source, baseline, 0x1c8c, 0x20be, **kwargs)
            original_bytes = baseline.with_suffix('.context.bin').read_bytes()
            for mutation in ('duplicate', 'overlap', 'type', 'addend', 'local'):
                state = dict(object=False, bytes=False)
                real_run = subprocess.run
                def injected(command, **run_kwargs):
                    result = real_run(command, **run_kwargs)
                    if command[0] == str(build.SHCC):
                        path = Path(command[2])
                        data = bytearray(path.read_bytes())
                        elf = ELFFile(io.BytesIO(data))
                        section = elf.get_section_by_name('.rela.text')
                        self.assertEqual(section['sh_entsize'], 12)
                        records = list(section.iter_relocations())
                        index = next(i for i,r in enumerate(records) if r['r_offset'] == 0xbe8)
                        other = next(i for i,r in enumerate(records) if r['r_offset'] == 0xef0)
                        at = section['sh_offset'] + index*12
                        other_at = section['sh_offset'] + other*12
                        off, info, addend = struct.unpack_from('>IIi', data, at)
                        self.assertEqual((off, info & 255, addend), (0xbe8, 1, 0))
                        if mutation == 'duplicate':
                            data[other_at:other_at+12] = data[at:at+12]
                        elif mutation == 'overlap':
                            struct.pack_into('>IIi', data, other_at, off+2, info & ~255, 0)
                        elif mutation == 'type':
                            struct.pack_into('>IIi', data, at, off, info & ~255, 0)
                        elif mutation == 'addend':
                            struct.pack_into('>IIi', data, at, off, info, 1)
                        else:
                            symbols = elf.get_section(section['sh_link'])
                            local = next(i for i,s in enumerate(symbols.iter_symbols())
                                         if s.name == '_f_20be')
                            self.assertNotEqual(symbols.get_symbol(local)['st_shndx'], 'SHN_UNDEF')
                            struct.pack_into('>IIi', data, at, off, (local << 8) | 1, 0)
                        path.write_bytes(data)
                        state['object'] = True
                    if command[0] == 'sh-elf-objcopy':
                        Path(command[-1]).write_bytes(original_bytes)
                        state['bytes'] = True
                    return result
                output = td / f'{mutation}.o'
                with self.subTest(mutation=mutation), patch('c_prefix.subprocess.run', side_effect=injected):
                    with self.assertRaisesRegex(PrefixError, 'literal tail (relocation|function)'):
                        compile_prefix(source, output, 0x1c8c, 0x20be, **kwargs)
                    self.assertEqual(state, dict(object=True, bytes=True))
                    self.assertFalse(output.exists())
                    self.assertFalse(output.with_suffix('.prefix.json').exists())

    def test_middle_changed_retained_c_rejected(self):
        with self.assertRaisesRegex(PrefixError, 'compiled prefix differs'):
            self.run_case('startup_tail.c', 0x1fce, 0x2058,
                          ('f->w30c &= 0xef78;', 'f->w30c &= 0xef70;'),
                          context_start=0x1278)

    def test_middle_corrupt_external_literal_rejected(self):
        import subprocess
        real_run = subprocess.run
        def corrupt_pool(command, **kwargs):
            result = real_run(command, **kwargs)
            if command[0] == 'sh-elf-objcopy':
                output = Path(command[-1])
                data = bytearray(output.read_bytes())
                data[0x1f2a - 0x1278] ^= 1
                output.write_bytes(data)
            return result
        with patch('c_prefix.subprocess.run', side_effect=corrupt_pool):
            with self.assertRaisesRegex(PrefixError, 'discarded literal differs'):
                self.run_case('startup_tail.c', 0x1e64, 0x1ede, context_start=0x1278)


class GenuineRodataMarkerTests(unittest.TestCase):
    def marker(self, header):
        import build
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / 'case.c'
            src.write_text(header + '\nvoid f(void) {}\n')
            return build.c_genuine_rodata(src)

    def test_marker_is_optional_and_explicit(self):
        self.assertIsNone(self.marker('/* rom: 0x1000 */'))
        self.assertEqual(self.marker('/* genuine-rodata: 0x6032a3c */'), 0x6032a3c)
        for bad in ('/* genuine-rodata: 1 */', '/* genuine-rodata: 0x10 genuine-rodata: 0x20 */',
                    '/* genuine-rodata: */'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.marker(bad)


@unittest.skipUnless(os.environ.get('PREFIX_COMPILE_TESTS') == '1', 'requires nuada SHC/binutils')
class GenuineRodataCompileTests(unittest.TestCase):
    """A synthetic ROM is the only way to get an exact positive control
    before a real unit is size-exact; each negative changes one fact."""
    START = 0x1000
    SOURCE = ('/* flags: -macsave=1 -optimize=1 -speed */\n'
              'extern void f_2bf58(const char *);\n'
              'int f_1000(void) { f_2bf58("GENUINE"); f_2bf58("DATA"); return 1; }\n')

    def setUp(self):
        import build
        self.build = build
        rom = build.fn.ROM
        table = 0x313fc
        self.data_lma, self.data_vma, self.data_size = (
            int.from_bytes(rom[table + 4 * i:table + 4 * i + 4], 'big') for i in (5, 6, 7))
        self.vma = self.data_vma + 0x100
        self.td = tempfile.TemporaryDirectory()
        self.dir = Path(self.td.name)

    def tearDown(self):
        self.td.cleanup()

    def compile(self, rom, *, source=None, end=None, genuine_rodata='default'):
        src = self.dir / 'case.c'
        src.write_text(source or self.SOURCE)
        obj = self.dir / 'kept.o'
        b = self.build
        compile_prefix(src, obj, self.START, end or self.START + 2, rom=rom, shcc=b.SHCC,
                       version=b.SHC_VERSION, flags=b.c_flags(src), symbols=b.read_symbols(),
                       assembler=b.AS,
                       genuine_rodata=self.vma if genuine_rodata == 'default' else genuine_rodata)
        return obj

    def synthetic_rom(self):
        """Run once against the real ROM (rejected), then plant the exact
        compiler output where a genuine link would have put it."""
        from elftools.elf.elffile import ELFFile
        with self.assertRaisesRegex(PrefixError, 'genuine .rodata differs'):
            self.compile(self.build.fn.ROM)
        text = (self.dir / 'kept.context.bin').read_bytes()
        with (self.dir / 'kept.context.elf').open('rb') as f:
            rodata = ELFFile(f).get_section_by_name('.rodata').data()
        rom = bytearray(self.build.fn.ROM)
        rom[self.START:self.START + len(text)] = text
        lma = self.vma - self.data_vma + self.data_lma
        rom[lma:lma + len(rodata)] = rodata
        return rom, self.START + len(text), lma, rodata

    def test_exact_text_and_rodata_at_genuine_address_pass(self):
        rom, end, lma, rodata = self.synthetic_rom()
        obj = self.compile(bytes(rom), end=end)
        manifest = json.loads(obj.with_suffix('.prefix.json').read_text())
        self.assertEqual(manifest['genuine_rodata']['vma'], self.vma)
        self.assertEqual(manifest['genuine_rodata']['rom'], lma)
        self.assertEqual(manifest['genuine_rodata']['size'], len(rodata))
        self.assertIn(b'GENUINE', rodata)
        # The string addresses the retained code loads are the genuine ones.
        code = rom[self.START:end]
        self.assertIn(self.vma.to_bytes(4, 'big'), code)

    def test_changed_rodata_byte_rejected(self):
        rom, end, lma, rodata = self.synthetic_rom()
        rom[lma + rodata.index(b'DATA')] ^= 1
        with self.assertRaisesRegex(PrefixError, 'genuine .rodata differs'):
            self.compile(bytes(rom), end=end)
        self.assertFalse((self.dir / 'kept.o').exists())
        self.assertFalse((self.dir / 'kept.prefix.json').exists())

    def test_wrong_declared_address_rejected(self):
        rom, end, _, _ = self.synthetic_rom()
        for vma in (self.vma + 4, self.vma - 4):
            with self.subTest(vma=vma), self.assertRaisesRegex(PrefixError, 'genuine .rodata differs'):
                self.compile(bytes(rom), end=end, genuine_rodata=vma)

    def test_default_placement_cannot_match_genuine_literals(self):
        rom, end, _, _ = self.synthetic_rom()
        with self.assertRaisesRegex(PrefixError, 'differs from ROM'):
            self.compile(bytes(rom), end=end, genuine_rodata=None)

    def test_address_outside_ram_data_block_rejected(self):
        rom, end, _, _ = self.synthetic_rom()
        for vma in (0x6000000, self.data_vma - 4, self.data_vma + self.data_size - 4, self.vma + 2):
            with self.subTest(vma=vma), self.assertRaisesRegex(PrefixError, 'outside the original RAM data'):
                self.compile(bytes(rom), end=end, genuine_rodata=vma)

    def test_context_without_rodata_rejected(self):
        with self.assertRaisesRegex(PrefixError, 'exactly one nonempty context .rodata'):
            self.compile(self.build.fn.ROM,
                         source='/* flags: -macsave=1 -optimize=1 -speed */\nvoid f_1000(void) {}\n')


if __name__ == '__main__':
    unittest.main()
