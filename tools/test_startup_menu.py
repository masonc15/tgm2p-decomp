"""Rebuild the complete startup unit at its original RAM address."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


@unittest.skipUnless(os.environ.get('PREFIX_COMPILE_TESTS') == '1', 'requires SHC and binutils')
class StartupMenuTests(unittest.TestCase):
    start = 0x1278
    end = 0x2f3c
    source = 'src/startup_tail.c'

    def compile_unit(self, mutation=None):
        import build
        import objdiff_case
        from elftools.elf.elffile import ELFFile

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            src = root / 'startup.c'
            obj = root / 'startup.o'
            script = root / 'startup.ld'
            linked = root / 'startup.elf'
            source = (build.ROOT / self.source).read_text()
            if mutation:
                old, new = mutation
                self.assertIn(old, source)
                source = source.replace(old, new, 1)
            src.write_text(source)
            subprocess.run([str(build.SHCC), build.SHC_VERSION, str(obj), str(src),
                            *build.c_flags(src)], check=True)
            symbols = build.read_symbols()
            definitions = []
            with obj.open('rb') as f:
                elf = ELFFile(f)
                self.assertEqual([s.name for s in elf.iter_sections()
                                  if s['sh_flags'] & 2 and s['sh_size']], ['.text'])
                for sym in elf.get_section_by_name('.symtab').iter_symbols():
                    if sym.name and sym['st_shndx'] == 'SHN_UNDEF':
                        address = objdiff_case.symbol_addr(sym.name, symbols, {})
                        self.assertIsNotNone(address, sym.name)
                        definitions.append(f'{sym.name} = {address:#x};')
            base = objdiff_case.ram(self.start)
            script.write_text('\n'.join(definitions) +
                              f'\nSECTIONS {{ .text {base:#x} : {{ *(.text) }} }}\n')
            subprocess.run(['sh-elf-ld', '-T', str(script), '-o', str(linked), str(obj)], check=True)
            with linked.open('rb') as f:
                elf = ELFFile(f)
                text = elf.get_section_by_name('.text')
                self.assertEqual(text['sh_addr'], base)
                roots = {sym.name: sym['st_value'] - base + self.start
                         for sym in elf.get_section_by_name('.symtab').iter_symbols()
                         if sym['st_info']['type'] == 'STT_FUNC' and sym['st_shndx'] != 'SHN_UNDEF'}
                return text.data(), roots

    def test_complete_startup_object_matches_all_nineteen_entries(self):
        import build
        self.assertIn((self.start, self.end, 'c', self.source), build.read_splits())
        data, roots = self.compile_unit()
        starts = [0x1278, 0x12e2, 0x1340, 0x1896, 0x18ca, 0x1914, 0x1c8c,
                  0x1e64, 0x1ede, 0x1fce, 0x2058, 0x20be, 0x29ea, 0x2a92,
                  0x2c0a, 0x2d06, 0x2d54, 0x2e4c, 0x2efc]
        self.assertEqual(roots, {f'_f_{a:x}': a for a in starts})
        self.assertEqual(len(data), 7364)
        self.assertEqual(data, build.fn.ROM[self.start:self.end])
        self.assertEqual(hashlib.sha256(data).hexdigest(),
                         'f8ec962f82d12cc35e72137fc99af53223c1363449d2bb1dc08d4c426e1774b6')
        menu = data[0x20be - self.start:0x29ea - self.start]
        self.assertEqual(len(menu), 2348)
        self.assertEqual(hashlib.sha256(menu).hexdigest(),
                         '2510ca935691a26e07a7a73197f353c33ae514be309da1bedef3981ac667ee1b')

    def test_menu_mask_limit_peer_states_and_palette_order_matter(self):
        import build
        rom = build.fn.ROM[self.start:self.end]
        for old, new, expected in [
                ('mode = 0x10000000;', 'mode = 0x20000000;', 0x216c),
                ('f->w300[0] %= 5;', 'f->w300[0] %= 6;', 0x2553),
                ('mode |= (state == 7)', 'mode |= (state == 6)', 0x28cf),
                ('mode |= (state == 11)', 'mode |= (state == 12)', 0x28d7),
                ('f_2af5e(14, 1, 0x68b10);', '', 0x23e2),
                ('f_2af5e(x, 16, 0x65310);', '', 0x20f4),
                ('f_2af5e(x, 16, 0x64b10);', '', 0x20f4)]:
            with self.subTest(change=old):
                data, _ = self.compile_unit((old, new))
                pc = next((self.start + i for i, pair in enumerate(zip(data, rom))
                           if pair[0] != pair[1]), None)
                self.assertEqual(pc, expected)
