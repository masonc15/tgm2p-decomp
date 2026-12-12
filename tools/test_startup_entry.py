"""Check the startup compiler unit, boot-copied strings and main-loop transfer."""
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest


@unittest.skipUnless(os.environ.get('PREFIX_COMPILE_TESTS') == '1', 'real compiler tests opt in')
class StartupEntryTests(unittest.TestCase):
    def setUp(self):
        import build
        self.src = build.ROOT / 'src/startup_780.c'
        self.rom = build.fn.ROM
        self.targets = build.reviewed_tail_functions()

    def compile(self, src, out, *, base=None, targets=None, tails=True):
        import build
        from c_prefix import compile_prefix
        compile_prefix(src, out, 0x780, 0x1260, rom=self.rom, shcc=build.SHCC,
                       version=build.SHC_VERSION, flags=build.c_flags(src),
                       symbols=build.read_symbols(), assembler=build.AS,
                       literal_tail_calls=tails and build.c_literal_tail_calls(src),
                       canonical_functions=self.targets if targets is None else targets,
                       genuine_rodata=build.c_genuine_rodata(src) if base is None else base)

    def test_complete_startup_and_video_with_genuine_strings(self):
        from elftools.elf.elffile import ELFFile
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'startup.o'
            self.compile(self.src, out)
            expected = self.rom[0x780:0x1260]
            self.assertEqual(out.with_suffix('.prefix.bin').read_bytes(), expected)
            self.assertEqual(out.with_suffix('.context.bin').read_bytes(), expected)
            m = json.loads(out.with_suffix('.prefix.json').read_text())
            self.assertCountEqual(m['functions'], ['_f_780', '_f_1108'])
            self.assertEqual((m['kept_bytes'], m['context_bytes']), (2784, 2784))
            self.assertEqual(m['literal_dependencies'], [])
            with out.with_suffix('.context.elf').open('rb') as f:
                elf = ELFFile(f)
                data = elf.get_section_by_name('.rodata')
                self.assertEqual(data['sh_addr'], 0x6030cfc)
                self.assertEqual(data.data(), self.rom[0x3149c:0x314d1])
                self.assertEqual(m['genuine_rodata'], dict(
                    name='.rodata', vma=0x6030cfc, rom=0x3149c, size=53,
                    sha256=hashlib.sha256(data.data()).hexdigest()))
                defs = {s.name: s['st_value'] for s in elf.get_section_by_name('.symtab').iter_symbols()
                        if s['st_info']['type'] == 'STT_FUNC' and s['st_shndx'] != 'SHN_UNDEF'}
                self.assertEqual(defs, {'_f_780': 0x6000000, '_f_1108': 0x6000988})
            proof, = m['tail_proofs']
            self.assertEqual((proof['form'], proof['load_pc'], proof['jump_pc'], proof['literal']),
                             ('H', 0x10b0, 0x10be, 0x1104))
            self.assertEqual((proof['symbol'], proof['target_rom'], proof['target_ram']),
                             ('_f_9b90', 0x9b90, 0x6009410))
            self.assertEqual(proof['stack_increment'], 32)
            self.assertEqual(proof['provenance_relocation_count'], 1)
            self.assertEqual(proof['effects'][0]['pc'], 0x10ae)
            self.assertEqual(proof['delay_slot']['pc'], 0x10c0)

    def test_changed_string_placement_or_code_is_rejected(self):
        from c_prefix import PrefixError
        source = self.src.read_text()
        for old, new, kwargs, error in [
                ('WORK RAM', 'WORX RAM', {}, 'genuine .rodata differs'),
                ('- Warning! -', '- Warming! -', {}, 'genuine .rodata differs'),
                ('', '', dict(base=0x6030d00), 'genuine .rodata differs'),
                ('', '', dict(base=0x6030cfd), 'outside the original RAM data block'),
                ('f_2e6fc(29)', 'f_2e6fc(28)', {}, 'differs from ROM'),
                ('0x2405ffea = 32', '0x2405ffea = 33', {}, 'differs from ROM'),
                ('', '', dict(tails=False), 'indirect jump'),
                ('', '', dict(targets={k: v for k, v in self.targets.items() if k != '_f_9b90'}),
                 'noncanonical literal tail function')]:
            with self.subTest(case=old, control=error), tempfile.TemporaryDirectory() as td:
                src, out = Path(td) / 'case.c', Path(td) / 'kept.o'
                self.assertIn(old, source)
                src.write_text(source.replace(old, new) if old else source)
                with self.assertRaisesRegex(PrefixError, error):
                    self.compile(src, out, **kwargs)
                self.assertFalse(out.exists())
                self.assertFalse(out.with_suffix('.prefix.json').exists())

    def test_independent_main_loop_entry(self):
        import build
        from c_prefix import compile_prefix
        from elftools.elf.elffile import ELFFile
        src = build.ROOT / 'src/main_loop.c'
        base = self.targets['_f_9b90']
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'main.o'
            compile_prefix(src, out, base, 0x9c0c, rom=self.rom, shcc=build.SHCC,
                           version=build.SHC_VERSION, flags=build.c_flags(src),
                           symbols=build.read_symbols(), assembler=build.AS)
            self.assertEqual(out.with_suffix('.prefix.bin').read_bytes(), self.rom[0x9b90:0x9c0c])
            with out.with_suffix('.context.elf').open('rb') as f:
                elf = ELFFile(f)
                main, = elf.get_section_by_name('.symtab').get_symbol_by_name('_main_loop')
                self.assertEqual(main['st_info']['type'], 'STT_FUNC')
                self.assertEqual(main['st_info']['bind'], 'STB_GLOBAL')
                self.assertEqual(main['st_value'], 0x6009410)
