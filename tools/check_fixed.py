"""Independently check the C 16.16 helper, its SHC callers and its SH-2 code.

Run after make split check report. The optional independent cross compiler
is an unmodified GCC 14.2.0 configured for sh-elf.
"""

import argparse
import ctypes as ct
import hashlib
import itertools
import random
import subprocess
import sys
import tempfile
from pathlib import Path

import sh2cc_driver
from check_runtime import image
from difftest import sh2emu as sh
from elftools.elf.elffile import ELFFile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/inline/fixed.h"
CALLER = b"""#include "inline/fixed.h"
int sample(int a, int b) { return fixmul(a, b); }
"""
RANGES = (
    (0xEF04, 0xF0E8, 1),
    (0xF6F8, 0xF958, 2),
    (0x27E90, 0x28334, 7),
    (0x28334, 0x29BF8, 38),
    (0x2BC64, 0x2BF58, 1),
)


def native(cc, work):
    lib = work / "fixed.so"
    link = ["-dynamiclib"] if sys.platform == "darwin" else ["-fPIC", "-shared"]
    subprocess.run(
        [
            cc,
            "-O2",
            "-std=c11",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-I",
            ROOT / "src",
            *link,
            "-x",
            "c",
            "-",
            "-o",
            lib,
        ],
        input=CALLER,
        check=True,
    )
    f = ct.CDLL(str(lib)).sample
    f.argtypes = [ct.c_int32, ct.c_int32]
    f.restype = ct.c_int32
    return f


def code(obj):
    with obj.open("rb") as f:
        elf = ELFFile(f)
        assert elf.header.e_machine == "EM_SH" and not elf.little_endian
        assert not any(s.name.startswith(".rel") for s in elf.iter_sections())
        return elf.get_section_by_name(".text").data()


def cross(cc, work):
    cc = cc.resolve()
    prefix = [str(cc), "-B" + str(cc.parent) + "/"]
    version = subprocess.check_output(prefix + ["-dumpfullversion"], text=True).strip()
    target = subprocess.check_output(prefix + ["-dumpmachine"], text=True).strip()
    assert version == "14.2.0" and target == "sh-elf", (version, target)
    obj = work / "cross.o"
    flags = [
        "-m2",
        "-mb",
        "-O2",
        "-std=c99",
        "-ffreestanding",
        "-fno-builtin",
        "-fira-algorithm=priority",
        "-fno-delayed-branch",
        *(f"-ffixed-r{n}" for n in (1, 2, 5, 6, 7)),
    ]
    subprocess.run(
        [*prefix, *flags, "-I", ROOT / "src", "-x", "c", "-", "-c", "-o", obj], input=CALLER, check=True
    )
    return code(obj)


def standalone(work):
    obj = work / "leaf.o"
    sh2cc_driver.compile_c(SOURCE.read_bytes(), obj, ["--sh2cc=" + sh2cc_driver.VERSION])
    return code(obj)


def sites(rom, leaf):
    # The stand-alone return and delay slot are absent at an inline site.
    assert len(leaf) == 12
    body = leaf[:-4]
    found = []
    for start, end, n in RANGES:
        uses = [i for i in range(start, end - len(body) + 1, 2) if rom[i : i + len(body)] == body]
        assert len(uses) == n, (hex(start), n, len(uses))
        found.extend(uses)
    assert found == [
        i for i in range(0x400, 0x313FC - len(body) + 1, 2) if rom[i : i + len(body)] == body
    ]
    return found


class Product(sh.CPU):
    def in_region(self, pc):
        return False

    def on_leave(self, pc):
        assert pc == self.region[1]

    def run_product(self, at, x, y, p):
        start = at + sh.RAM_DELTA
        self.region = start, start + 8
        self.steps = 0
        self.R[0], self.R[4], self.R[5] = 0x13579BDF, x, y
        self.macl, self.mach = 0x55555555, 0xAAAAAAAA
        self.set_sr(x)
        assert self.run(start, 4) == 4
        assert self.R[0] == p >> 16 & sh.MASK
        assert self.R[4] == self.mach == p >> 32 & sh.MASK and self.macl == p & sh.MASK
        assert self.R[5] == y and self.get_sr() == x & 0x3F3


def samples(extra):
    values = [
        0,
        1,
        -1,
        -2,
        2,
        -3,
        3,
        0x7FFF,
        0xFFFF,
        0x8001,
        -32768,
        0x10000,
        -0x10000,
        0x10001,
        0x80000000,
        0x7FFFFFFF,
        -0x7FFFFFFF,
        0xFFFF0001,
    ]
    yield from itertools.product(values, repeat=2)
    rng = random.Random(65473)
    for _ in range(extra):
        yield rng.getrandbits(32), rng.getrandbits(32)


def verify(rom, leaf, functions=(), extra=0):
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    locations = sites(rom, leaf)
    mem = sh._FlatMem(rom)
    cpu = Product(mem, mem.r16)
    regs = [(i + 7) * 0x1234567 for i in range(16)]
    cpu.R = regs[:]
    count = 0
    for x, y in samples(extra):
        x, y = x & sh.MASK, y & sh.MASK
        p = ct.c_int32(x).value * ct.c_int32(y).value
        for f in functions:
            assert f(x, y) & sh.MASK == p >> 16 & sh.MASK
        for at in locations:
            cpu.run_product(at, x, y, p)
        count += 1
    assert not mem.b
    assert all(cpu.R[i] == regs[i] for i in range(16) if i not in (0, 4, 5))
    return len(locations), count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gcc-sh", type=Path, help="path to GCC 14.2.0 sh-elf-gcc or its xgcc")
    parser.add_argument("--cc", action="append", help="native C compiler, repeatable")
    parser.add_argument("--random", type=int, default=25000, help="extra pairs at each site")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        leaf = standalone(root)
        if args.gcc_sh:
            gcc = cross(args.gcc_sh, root)
            assert gcc == leaf, "independent GCC code differs"
            print(
                "GCC 14.2.0 and sh2cc agree on the complete leaf",
                hashlib.sha256(leaf).hexdigest(),
                flush=True,
            )
        functions = []
        for i, cc in enumerate(args.cc or ["cc"]):
            work = root / str(i)
            work.mkdir()
            functions.append(native(cc, work))
        n, count = verify(image(), leaf, functions, args.random)
        print(
            f"{n} sites x {count} input pairs, {n * count} SH-2 executions, {len(functions)} native compilers"
        )


if __name__ == "__main__":
    main()
