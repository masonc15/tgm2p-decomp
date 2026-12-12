"""Rebuild the complete field unit at its original RAM address."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


@unittest.skipUnless(os.environ.get('PREFIX_COMPILE_TESTS') == '1', 'requires SHC and binutils')
class FieldSpawnTests(unittest.TestCase):
    start = 0x51f4
    end = 0x7004
    source = 'src/field_51f4.c'

    def compile_unit(self, mutation=None):
        import build
        import objdiff_case
        from elftools.elf.elffile import ELFFile

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            src = root / 'field.c'
            obj = root / 'field.o'
            script = root / 'field.ld'
            linked = root / 'field.elf'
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

    def test_whole_field_object_matches_all_fifteen_entries(self):
        import build
        self.assertIn((self.start, self.end, 'c', self.source), build.read_splits())
        data, roots = self.compile_unit()
        starts = [0x51f4, 0x5262, 0x52b6, 0x5390, 0x541c, 0x5760, 0x579c,
                  0x57d4, 0x5b80, 0x601a, 0x608c, 0x60e8, 0x61d0, 0x667c, 0x67f4]
        self.assertEqual(roots, {f'_f_{a:x}': a for a in starts})
        self.assertEqual(len(data), 7696)
        self.assertEqual(data, build.fn.ROM[self.start:self.end])
        self.assertEqual(hashlib.sha256(data).hexdigest(),
                         'e0eb54c3fb146ccb4153649d5869670530892f8f10d48cc922dcaf4a9ec62381')

    def test_retry_count_collision_guard_and_queue_timer_matter(self):
        import build
        rom = build.fn.ROM[self.start:self.end]
        for old, new, expected in [
                ('tries = 5;', 'tries = 4;', 0x61ea),
                ('if (cfg->w370 != 0)', 'if (cfg->w370)', 0x66bc),
                ('f->cells[f->width + x].timer = 180;', 'f->cells[f->width + x].timer = 181;', 0x6951)]:
            with self.subTest(change=new):
                data, _ = self.compile_unit((old, new))
                pc = next((self.start + i for i, pair in enumerate(zip(data, rom))
                           if pair[0] != pair[1]), None)
                self.assertEqual(pc, expected)
