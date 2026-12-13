"""Independent controls for private ABI arithmetic and runtime accounting."""

import itertools
import json
import os
import random
import re
import shutil
import subprocess
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

import check_runtime as oracle
import runtime_proof as proof
import test_sh2cc as helpers
from difftest import sh2emu as sh

import build

ROOT = Path(__file__).resolve().parents[1]
READY = (ROOT / "build/tgm2p.elf").is_file() and (ROOT / "build/report.json").is_file()


class RegisterCPU(helpers.CPU):
    def call(self, entry, *args):
        self.steps = 0
        self.pr = 0x12345678
        seed = [(i + 14) * 352103035 & sh.MASK for i in range(16)]
        seed[: len(args)] = args
        seed[15] = 0x1000000
        self.R = seed[:]
        self.run(entry, 10000)
        if self.R[2:] != seed[2:] or self.pr != 0x12345678:
            raise AssertionError("private ABI failure")
        return self.R[0]


def quotient(x, y):
    return abs(x) // abs(y) * (-1 if (x < 0) != (y < 0) else 1)


def arithmetic_programs():
    programs = []
    checks = {}
    for ty, bits, signed in [
        ("int", 32, True),
        ("unsigned", 32, False),
        ("short", 16, True),
        ("unsigned short", 16, False),
    ]:
        for op in ["/", "%"]:
            for rev in (False, True):
                name = f"example{len(checks)}"
                x, y = ("b", "a") if rev else ("a", "b")
                value = f"(long long){x}" if ty == "int" else x
                programs.append(
                    f"unsigned {name}({ty} a,{ty} b) {{return (unsigned)({value} {op} {y});}}"
                )
                checks["_" + name] = (bits, signed, op, rev)
    programs += [
        "unsigned g(unsigned a,unsigned b){return ((a+7)/(b|1))^(a-19);}",
        "unsigned h(unsigned a,unsigned b){return a+((b+3)%(a|1));}",
        "unsigned j(unsigned a,unsigned b){return (a/(b|1))+(a%(b|1));}",
        "int k(int x,int y){if (!y) return 41; return (int)((long long)x%y);}",
    ]
    return "\n".join(programs).encode(), checks


@unittest.skipUnless(shutil.which("sh-elf-as"), "needs SH binutils")
class ArithmeticTests(unittest.TestCase):
    def test_arbitrary_operands_widths_and_register_conventions(self):
        source, checks = arithmetic_programs()
        bounds = [
            0,
            1,
            2,
            3,
            255,
            256,
            0x7FFF,
            0x8000,
            65535,
            0x12348000,
            0xFFFF8000,
            0x7FFFFFFF,
            0x80000000,
            0xFFFFFFFF,
            0xFFFF0000,
        ]
        rng = random.Random(18112)
        pairs = list(itertools.product(bounds, repeat=2))
        pairs += [(rng.getrandbits(32), rng.getrandbits(32)) for _ in range(64)]
        binaries = []
        for flags in ([], ["--regparm"], ["--regparm", "--reserve", "3", "6"]):
            data, fns, rel = helpers.compile_source(source, helpers.FLAGS + flags)
            self.assertFalse(rel)
            binaries.append(data)
            cpu = (RegisterCPU if flags else helpers.CPU)(data)
            for a, b in pairs:
                for name, (bits, signed, op, rev) in checks.items():
                    x, y = (b, a) if rev else (a, b)
                    sign = (1 << (bits - 1)) if signed else 0
                    mask = (1 << bits) - 1
                    x = ((x & mask) ^ sign) - sign
                    y = ((y & mask) ^ sign) - sign
                    if y == 0:
                        continue
                    q = quotient(x, y)
                    value = q if op == "/" else x - y * q
                    self.assertEqual(cpu.call(fns[name], a, b), value & sh.MASK, (name, a, b, flags))
                x, y = sh.s32(a), sh.s32(b)
                for name, expr in (
                    ("g", (((a + 7) & sh.MASK) // (b | 1)) ^ (a - 19)),
                    ("h", a + ((b + 3) & sh.MASK) % (a | 1)),
                    ("j", a // (b | 1) + a % (b | 1)),
                    ("k", x - y * quotient(x, y) if y else 41),
                ):
                    self.assertEqual(
                        cpu.call(fns["_" + name], a, b), expr & sh.MASK, (name, a, b, flags)
                    )
        self.assertEqual(len(set(binaries)), 3)

    def test_division_names_do_not_select_instructions(self):
        src = ROOT / "src/runtime_division.c"
        flags = build.c_flags(src)
        body = src.read_bytes()
        text, entries, rel = helpers.compile_source(body, flags)
        names = sorted(set(re.findall(rb"\b(?:_\w+|divisor|dividend|g_60b19b0|divide_by_zero)\b", body)))
        subs = {key: f"x{i}".encode() for i, key in enumerate(names)}
        renamed = re.sub(rb"\b\w+\b", lambda m: subs.get(m[0], m[0]), body.split(b"\n", 1)[1])
        new_text, new_entries, new_rel = helpers.compile_source(renamed, flags)
        self.assertEqual(text, new_text)
        self.assertEqual(sorted(entries.values()), sorted(new_entries.values()))
        self.assertFalse(set(entries) & set(new_entries))
        self.assertEqual([(p, t, d) for p, t, n, d in rel], [(p, t, d) for p, t, n, d in new_rel])
        self.assertTrue(all(n != nn for (_, _, n, _), (_, _, nn, _) in zip(rel, new_rel, strict=True)))

    def test_compiled_mutations(self):
        src = ROOT / "src/runtime_division.c"
        flags = build.c_flags(src)
        body = src.read_bytes()
        text, _, rel = helpers.compile_source(body, flags)
        for old, new in [
            (b"1102", b"1233"),
            (b"return dividend / divisor;", b"return dividend % divisor;"),
            (b"if (!divisor)", b"if (divisor)"),
            (b"return divisor;", b"return 6;"),
            (b"return dividend % divisor;", b"return divisor % dividend;"),
        ]:
            self.assertIn(old, body)
            changed, _, _ = helpers.compile_source(body.replace(old, new, 1), flags)
            self.assertNotEqual(text, changed, (old, new))
        changed, _, moved = helpers.compile_source(body.replace(b"g_60b19b0", b"some_other_word"), flags)
        self.assertEqual(text, changed)
        self.assertNotEqual(rel, moved)
        self.assertTrue(all(n == "_some_other_word" for p, t, n, d in moved))


def link(programs, origin):
    """Exercise independent applications, without split metadata or a ROM."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        objects = []
        for i, (src, flags) in enumerate(programs):
            obj = root / f"unit{i}.o"
            helpers.driver.compile_c(src, obj, helpers.FLAGS + flags)
            objects.append(obj)
        out = root / "program.elf"
        subprocess.run(
            ["sh-elf-ld", f"-Ttext={origin:#x}", "-e", hex(origin), "-o", out, *objects], check=True
        )
        code, entries, rel = helpers.inspect(out)
        if rel:
            raise AssertionError("unresolved shift table")
        return code, entries


@unittest.skipUnless(shutil.which("sh-elf-as"), "needs SH binutils")
class LoopTests(unittest.TestCase):
    def test_unrelated_shifts_and_cross_object_dispatch(self):
        left = b"""
        unsigned extend(unsigned a, int n) {
            if(n <= -1) return 1034;
            if(n > 31) return 37;
            return a << n;
        }
        int reduce(int word, int offset) {
            if (offset >= 32) return word < 0 ? -643 : 1040;
            if (offset < 0) return word;
            return word >> offset;
        }
        unsigned mix(unsigned a, int n) {
            if(n < 1) return 791;
            if(n >= 29) return a;
            return (a >> n) ^ (a << (32 - n));
        }
        """
        right = b"""
        unsigned extract(unsigned bits, int places) {
            if(places < 0) return 0;
            if(places >= 32) return 0x89123456u;
            return bits >> places;
        }
        unsigned narrow(unsigned a, int n) {
            if(n < 0) return a;
            if(n > 31) return 127;
            return a >> n;
        }
        """
        rng = random.Random(157003)
        values = [0, 1, 0x8765, 0xFFFFFFFF, 0x80000000, 0x7FFFFFFF] + [
            rng.getrandbits(32) for _ in range(23)
        ]
        counts = [-(1 << 31), -91, *range(-2, 35), 0x7FFFFFFF]
        modes = [
            [],
            ["--regparm"],
            ["--regparm", "--table-shifts"],
            ["--regparm", "--table-shifts", "--share-right"],
            ["--regparm", "--table-shifts", "--share-right", "--reserve", "2"],
        ]
        for i, mode in enumerate(modes):
            address = 0x8010 + 0x1100 * i
            sources = [left, right] if i % 2 else [right, left]
            data, fn = link([(s, mode) for s in sources], address)
            cpu = (RegisterCPU if mode else helpers.CPU)(data, address)
            if "--share-right" in mode:
                slot = 3 if "--reserve" in mode else 2
                self.assertIn(f"__sh2cc_lshr32_r{slot}", fn)
            for a, n in itertools.product(values, counts):
                x = sh.s32(a)
                expected = {
                    "_extend": 1034 if n < 0 else 37 if n >= 32 else a << n,
                    "_reduce": x if n < 0 else (-643 if x < 0 else 1040) if n >= 32 else x >> n,
                    "_mix": 791 if n < 1 else a if n >= 29 else (a >> n) ^ (a << (32 - n)),
                    "_extract": 0 if n < 0 else 0x89123456 if n >= 32 else a >> n,
                    "_narrow": a if n < 0 else 127 if n > 31 else a >> n,
                }
                for key, value in expected.items():
                    self.assertEqual(
                        cpu.call(fn[key], a, n & sh.MASK), value & sh.MASK, (mode, key, a, n)
                    )

    def test_copy_width_tail_and_aliasing(self):
        program = b"""
        void transport(unsigned length, T *out, const T *in) {
            if (length) {
                const T *limit = in + length;
                do *out++ = *in++; while (limit > in);
            }
        }
        void alter(unsigned n, T *a, const T *b) {
            if (n) {
                const T *stop = b + n;
                do *a++ = *b++ ^ 3; while (b < stop);
            }
        }
        """
        rng = random.Random(4135)
        base = 0x20040
        for width, ty in [(1, b"unsigned char"), (2, b"short"), (4, b"unsigned")]:
            program_t = program.replace(b"T", ty)
            variants = set()
            for group in (0, 1, 2, 4, 7, 16):
                flags = ["--regparm"] + (["--unroll", str(group)] if group else [])
                code, fn, rel = helpers.compile_source(program_t, helpers.FLAGS + flags)
                self.assertFalse(rel)
                variants.add(code)
                cpu = RegisterCPU(code)
                for n, delta in itertools.product([0, 1, 2, 6, 7, 8, 15, 16, 17, 35], (-3, 0, 1, 4, 40)):
                    initial = rng.randbytes(96 * width)
                    for name, xor in [("_transport", 0), ("_alter", 3)]:
                        cpu.mem.b.update(enumerate(initial, base))
                        expected = bytearray(initial)
                        src, dst = 8 * width, (8 + delta) * width
                        cpu.call(fn[name], n, base + dst, base + src)
                        for pos in range(0, n * width, width):
                            i, j = pos + src, pos + dst
                            expected[j : j + width] = expected[i : i + width]
                            expected[j + width - 1] ^= xor
                        self.assertEqual(
                            bytes(cpu.mem.b[i] for i in range(base, base + len(initial))),
                            expected,
                            (width, group, n, delta, name),
                        )
            self.assertEqual(len(variants), 6)


@unittest.skipUnless(READY, "needs make split check report")
class RuntimeTests(unittest.TestCase):
    def test_runtime_partition_and_complete_report(self):
        self.assertEqual([u.runtime_size for u in proof.UNITS], [812, 528, 298])
        self.assertEqual(sum(b - a for a, b, _ in proof.REGIONS), 1638)
        segments = build.read_splits()
        self.assertEqual(proof.partition(segments, build.fn.ROM), 0)
        self.assertFalse(any(kind == "asm" for _, _, kind, _ in segments))
        measures = json.loads((ROOT / "build/report.json").read_text())["measures"]
        for kind in ("code", "functions", "units"):
            total = int(measures["total_" + kind])
            self.assertGreater(total, 0)
            if kind != "functions":
                self.assertEqual(int(measures["complete_" + kind]), total)
            if kind != "units":
                self.assertEqual(int(measures["matched_" + kind]), total)

    def test_predecessor_is_verified_separately(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "build").symlink_to(ROOT / "build", target_is_directory=True)
            (root / "src").mkdir()
            for unit in proof.UNITS:
                shutil.copyfile(ROOT / unit.source, root / unit.source)
            group = next(u for u in proof.UNITS if u.preceding)
            source, length, digest, _ = group.preceding
            (root / source).write_bytes((ROOT / source).read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "unreviewed preceding source"):
                proof.verify(build.read_splits(), build.fn.ROM, root)
            obj = ROOT / "build/obj" / (Path(group.source).stem + ".o")
            bad = replace(group, preceding=(source, length, digest, "0" * 64))
            with self.assertRaisesRegex(ValueError, "preceding C text"):
                proof.verify_object(bad, obj)
            offset, section, addend = group.relocations[-1]
            self.assertEqual(section, ".text")
            for tail in [(offset, ".data", addend), (offset, section, addend + 2)]:
                with self.assertRaisesRegex(ValueError, "relocation set"):
                    proof.verify_object(
                        replace(group, relocations=group.relocations[:-1] + (tail,)), obj
                    )

    @unittest.skipUnless(os.getenv("PREFIX_COMPILE_TESTS"), "needs SHC")
    def test_direct_link_of_unmodified_compiler_outputs(self):
        unit = next(u for u in proof.UNITS if u.preceding)
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            tail = work / "tail.c"
            head = work / unit.preceding[0].split("/")[-1]
            shutil.copyfile(ROOT / unit.source, tail)
            text = (ROOT / unit.preceding[0]).read_text()
            # The original comparison and two unrelated small C predecessors
            # exercise both aligned and unaligned ends of the first object.
            gaps = set()
            for body in [text, "void small(void) {}", "int other(int n) { return n+3; }"]:
                head.write_text(body if body == text else text.splitlines()[0] + "\n" + body + "\n")
                a, b, group = (work / f"{name}.o" for name in ("a", "b", "group"))
                for src, obj in [(head, a), (tail, b)]:
                    subprocess.run(build.c_command(src, obj, build.c_flags(src)), check=True)
                build.compile_c(tail, group, build.c_flags(tail), check=True)
                prefix = helpers.inspect(a)[0]
                suffix = helpers.inspect(b)[0]
                code, symbols, _ = helpers.inspect(group)
                gap = -len(prefix) % 4
                gaps.add(gap)
                self.assertEqual(symbols["__modws"], len(prefix) + gap)
                self.assertEqual(len(code), len(prefix) + gap + len(suffix))
                self.assertEqual(code[: len(prefix)], prefix)
                if body == text:
                    self.assertEqual(len(prefix), 62)
                    proof.verify_object(unit, group)
                else:
                    with self.assertRaises(ValueError):
                        proof.verify_object(unit, group)
                for base in (0x8000, 0x27214):
                    script = work / "direct.ld"
                    script.write_text(
                        f"SECTIONS {{ .text {base:#x} : {{ *(.text) }} = 0xff }}\n_g_60b19b0 = 0x90100;\n"
                    )
                    images = []
                    for objects in [[a, b], [group]]:
                        elf = work / "test.elf"
                        subprocess.run(["sh-elf-ld", "-T", script, "-o", elf, *objects], check=True)
                        images.append(helpers.inspect(elf))
                    self.assertEqual(images[0], images[1])
            self.assertEqual(gaps, {0, 2})

    def test_private_abi_arithmetic(self):
        counts, code, data = oracle.check([])
        self.assertEqual(set(counts), set(oracle.ADDRESSES))
        self.assertTrue(all(v > 0 for v in counts.values()))
        self.assertEqual(2 * code + data, sum(u.size for u in proof.UNITS))

    def test_source_objects_and_report_agree(self):
        verified = proof.verify(build.read_splits(), build.fn.ROM)
        report = json.loads((ROOT / "build/report.json").read_text())
        self.assertEqual(int(report["measures"]["total_code"]), 200698)
        self.assertEqual(int(report["measures"]["matched_code"]), 199060 + verified)
        for unit in proof.UNITS:
            name = Path(unit.source).stem
            actual = helpers.inspect(ROOT / f"build/obj/{name}.o")
            expected = helpers.inspect(ROOT / f"build/report/{name}.o")
            self.assertEqual(actual, expected, name)
            (record,) = [u for u in report["units"] if u["name"] == "src/" + name]
            for key in ("matched_code", "complete_code", "total_code"):
                self.assertEqual(int(record["measures"][key]), unit.size, name)

    def test_bad_splits_and_reference_are_rejected(self):
        segs = build.read_splits()
        rom = build.fn.ROM
        for unit in proof.UNITS:
            a, b = unit.start, unit.end
            i = next(i for i, s in enumerate(segs) if s[0] == a)
            for bad in [
                (a, b, "bin", None),
                (a, b, "asm", None),
                (a, b, "c", "src/boot.c"),
                (a, b, "c-prefix", unit.source),
                (a + 2, b, "c", unit.source),
                (a, b + 2, "c", unit.source),
            ]:
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    proof.partition(segs[:i] + [bad] + segs[i + 1 :], rom)
        for a, b, _ in proof.REGIONS:
            for off in (a, b - 1):
                mutated = bytearray(rom)
                mutated[off] ^= 1
                with self.assertRaisesRegex(ValueError, "reference drift"):
                    proof.partition(segs, mutated)

    def test_unreviewed_source_is_rejected(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / "build").symlink_to(ROOT / "build", target_is_directory=True)
            (root / "src").mkdir()
            for unit in proof.UNITS:
                (root / unit.source).write_bytes((ROOT / unit.source).read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "unreviewed source"):
                proof.verify(build.read_splits(), build.fn.ROM, root)

    def test_unexpected_entries_pools_or_code_are_rejected(self):
        for unit in proof.UNITS:
            path = ROOT / "build/obj" / (Path(unit.source).stem + ".o")
            for bad in (
                replace(unit, text_sha256="0" * 64),
                replace(unit, entries=unit.entries[:-1]),
                replace(unit, relocations=unit.relocations + ((4, "_outside", 0),)),
            ):
                with self.assertRaises(ValueError):
                    proof.verify_object(bad, path)


if __name__ == "__main__":
    unittest.main()
