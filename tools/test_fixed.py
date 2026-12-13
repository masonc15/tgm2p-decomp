"""Check SH-2 word products and the generated SHC header interface."""

import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import check_fixed as fixed
import sh2cc_driver as driver
import test_sh2cc as helpers
from sh2cc.frontend import Mode, Unit
from sh2cc.inline import expand
from sh2cc.typesys import Diagnostic

import build

ROOT = fixed.ROOT
READY = (ROOT / "build/tgm2p.elf").is_file() and (ROOT / "build/report.json").is_file()


class HeaderTests(unittest.TestCase):
    def test_sources_have_no_assembler(self):
        includes = []
        for src in sorted((ROOT / "src").rglob("*")):
            if not src.is_file():
                continue
            self.assertNotIn(src.suffix.lower(), (".s", ".asm", ".src", ".o", ".bin"))
            if src.suffix not in (".h", ".c"):
                continue
            text = src.read_text()
            self.assertNotRegex(
                text, r"(?im)\binline_asm\b|\b(?:__?|_builtin_)?asm(?:__)?\s*\(|^\s*#\s*pragma\s+asm\b"
            )
            if '#include "inline/' in text:
                includes.append(src.stem)
                self.assertTrue(build.always_compile(src, build.c_flags(src)))
        self.assertEqual(
            includes, ["board_28334", "f_2bc64", "vm_ef04", "vm_f6f8", "wave_27e70", "wave_loop_27e90"]
        )

    def test_header_is_only_a_compiler_interface(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            src = work / "client.c"
            src.write_bytes(fixed.CALLER)
            driver.headers(src, fixed.SOURCE.parent, work)
            stub = (work / "inline/fixed.h").read_text()
            lines = stub[stub.index("{") + 1 : stub.index("}")].strip()
            self.assertRegex(lines, r'^\.INCLUDE "cc\d+\.src"$')
            leaf = work / lines.split('"')[1]
            original = fixed.SOURCE.read_text()
            another = (
                original.replace("fixmul", "weighted")
                .replace("int a, int b", "int k, int m")
                .replace(")b * a", ")m * k")
            )

            def compile_text(text):
                return expand(Unit(text, Mode()))[0][2]

            self.assertEqual(leaf.read_text(), compile_text(another))
            self.assertNotEqual(leaf.read_text(), compile_text(another.replace("<< 16", "<< 17")))

    def test_no_literal_or_instruction_escape(self):
        bad = [
            "#pragma inline_asm(a)\nint a(void) {return 0;}",
            "int foo(int a) {return a;}",
            "static inline int foo(int a) {return 0x12345678;}",
            "static inline int foo(int a) {return a ? a : 2;}",
            "static inline int foo(int a) {return (long long)a*a >> 64;}",
            "static inline int foo(int a) {return ((long long)a*a) << 8;}",
            "static inline int foo(int a, unsigned b) {return ((long long)a*b)>>4;}",
            'static inline int foo(int a) {return __asm__("nop");}',
            'static inline int foo(int a) {return "nop";}',
        ]
        for program in bad:
            with self.subTest(program=program), self.assertRaises(Diagnostic):
                expand(Unit(program, Mode()))

    @unittest.skipUnless(shutil.which("sh-elf-as"), "needs SH binutils")
    def test_all_product_bit_offsets(self):
        programs = []
        functions = {}
        for prefix, kind in [("s", "int"), ("u", "unsigned int")]:
            wide = "long long" if prefix == "s" else "unsigned long long"
            for n in range(64):
                name = f"{prefix}_{n}"
                programs.append(f"{kind} {name}({kind} x,{kind} y){{ return (({wide})x*y)>>{n}; }}")
                functions["_" + name] = (prefix, n)
        code, entries, relocs = helpers.compile_source("\n".join(programs).encode())
        self.assertFalse(relocs)
        cpu = helpers.CPU(code)
        for a, b in fixed.samples(45):
            a, b = a & helpers.MASK, b & helpers.MASK
            for name, (kind, n) in functions.items():
                product = helpers.sh2emu.s32(a) * helpers.sh2emu.s32(b) if kind == "s" else a * b
                self.assertEqual(
                    cpu.call(entries[name], a, b), product >> n & helpers.MASK, (name, a, b)
                )


@unittest.skipUnless(READY, "needs make split check report")
class ProductTests(unittest.TestCase):
    def test_all_inlined_locations(self):
        with tempfile.TemporaryDirectory() as tmp:
            leaf = fixed.standalone(Path(tmp))
            data = fixed.image()
            self.assertEqual(fixed.verify(data, leaf), (49, 324))
            altered = bytearray(data)
            altered[fixed.sites(data, leaf)[0]] ^= 1
            with self.assertRaises(AssertionError):
                fixed.sites(altered, leaf)

    def test_context_proofs_pin_header(self):
        digest = hashlib.sha256(fixed.SOURCE.read_bytes()).hexdigest()
        proofs = sorted((ROOT / "build/obj").glob("wave*.prefix.json"))
        self.assertEqual(len(proofs), 2)
        for p in proofs:
            self.assertEqual(json.loads(p.read_text())["inline_headers_sha256"], {"fixed.h": digest})

    def test_header_edits_change_the_unmodified_caller(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            inc = root / "src/inline"
            inc.mkdir(parents=True)
            tools = root / "tools"
            shc = tools / "shc_probe/shcc.sh"
            shc.parent.mkdir(parents=True)
            shutil.copy2(build.SHCC, shc)
            for f in ["shc_probe/inline_asm", "sh2cc", "sh2cc_driver.py"]:
                (tools / f).symlink_to(ROOT / "tools" / f)
            src = root / "caller.c"
            src.write_bytes(fixed.CALLER)
            obj = root / "caller.o"

            def compile_with(header):
                (inc / "fixed.h").write_text(header)
                subprocess.run(
                    [shc, build.SHC_VERSION, obj, src, "-macsave=1", "-optimize=1", "-speed"], check=True
                )
                code, entries, relocs = helpers.inspect(obj)
                self.assertEqual((entries, relocs), ({".text": 0, "_sample": 0}, []))
                return code

            text = fixed.SOURCE.read_text()
            code = compile_with(text)
            self.assertEqual(code, fixed.standalone(root))
            samples = list(fixed.samples(30))
            for header, op in [
                (text.replace("<< 16", "<< 17"), lambda a, b: (a * b) >> 15),
                (text.replace("<< 16", "<< 8"), lambda a, b: (a * b) >> 24),
                (re.sub(r"return .*?;", "return a ^ b;", text), lambda a, b: a ^ b),
                (re.sub(r"return .*?;", "return a - b;", text), lambda a, b: a - b),
            ]:
                new = compile_with(header)
                self.assertNotEqual(new, code)
                cpu = helpers.CPU(new)
                for x, y in samples:
                    a, b = helpers.sh2emu.s32(x & helpers.MASK), helpers.sh2emu.s32(y & helpers.MASK)
                    self.assertEqual(
                        cpu.call(0, a & helpers.MASK, b & helpers.MASK), op(a, b) & helpers.MASK
                    )
            self.assertEqual(src.read_bytes(), fixed.CALLER)


if __name__ == "__main__":
    unittest.main()
