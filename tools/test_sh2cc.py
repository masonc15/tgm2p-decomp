"""Freestanding C compiler qualification and independent boot checks."""

import hashlib
import itertools
import json
import random
import re
import shutil
import struct
import tempfile
import unittest
from pathlib import Path

import sh2cc_driver as driver
from difftest import sh2emu
from elftools.elf.elffile import ELFFile
from sh2cc.frontend import Mode, Unit
from sh2cc.typesys import Diagnostic

ROOT = Path(__file__).resolve().parents[1]
MASK = (1 << 32) - 1
FLAGS = ["--sh2cc=" + driver.VERSION]
BOOT = ROOT / "src/boot.c"
PROGRAMS = b"""
unsigned sum(const unsigned char *p, int n) {
    unsigned v = 0;
    while (n > 0) {
        v += *p++;
        n--;
    }
    return v;
}
int lesser(int a, int b) { return a < b ? a : b; }
unsigned rotate(unsigned x) { return x << 7 | x >> 25; }
int select_word(int x, int a, int b) { if (x) return a; return b; }
unsigned count(unsigned x) {
    unsigned n = 0;
    for (; x; x &= x - 1) ++n;
    return n;
}
unsigned combine(unsigned x, unsigned y) { return (x + (y & 0xffff)) ^ (x * 57); }
unsigned difference(unsigned x, unsigned y) { x = y - x; return x; }
unsigned char packed(unsigned x) { return (x ^ (x >> 4)) & 255; }
void write_pair(volatile unsigned short *p, unsigned value) {
    p[1] = value;
    p[0] = value >> 16;
}
"""


def inspect(path):
    with path.open("rb") as f:
        elf = ELFFile(f)
        text = elf.get_section_by_name(".text")
        symbols = elf.get_section_by_name(".symtab")
        entries = {
            x.name: x["st_value"]
            for x in symbols.iter_symbols()
            if x.name and x["st_shndx"] == elf.get_section_index(".text")
        }
        relocs = []
        for sec in elf.iter_sections():
            if sec["sh_type"] in ("SHT_RELA", "SHT_REL"):
                for r in sec.iter_relocations():
                    relocs.append(
                        (
                            r["r_offset"],
                            r["r_info_type"],
                            symbols.get_symbol(r["r_info_sym"]).name,
                            r.entry.get("r_addend", 0),
                        )
                    )
        return text.data(), entries, sorted(relocs)


def compile_source(source, flags=FLAGS):
    with tempfile.TemporaryDirectory() as name:
        path = Path(name) / "output.o"
        driver.compile_c(source, path, flags)
        return inspect(path)


class CPU(sh2emu.CPU):
    def __init__(self, code, origin=0):
        super().__init__(sh2emu._FlatMem(b""), lambda pc: struct.unpack_from(">H", code, pc - origin)[0])
        self.region = origin, origin + len(code)
        self.mem.b.update(enumerate(code, origin))

    def in_region(self, pc):
        return False

    def on_leave(self, pc):
        if pc != 0x12345678:
            raise AssertionError(f"unexpected control transfer to {pc:#x}")

    def call(self, entry, *args):
        self.steps = 0
        self.pr = 0x12345678
        seed = [(i + 14) * 352103035 & MASK for i in range(16)]
        seed[4 : 4 + len(args)] = args
        seed[15] = 0x1000000
        self.R = seed[:]
        self.run(entry, 10000)
        if self.R[8:] != seed[8:]:
            raise AssertionError("callee-save or stack mismatch")
        return self.R[0]


class CompilerTests(unittest.TestCase):
    def test_manifest_substitution_fails(self):
        from unittest.mock import patch

        with (
            patch.object(driver, "PIN_SHA256", "0" * 64),
            self.assertRaisesRegex(ValueError, "manifest"),
        ):
            compile_source(PROGRAMS)

    def test_pin_rejects_drift(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            package = root / "source"
            package.mkdir()
            p = package / "sample.py"
            p.write_text("value = 1\n")
            pins = {"test": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()}}
            driver.stage("test", package, pins, root)
            shutil.rmtree(root / "test")
            p.write_text("value = 2\n")
            with self.assertRaisesRegex(ValueError, "differs"):
                driver.stage("test", package, pins, root)
            (package / "extra.py").write_text("")
            with self.assertRaisesRegex(ValueError, "list changed"):
                driver.stage("test", package, pins, root)
            with self.assertRaisesRegex(ValueError, "version"):
                driver.compile_c(PROGRAMS, root / "wrong.o", ["--sh2cc=0"])

    def test_no_assembly_escape(self):
        for bad in (
            "#pragma inline_asm(foo)\nvoid foo(void) {}",
            "#pragma sh2cc emit(nop)\nvoid x(void) {}",
            'void f(void) { __asm__("nop"); }',
            "void f(void) { _builtin_set_sp(0); }",
            "#pragma sh2cc startup(m)\nvoid m(void) { return; }",
            "#pragma sh2cc global_register(x=R15)\nint x;",
            "int f(void) { return 1 / 0; }",
            "int x[] = {1, 2};",
        ):
            with self.subTest(bad=bad), self.assertRaises(Diagnostic):
                Unit(bad, Mode()).translate()

    @unittest.skipUnless(shutil.which("sh-elf-as"), "needs SH binutils")
    def test_ordinary_functions(self):
        code, entries, relocs = compile_source(PROGRAMS)
        self.assertEqual(relocs, [])
        rng = random.Random(91913)
        cases = [
            ("lesser", 2, lambda x, y: min(sh2emu.s32(x), sh2emu.s32(y))),
            ("rotate", 1, lambda x: (x << 7) | (x >> 25)),
            ("select_word", 3, lambda x, a, b: a if x else b),
            ("count", 1, int.bit_count),
            ("combine", 2, lambda x, y: (x + (y & 65535)) ^ (x * 57)),
            ("difference", 2, lambda x, y: y - x),
            ("packed", 1, lambda x: (x ^ (x >> 4)) & 255),
        ]
        bounds = [0, 1, 255, 0x80000000, 0x7FFFFFFF, MASK]
        for base in (0, 0x100A000):
            cpu = CPU(code, base)
            for name, n, expected in cases:
                values = list(itertools.product(bounds, repeat=n))
                values += [tuple(rng.getrandbits(32) for _ in range(n)) for _ in range(256)]
                for args in values:
                    got = cpu.call(base + entries["_" + name], *args)
                    self.assertEqual(got, expected(*args) & MASK, (name, args))
            data = rng.randbytes(256)
            addr = 0x100000
            cpu.mem.b.update(enumerate(data, addr))
            for i in range(len(data) + 1):
                self.assertEqual(cpu.call(base + entries["_sum"], addr, i), sum(data[:i]))
            cpu.call(base + entries["_write_pair"], addr, 0x1234ABCD)
            self.assertEqual(cpu.mem.r32(addr), 0x1234ABCD)

    @unittest.skipUnless(shutil.which("sh-elf-as"), "needs SH binutils")
    def test_changed_c_changes_results(self):
        for operation, expected in (("+", 35), ("-", 3), ("^", 3), ("*", 304)):
            src = f"unsigned f(unsigned x, unsigned y) {{ return x {operation} y; }}"
            text, names, _ = compile_source(src.encode())
            self.assertEqual(CPU(text).call(names["_f"], 19, 16), expected)
        for bound in (4, 13, 87):
            src = f"int f(int x) {{ if (x < {bound}) return 7; return 8; }}"
            text, names, _ = compile_source(src.encode())
            cpu = CPU(text)
            self.assertEqual(cpu.call(names["_f"], bound - 1), 7)
            self.assertEqual(cpu.call(names["_f"], bound), 8)


@unittest.skipUnless(shutil.which("sh-elf-as"), "needs SH binutils")
class BootTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import build

        cls.source = BOOT.read_bytes()
        cls.flags = build.c_flags(BOOT)
        cls.compiled = compile_source(cls.source, cls.flags)

    def test_names_and_metadata_do_not_select_code(self):
        body = self.source.split(b"\n", 1)[1]
        names = sorted(
            set(
                re.findall(
                    rb"\b(?:[fgd]_[a-f0-9]+|offset|result[s]?|entropy|length|"
                    rb"value|word|seed|sample|ticks|bcr1|code_to|code_from|data_to|"
                    rb"outcome|base|mask|actual|period|report|start|bad_\w+|clear_\w+)\b",
                    body,
                )
            )
        )
        replacements = {v: f"variable{i}".encode() for i, v in enumerate(names)}
        renamed = re.sub(rb"\b\w+\b", lambda m: replacements.get(m[0], m[0]), body)
        self.assertGreater(len(names), 40)
        self.assertNotIn(b"f_400", renamed)
        self.assertNotIn(b"sh2cc=", renamed)
        original, funcs, rel = self.compiled
        actual, newfuncs, newrel = compile_source(renamed, self.flags)

        def rename(name):
            return "_" + replacements[name[1:].encode()].decode()

        self.assertEqual(actual, original)
        self.assertEqual(newfuncs, {rename(n): a for n, a in funcs.items()})
        self.assertEqual(newrel, [(p, t, rename(n), delta) for p, t, n, delta in rel])

    def test_changes_propagate(self):
        text, entries, rel = self.compiled
        for old, new in [
            (b"0xa55a02e2u", b"0xa55a02e3u"),
            (b"++*ticks;", b"*ticks += 5;"),
            (b"0xa8a8a800u", b"0x6b6b6b00u"),
            (b"entropy +=", b"entropy -="),
            (b"goto bad_palette;", b"goto clear_palette;"),
        ]:
            self.assertEqual(self.source.count(old), 1)
            changed, _, _ = compile_source(self.source.replace(old, new), self.flags)
            self.assertNotEqual(changed, text, old)
        changed, _, _ = compile_source(
            self.source.replace(b"        _builtin_nop();\n", b"", 2), self.flags
        )
        self.assertNotEqual(len(changed), len(text))
        changed, new_entries, new_rel = compile_source(
            self.source.replace(b"bss_first = &d_313fc", b"bss_first = &d_31400"), self.flags
        )
        self.assertEqual((changed, new_entries), (text, entries))
        self.assertEqual(
            new_rel, [(p, t, n.replace("_d_313fc", "_d_31400"), off) for p, t, n, off in rel]
        )

    def test_object_boundaries(self):
        data, entries, relocs = self.compiled
        self.assertEqual(len(data), 896)
        starts = [0x400, 0x658, 0x674, 0x67A, 0x680, 0x686, 0x6AC, 0x6DC, 0x710]
        self.assertEqual(entries, {f"_f_{pc:x}": pc - 0x400 for pc in starts})
        self.assertEqual(len(relocs), 15)
        self.assertTrue(all(t == 1 and p % 4 == 0 and d == 0 for p, t, n, d in relocs))
        self.assertEqual(
            [(p, n) for p, t, n, d in relocs if n.startswith("_d_")],
            [
                (0x2A4, "_d_4"),
                (0x360, "_d_313fc"),
                (0x364, "_d_31400"),
                (0x368, "_d_31408"),
                (0x36C, "_d_31404"),
                (0x370, "_d_3140c"),
                (0x374, "_d_31414"),
                (0x378, "_d_31410"),
                (0x37C, "_d_31418"),
            ],
        )

    @unittest.skipUnless((ROOT / "build/report/boot.o").is_file(), "needs make check report")
    def test_complete_objects_and_rom(self):
        self.assertEqual(inspect(ROOT / "build/obj/boot.o"), self.compiled)
        self.assertEqual(inspect(ROOT / "build/report/boot.o"), self.compiled)
        report = json.loads((ROOT / "build/report.json").read_text())
        (boot,) = [u for u in report["units"] if u["name"] == "src/boot"]
        for k, v in {
            "matched_code": 896,
            "total_code": 896,
            "total_functions": 9,
            "matched_functions": 9,
        }.items():
            self.assertEqual(int(boot["measures"][k]), v)
        self.assertEqual(int(report["measures"]["total_code"]), 200698)
        image = (ROOT / "build/tgm2p.bin").read_bytes()
        ref = (ROOT / "build/prog.bin").read_bytes()
        self.assertEqual(
            hashlib.sha256(image[0x400:0x780]).hexdigest(),
            "2e92ba52901823ef3752017e1d07dcd814a25ef45b7eeabe84f709e7e504dc5f",
        )
        self.assertEqual(image, ref)
        self.assertEqual(int.from_bytes(ref[16:20], "big"), 0x658)

    @unittest.skipUnless((ROOT / "build/tgm2p.elf").is_file(), "needs make check")
    def test_reset_alias_is_entry_only(self):
        from types import SimpleNamespace
        from unittest.mock import patch

        import shiftable

        with (
            patch.object(shiftable, "ENTRIES", {0x686: "_f_686"}),
            patch.object(shiftable, "unit_of", return_value=SimpleNamespace(by_symbol=True)),
        ):
            table = {"_soft_reset": 0x686, "_middle": 0x688}
            self.assertEqual(shiftable.symbol_expr([], "_soft_reset", table), "_f_686")
            self.assertIsNone(shiftable.symbol_expr([], "_middle", table))
            self.assertIsNone(shiftable.symbol_expr([], "_f_686", table))


if __name__ == "__main__":
    unittest.main()
