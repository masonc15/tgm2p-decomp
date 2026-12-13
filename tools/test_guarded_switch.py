"""Independent SH2 fixtures; structural negatives change code AND its oracle."""
from dataclasses import replace
from pathlib import Path
import os
import tempfile
import unittest
from unittest.mock import patch

from c_prefix import PrefixError, validate_prefix, compile_prefix
from switch_proof import OriginalText

START, END, GUARD, MOVA, JUMP, SLOT, TABLE = 0x1000, 0x10c0, 0x1010, 0x101a, 0x101e, 0x1020, 0x1040


def put(data, address, value):
    data[address:address + 2] = value.to_bytes(2, 'big')


def branch(pc, target, opcode=0xa000):
    return opcode | (((target - pc - 4) // 2) & (255 if opcode == 0x8900 else 4095))


def fixture():
    rom = bytearray(0x1100)
    for pc in range(START, END + 4, 2):
        put(rom, pc, 0x0009)
    shape = [0xe10d, 0x3012, branch(GUARD + 4, 0x1090, 0x8900),
             0x4000, 0x6103, 0xc709, 0x001d, 0x0023, 0x0009]
    for i, word in enumerate(shape):
        put(rom, GUARD + i * 2, word)
    # Illegal if BRAF is accidentally given a fallthrough edge.
    put(rom, JUMP + 4, 0xc700)
    targets = [0x105c, 0x1060, 0x1064, 0x1068, 0x1068, 0x1068,
               0x106c, 0x106c, 0x106c, 0x106c, 0x1070, 0x1074, 0x1078]
    for i, target in enumerate(targets):
        put(rom, TABLE + i * 2, target - JUMP - 4)
        put(rom, target, 0x000b)
    put(rom, 0x1090, 0x000b)
    put(rom, END, 0x000b)
    return rom


class GuardedSwitchTests(unittest.TestCase):
    def check(self, mutate=None, *, entries=None, original_change=None, enabled=True,
              proofs=None, compiled_change=None, end=END, **kwargs):
        rom = fixture()
        if mutate:
            mutate(rom)
        code = bytes(rom[START:END + 4])
        entries = entries or {START: '_f_1000', END: '_f_10c0'}
        original = OriginalText(START, code, dict(entries), (), 'fixture-object')
        if original_change:
            original = original_change(original)
        if compiled_change:
            code = compiled_change(code)
        output = [] if proofs is None else proofs
        validate_prefix(code, rom, START, end, entries, context_start=START,
                        guarded_switches=enabled, switch_original=original,
                        switch_proofs=output, **kwargs)
        return output

    def test_positive_thirteen_entries_duplicate_targets_and_owned_delay(self):
        proof, = self.check()
        self.assertEqual(proof['targets'], [0x105c, 0x1060, 0x1064, 0x1068, 0x1068,
                         0x1068, 0x106c, 0x106c, 0x106c, 0x106c, 0x1070, 0x1074, 0x1078])
        self.assertEqual(proof['braf_base'], 0x1022)
        self.assertEqual(proof['table_end'], 0x105a)
        self.assertTrue(proof['guard_dominates_dispatch'])
        self.assertEqual(proof['delay_owner'], JUMP)

    def mask_switch(self, change=None, **kwargs):
        def mask(rom):
            put(rom, GUARD - 4, 0x605d)  # extu.w r5,r0
            put(rom, GUARD - 2, 0x70ff)  # add #-1,r0
            put(rom, GUARD, 0xe10f)
            put(rom, GUARD + 4, branch(GUARD + 4, 0x10a0, 0x8900))
            for i in range(15):
                target = 0x1060 + i * 4
                put(rom, TABLE + i * 2, target - JUMP - 4)
                put(rom, target, 0x000b)
                put(rom, target + 2, 0x0009)
            put(rom, 0x10a0, 0x000b)
            if change:
                change(rom)
        return self.check(mask, **kwargs)

    def test_normalized_mask_dispatch_checks_all_fifteen_cases(self):
        proof, = self.mask_switch()
        self.assertEqual(proof['normalization'], GUARD - 4)
        self.assertEqual(proof['source_range'], [1, 15])
        self.assertEqual(proof['index_range'], [0, 14])
        self.assertEqual(proof['byte_offset_range'], [0, 28])
        self.assertEqual(proof['table_end'], TABLE + 30)
        self.assertEqual(proof['targets'], list(range(0x1060, 0x109c, 4)))
        self.assertEqual(proof['default'], 0x10a0)
        self.assertTrue(proof['complete_cfg_checked'])
        self.assertEqual(proof['spine_predecessors'][str(GUARD)], [GUARD - 2])
        with self.assertRaisesRegex(PrefixError, 'MOVA'):
            self.mask_switch(enabled=False)

    def test_normalized_mask_rejects_bad_normalization_and_alternate_entry(self):
        for pc, value in [(GUARD - 4, 0x605f), (GUARD - 4, 0x604d),
                          (GUARD - 2, 0x70fe), (GUARD, 0xe110), (GUARD + 2, 0x3013),
                          (GUARD + 4, 0x8b00), (SLOT, 0x000b),
                          (START, branch(START, GUARD, 0x8900)),
                          (START, branch(START, GUARD - 2, 0x8900))]:
            with self.subTest(pc=hex(pc), value=hex(value)), self.assertRaises(PrefixError):
                self.mask_switch(lambda r: put(r, pc, value))

    def test_normalized_mask_checks_last_two_entries_and_relocations(self):
        for pc in [TABLE + 26, TABLE + 28]:
            for dst in [TABLE + 28, 0x1060, 0x10a0, END, 0x1099]:
                with self.subTest(pc=hex(pc), target=hex(dst)), self.assertRaises(PrefixError):
                    self.mask_switch(lambda r: put(r, pc, dst - JUMP - 4))
        for addr in [GUARD - 4, MOVA, SLOT, TABLE + 26, TABLE + 28]:
            with self.subTest(relocation=hex(addr)), self.assertRaisesRegex(PrefixError, 'relocat'):
                self.mask_switch(original_change=lambda x: replace(x, relocations=((addr, 4),)))
            def change_original(obj):
                raw = bytearray(obj.data)
                raw[addr - START] ^= 1
                return replace(obj, data=bytes(raw))
            with self.subTest(original=hex(addr)), self.assertRaisesRegex(PrefixError, 'ELF'):
                self.mask_switch(original_change=change_original)

    def test_default_still_rejects(self):
        with self.assertRaisesRegex(PrefixError, 'MOVA'):
            self.check(enabled=False)

    def test_all_fixed_shape_bit_changes_reject(self):
        baseline = fixture()
        for pc in [GUARD, GUARD + 2, GUARD + 6, GUARD + 8, MOVA + 2, JUMP, SLOT]:
            word = int.from_bytes(baseline[pc:pc + 2], 'big')
            for bit in range(16):
                with self.subTest(pc=hex(pc), bit=bit), self.assertRaises(PrefixError):
                    self.check(lambda r, pc=pc, v=word ^ (1 << bit): put(r, pc, v))

    def test_guard_branches_wrong_or_delayed(self):
        for op in [0x8b3c, 0x8d3c, 0x8f3c, 0x0009, 0x8900]:
            with self.subTest(op=hex(op)), self.assertRaises(PrefixError):
                self.check(lambda r: put(r, GUARD + 4, op))

    def test_invalid_bound_counts_and_truncated_retention(self):
        for bound in [0, 12, 14, 255]:
            with self.subTest(bound=bound), self.assertRaises(PrefixError):
                self.check(lambda r: put(r, GUARD, 0xe100 | bound))
        for finish in [TABLE, TABLE + 24, TABLE + 25, TABLE + 26]:
            with self.subTest(end=finish), self.assertRaises(PrefixError):
                self.check(end=finish, entries={START: '_f_1000', finish: f'_f_{finish:x}', END: '_f_10c0'})

    def test_every_interior_function_root_rejects(self):
        for pc in range(GUARD + 2, SLOT + 2, 2):
            entries = {START: '_f_1000', pc: f'_f_{pc:x}', END: '_f_10c0'}
            with self.subTest(pc=hex(pc)), self.assertRaises(PrefixError):
                self.check(entries=entries)

    def test_late_case_edges_into_every_spine_point_and_slot(self):
        for target in range(GUARD + 2, SLOT + 2, 2):
            for op in [0xa000, 0xb000, 0x8900]:
                with self.subTest(target=hex(target), op=hex(op)), self.assertRaises(PrefixError):
                    self.check(lambda r: put(r, 0x105c, branch(0x105c, target, op)))

    def test_other_root_late_edges_both_worklist_orders(self):
        for target in range(GUARD + 2, SLOT + 2, 2):
            for reverse in [False, True]:
                pairs = [(START, '_f_1000'), (0x10b0, '_f_10b0'), (END, '_f_10c0')]
                if reverse:
                    pairs.reverse()
                with self.subTest(target=hex(target), reverse=reverse), self.assertRaises(PrefixError):
                    self.check(lambda r: put(r, 0x10b0, branch(0x10b0, target)), entries=dict(pairs))

    def test_early_bypass_and_guard_in_delay_slot(self):
        for target in range(GUARD + 2, SLOT + 2, 2):
            with self.subTest(target=hex(target)), self.assertRaises(PrefixError):
                self.check(lambda r: put(r, START, branch(START, target)))
        with self.assertRaises(PrefixError):
            self.check(lambda r: put(r, GUARD - 2, branch(GUARD - 2, GUARD + 2)))

    def test_relocation_overlaps_from_before_inside_and_last_byte(self):
        for address in range(TABLE - 3, TABLE + 26):
            with self.subTest(address=hex(address)), self.assertRaisesRegex(PrefixError, 'relocation'):
                self.check(original_change=lambda o: replace(o, relocations=((address, 4),)))

    def test_nonoverlapping_relocations_allowed(self):
        self.check(original_change=lambda o: replace(o, relocations=((TABLE - 4, 4), (TABLE + 26, 4))))

    def test_original_table_and_original_roots_required(self):
        for change in [lambda o: None, lambda o: replace(o, entries={}),
                       lambda o: replace(o, origin=START + 2),
                       lambda o: replace(o, data=o.data[:-1]),
                       lambda o: replace(o, data=o.data[:TABLE - START] + b'xx' + o.data[TABLE - START + 2:])]:
            with self.subTest(change=change), self.assertRaises(PrefixError):
                self.check(original_change=change)

    def test_following_actual_root_and_nominal_owner_required(self):
        for entries in [{START: '_f_1000'}, {START: '_f_1002', END: '_f_10c0'},
                        {START: 'anonymous', END: '_f_10c0'}]:
            with self.subTest(entries=entries), self.assertRaises(PrefixError):
                self.check(entries=entries)

    def test_target_boundaries_data_spine_and_slot_reject(self):
        for target in [START - 2, GUARD, SLOT, TABLE - 2, TABLE, TABLE + 24,
                       0x105d, 0x1062, END, END + 2, 0x2000]:
            with self.subTest(target=hex(target)), self.assertRaises(PrefixError):
                self.check(lambda r: put(r, TABLE, (target - JUMP - 4) & 65535))

    def test_default_destinations_reject(self):
        for target in [START - 2, GUARD, GUARD + 2, SLOT, TABLE, TABLE + 24, 0x105e, END, END + 2]:
            with self.subTest(target=hex(target)), self.assertRaises(PrefixError):
                self.check(lambda r: put(r, GUARD + 4, branch(GUARD + 4, target, 0x8900)))

    def test_valid_alternate_default_and_table_target_allowed(self):
        self.check(lambda r: put(r, GUARD + 4, branch(GUARD + 4, 0x105c, 0x8900)))
        self.check(lambda r: put(r, TABLE, 0x1078 - JUMP - 4))

    def test_mova_bad_extents(self):
        for op in [0xc700, 0xc701, 0xc727, 0xc7ff]:
            with self.subTest(op=hex(op)), self.assertRaises(PrefixError):
                self.check(lambda r: put(r, MOVA, op))

    def test_table_literal_alias_rejected(self):
        # Normal PC-relative long load at the entry reads the first table word.
        op = 0xd300 | ((TABLE - ((START + 4) & ~3)) // 4)
        with self.assertRaisesRegex(PrefixError, 'aliases'):
            self.check(lambda r: put(r, START, op))

    def test_case_target_in_normal_literal_pool_rejected(self):
        op = 0xd300 | ((0x105c - ((START + 4) & ~3)) // 4)
        with self.assertRaises(PrefixError):
            self.check(lambda r: put(r, START, op))

    def test_new_unsupported_transfer_and_no_partial_publication(self):
        for word in [0xc700, 0x0023, 0x0003, 0x412b, 0xc300]:
            proofs = [{'old': 'sentinel'}]
            with self.subTest(word=hex(word)), self.assertRaises(PrefixError):
                self.check(lambda r: put(r, 0x1078, word), proofs=proofs)
            self.assertEqual(proofs, [{'old': 'sentinel'}])

    def test_raw_mismatch_remains_independent(self):
        with self.assertRaisesRegex(PrefixError, 'differs from ROM'):
            self.check(compiled_change=lambda b: b'xx' + b[2:])

    def test_mixed_tail_mode_rejected(self):
        with self.assertRaisesRegex(PrefixError, 'mixed'):
            self.check(tail_provenance={}, canonical_functions={})


@unittest.skipUnless(os.environ.get('PREFIX_COMPILE_TESTS') == '1', 'requires nuada SHC/binutils')
class SwitchCompileTests(unittest.TestCase):
    def run_compile(self, td, source=None, **kwargs):
        import build
        source = source or build.ROOT / 'src/fixtures/rank_switch_14b10.c'
        out = Path(td) / 'switch.o'
        compile_prefix(source, out, 0x14b10, 0x14bce, rom=build.fn.ROM,
                       shcc=build.SHCC, version=build.SHC_VERSION,
                       flags=build.c_flags(source), symbols=build.read_symbols(),
                       assembler=build.AS, context_start=0x149b4, **kwargs)
        return out

    def test_cell_renderer_mask_table_and_shared_literals(self):
        import build
        import json
        from elftools.elf.elffile import ELFFile
        src = build.ROOT / 'src/draw_163fc.c'
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'field.o'

            def compile_field(enabled, rom=build.fn.ROM):
                compile_prefix(src, out, 0x163fc, 0x16938, rom=rom, shcc=build.SHCC,
                               version=build.SHC_VERSION, flags=build.c_flags(src),
                               symbols=build.read_symbols(), assembler=build.AS,
                               guarded_switches=enabled)

            compile_field(True)
            self.assertEqual(out.with_suffix('.prefix.bin').read_bytes(),
                             build.fn.ROM[0x163fc:0x16938])
            with out.with_suffix('.context.o').open('rb') as f:
                elf = ELFFile(f)
                functions = {s.name: s['st_value'] + 0x163fc
                             for s in elf.get_section_by_name('.symtab').iter_symbols()
                             if s['st_info']['type'] == 'STT_FUNC' and s['st_shndx'] != 'SHN_UNDEF'}
                self.assertEqual(functions, {'_f_163fc': 0x163fc, '_f_16938': 0x16938})
            manifest = json.loads(out.with_suffix('.prefix.json').read_text())
            self.assertEqual(manifest['functions'], ['_f_163fc'])
            self.assertEqual(manifest['context_bytes'], 3424)
            self.assertEqual(out.with_suffix('.context.bin').read_bytes(),
                             build.fn.ROM[0x163fc:0x1715c])
            self.assertEqual(manifest['kept_bytes'], 1340)
            self.assertEqual([(d['pc'], d['target'], d['size'])
                              for d in manifest['literal_dependencies']], [
                (0x168b6, 0x169a4, 2), (0x168bc, 0x169b4, 4), (0x168d4, 0x169a6, 2),
                (0x168f2, 0x169a8, 2), (0x16900, 0x169b8, 4), (0x16908, 0x169bc, 4),
                (0x1690e, 0x169c0, 4), (0x16910, 0x169aa, 2), (0x16914, 0x169b4, 4)])
            proof, = manifest['switch_proofs']
            self.assertEqual(proof['family'], 'sh2-normalized15-r5-r0-r1-v1')
            self.assertEqual(proof['guard'], 0x1662a)
            self.assertEqual(proof['normalization'], 0x16626)
            self.assertEqual(proof['default'], 0x166c0)
            self.assertEqual(proof['targets'], [
                0x1666c, 0x16678, 0x166ae, 0x16666, 0x1667e, 0x16690, 0x166a8,
                0x16672, 0x16684, 0x1668a, 0x1669c, 0x166b4, 0x16696, 0x166a2, 0x166ba])
            self.assertEqual(bytes.fromhex(proof['table_hex']), build.fn.ROM[0x16648:0x16666])
            self.assertTrue(proof['guard_dominates_dispatch'])
            with self.assertRaisesRegex(PrefixError, 'MOVA'):
                compile_field(False)
            self.assertFalse(out.exists())
            for pc, reason in [(0x16665, 'differs from ROM'), (0x169c3, 'discarded literal')]:
                changed = bytearray(build.fn.ROM)
                changed[pc] ^= 1
                with self.subTest(pc=hex(pc)), self.assertRaisesRegex(PrefixError, reason):
                    compile_field(True, bytes(changed))
                self.assertFalse(out.with_suffix('.prefix.json').exists())

    def test_queued_renderer_rejects_changed_batch_or_allocation(self):
        import build
        src = build.ROOT / 'src/draw_163fc.c'
        original = src.read_text()
        with tempfile.TemporaryDirectory() as td:
            changed = Path(td) / src.name
            out = Path(td) / 'field.o'
            for old, new in [('n = 31;', 'n = 30;'), ('if (0) size = 16;', ''),
                             ('if (col) buf += 31;', '')]:
                self.assertEqual(original.count(old), 1)
                changed.write_text(original.replace(old, new))
                with self.subTest(old=old), self.assertRaisesRegex(PrefixError, 'differs from ROM'):
                    compile_prefix(changed, out, 0x163fc, 0x1715c, rom=build.fn.ROM,
                                   shcc=build.SHCC, version=build.SHC_VERSION,
                                   flags=build.c_flags(src), symbols=build.read_symbols(),
                                   assembler=build.AS, guarded_switches=True)
                self.assertFalse(out.exists())
                self.assertFalse(out.with_suffix('.prefix.json').exists())

    def test_attract_unit_roots_and_dispatch(self):
        import build
        import json
        from elftools.elf.elffile import ELFFile
        with tempfile.TemporaryDirectory() as td:
            src = build.ROOT / 'src/rank_tail_149b4.c'
            out = self.run_compile(td, source=src, guarded_switches=True)
            self.assertEqual(out.with_suffix('.context.bin').read_bytes(),
                             build.fn.ROM[0x149b4:0x15f10])
            with out.with_suffix('.context.o').open('rb') as f:
                elf = ELFFile(f)
                functions = {s.name: s['st_value'] + 0x149b4
                             for s in elf.get_section_by_name('.symtab').iter_symbols()
                             if s['st_info']['type'] == 'STT_FUNC' and s['st_shndx'] != 'SHN_UNDEF'}
            roots = [0x149b4, 0x14a08, 0x14b10, 0x14bce, 0x14d50, 0x14f1c, 0x15104, 0x152d4, 0x15794]
            self.assertEqual(functions, {f'_f_{addr:x}': addr for addr in roots})
            manifest = json.loads(out.with_suffix('.prefix.json').read_text())
            self.assertEqual(manifest['functions'], ['_f_14b10'])
            self.assertEqual(manifest['kept_bytes'], 190)
            switch, = manifest['switch_proofs']
            self.assertEqual(switch['table'], 0x14b58)
            with self.assertRaisesRegex(PrefixError, 'MOVA'):
                self.run_compile(td, source=src)

    def test_real_candidate_opt_in_and_default_stale_output_rejection(self):
        import json
        with tempfile.TemporaryDirectory() as td:
            out = self.run_compile(td, guarded_switches=True)
            manifest = json.loads(out.with_suffix('.prefix.json').read_text())
            self.assertEqual(manifest['kept_bytes'], 190)
            self.assertEqual(manifest['functions'], ['_f_14b10'])
            self.assertEqual(len(manifest['switch_proofs']), 1)
            self.assertEqual(manifest['switch_proofs'][0]['table'], 0x14b58)
            with self.assertRaisesRegex(PrefixError, 'MOVA'):
                self.run_compile(td)
            self.assertFalse(out.exists())
            self.assertFalse(out.with_suffix('.prefix.json').exists())

    def test_original_elf_loader_rejects_unknown_relocation_and_alias(self):
        import io
        from elftools.elf.elffile import ELFFile
        from elftools.elf.relocation import RelocationSection
        with tempfile.TemporaryDirectory() as td:
            out = self.run_compile(td, guarded_switches=True)
            obj = out.with_suffix('.context.o')
            raw = obj.read_bytes()
            elf = ELFFile(io.BytesIO(raw))
            text_index = next(i for i, s in enumerate(elf.iter_sections()) if s.name == '.text')
            relocs = next(s for s in elf.iter_sections()
                          if isinstance(s, RelocationSection) and s['sh_info'] == text_index)
            self.assertGreater(relocs.num_relocations(), 0)
            modified = bytearray(raw)
            # ELF32 r_info: replace the relocation type with an unknown width.
            modified[relocs['sh_offset'] + 7] = 255
            obj.write_bytes(modified)
            with self.assertRaisesRegex(PrefixError, 'unsupported text relocation'):
                OriginalText.read(obj, 0x149b4, PrefixError)
            symbols = elf.get_section_by_name('.symtab')
            funcs = [(i, s) for i, s in enumerate(symbols.iter_symbols())
                     if s['st_shndx'] == text_index and s['st_info']['type'] == 'STT_FUNC']
            modified = bytearray(raw)
            i, symbol = funcs[1]
            off = symbols['sh_offset'] + i * symbols['sh_entsize'] + 4
            modified[off:off + 4] = funcs[0][1]['st_value'].to_bytes(4, 'big')
            obj.write_bytes(modified)
            with self.assertRaisesRegex(PrefixError, 'ambiguous function aliases'):
                OriginalText.read(obj, 0x149b4, PrefixError)

    def test_source_change_rejected_after_compiling_snapshot(self):
        import build
        import subprocess
        real_run = subprocess.run
        with tempfile.TemporaryDirectory() as td:
            source = Path(td) / 'case.c'
            source.write_bytes((build.ROOT / 'src/fixtures/rank_switch_14b10.c').read_bytes())
            def run(argv, **kwargs):
                result = real_run(argv, **kwargs)
                if str(argv[0]) == str(build.SHCC):
                    self.assertNotEqual(Path(argv[3]), source)
                    source.write_text('changed while compiler ran')
                return result
            with patch('c_prefix.subprocess.run', side_effect=run):
                with self.assertRaisesRegex(PrefixError, 'source changed'):
                    self.run_compile(td, source=source, guarded_switches=True)
            self.assertFalse((Path(td) / 'switch.o').exists())
            self.assertFalse((Path(td) / 'switch.prefix.json').exists())

    def test_build_header_requires_exact_marker_and_separate_mode(self):
        import build
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / 'marker.c'
            for header in ['guarded-switches: 0', 'guarded-switches: 2',
                           'guarded-switches: 1 guarded-switches: 1',
                           'guarded-switches: 1 literal-tail-calls: 1',
                           'guarded-switches: 1 leaf-argument-tails: 1']:
                p.write_text('/* ' + header + ' */\n')
                with self.subTest(header=header), self.assertRaises(ValueError):
                    build.c_guarded_switches(p)
            p.write_text('/* guarded-switches: 1 */\n')
            self.assertTrue(build.c_guarded_switches(p))
            p.write_text('/* ordinary */\n')
            self.assertFalse(build.c_guarded_switches(p))

    def test_packaging_failure_cannot_publish_old_manifest(self):
        import subprocess
        real_run = subprocess.run
        def run(argv, **kwargs):
            if '-no-pad-sections' in argv:
                raise subprocess.CalledProcessError(1, argv)
            return real_run(argv, **kwargs)
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'switch.o'
            out.write_bytes(b'old')
            out.with_suffix('.prefix.json').write_text('{}')
            with patch('c_prefix.subprocess.run', side_effect=run):
                with self.assertRaises(subprocess.CalledProcessError):
                    self.run_compile(td, guarded_switches=True)
            self.assertFalse(out.exists())
            self.assertFalse(out.with_suffix('.prefix.json').exists())


if __name__ == '__main__':
    unittest.main()
