"""Exercise runtime C under native compilers and the linked SH-2 code on the CPU.

Run after make split check report. Each --cc names a separate host compiler.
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

from difftest import sh2emu as sh
from runtime_proof import UNITS

ROOT = Path(__file__).resolve().parents[1]
ERROR = 0x060B19B0
STACK = 0x060CFFC0
STOP = 0x12345678
UNCHANGED = 0x9C25185D
ADDRESSES = {
    "_divls": 0x30D40,
    "_divlu": 0x30DF4,
    "_divws": 0x30E9C,
    "_modls": 0x30EEC,
    "_modlu": 0x30FB4,
}
# Explicit data/alignment boundaries for the independent reachability check.
DATA = (
    (0x30DEA, 0x30DF4),
    (0x30E92, 0x30E9C),
    (0x30EE4, 0x30EEC),
    (0x30FAA, 0x30FB4),
    (0x31062, 0x3106C),
)


def image():
    result = (ROOT / "build/tgm2p.bin").read_bytes()
    if (
        hashlib.sha256(result).hexdigest()
        != "d194be16dc778cdc21fe3507b3e6253f69696a08e7d4d9bf031bbe69b45896c7"
        or result != (ROOT / "build/prog.bin").read_bytes()
    ):
        raise ValueError("requires an exact linked image")
    return result


def expected(name, a, b):
    # The divisor is first. Use unbounded integer arithmetic and round
    # toward zero, including the most negative number divided by -1.
    convert = argument_type(name)
    x, y = convert(a).value, convert(b).value
    if x == 0:
        return 0, 1102
    ratio = abs(y) // abs(x)
    if (x < 0) != (y < 0):
        ratio = -ratio
    value = ratio if name.startswith("_div") else y - ratio * x
    return value & sh.MASK, None


def argument_type(name):
    if name.endswith("ws"):
        return ct.c_int16
    return ct.c_uint32 if name.endswith("u") else ct.c_int32


def samples(name, rng, extra):
    values = [
        0,
        1,
        2,
        3,
        7,
        8,
        9,
        15,
        16,
        17,
        23,
        24,
        25,
        30,
        31,
        32,
        33,
        63,
        64,
        127,
        128,
        255,
        256,
        0x3FFF,
        0x4000,
        0x7FFF,
        0x8000,
        0x8001,
        0xFFFF,
        0x10000,
        0x10001,
        0x7FFFFFFE,
        0x7FFFFFFF,
        0x80000000,
        0xABCDEF01,
    ]
    values += [-a for a in values[1:]]
    yield from itertools.product(values, repeat=2)
    for _ in range(extra):
        yield rng.getrandbits(32), rng.getrandbits(32)


class Machine(sh.CPU):
    def __init__(self, data):
        mem = sh._FlatMem(data)
        super().__init__(mem, mem.r16)
        self.seen = set()

    def in_region(self, pc):
        return False

    def on_leave(self, pc):
        assert pc == STOP, hex(pc)

    def call(self, name, a, b):
        regs = [((0x4AFD1B21 * i) ^ a ^ b) & sh.MASK for i in range(16)]
        regs[0], regs[1], regs[15] = a & sh.MASK, b & sh.MASK, STACK
        self.mem.b.clear()
        self.R = regs[:]
        self.pr = STOP
        special = (0x1313, 0x2525, 0x4646, 0x8787)
        self.mach, self.macl, self.vbr, self.gbr = special
        self.set_sr((a ^ b) & 0x3F3)
        self.steps = 0
        self.run(ADDRESSES[name] + sh.RAM_DELTA, 256)
        assert self.R[2:] == regs[2:] and self.pr == STOP
        assert (self.mach, self.macl, self.vbr, self.gbr) == special
        assert self.get_sr() & 0xF2 == (a ^ b) & 0xF2
        writes = set(self.mem.b) - set(range(STACK - 12, STACK))
        if writes:
            assert writes == set(range(ERROR, ERROR + 4)), writes
        return self.R[0], self.mem.r32(ERROR) if writes else None


def native(cc, work):
    work.mkdir()
    external = work / "globals.c"
    external.write_text("unsigned int g_60b19b0;\n")
    lib = work / "native.so"
    link = ["-dynamiclib"] if sys.platform == "darwin" else ["-fPIC", "-shared"]
    subprocess.run(
        [
            cc,
            "-std=c11",
            "-ffreestanding",
            "-fno-builtin",
            "-O2",
            "-Wall",
            "-Wextra",
            "-Werror",
            *link,
            *(ROOT / u.source for u in UNITS),
            external,
            "-o",
            lib,
        ],
        check=True,
    )
    return ct.CDLL(str(lib))


def arithmetic(cpu, libs, name, rng, extra):
    functions = []
    for lib in libs:
        f = getattr(lib, name)
        t = argument_type(name)
        f.argtypes = [t, t]
        f.restype = ct.c_uint32 if t == ct.c_uint32 or name == "_divls" else ct.c_int32
        functions.append((f, ct.c_uint32.in_dll(lib, "g_60b19b0")))
    count = 0
    for a, b in samples(name, rng, extra):
        result, error = expected(name, a, b)
        got = cpu.call(name, a, b)
        assert got == (result, error), (name, a, b, got, result, error)
        for f, slot in functions:
            slot.value = UNCHANGED
            value = f(a, b) & sh.MASK
            assert value == result and slot.value == (UNCHANGED if error is None else error), (
                name,
                a,
                b,
            )
        count += 1
    return count


def check(libs, extra=0):
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    cpu = Machine(image())
    rng = random.Random(0x123E8)
    counts = {}
    for name in ADDRESSES:
        counts[name] = arithmetic(cpu, libs, name, rng, extra)

    reached = {pc - sh.RAM_DELTA for pc in cpu.seen}
    data = {pc for a, b in DATA for pc in range(a, b, 2)}
    runtime = {pc for u in UNITS for pc in range(u.start, u.end, 2)}
    assert data <= runtime
    wanted = runtime - data
    assert reached == wanted, (wanted - reached, reached - wanted)
    return counts, len(reached), 2 * len(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cc", action="append", help="host C compiler, repeatable")
    parser.add_argument("--random", type=int, default=12000, help="extra random pairs per entry")
    opt = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        libs = [native(cc, Path(tmp) / str(i)) for i, cc in enumerate(opt.cc or ["cc"])]
        counts, n, data = check(libs, opt.random)
        for name, count in counts.items():
            print(f"{name} {count} cases passed")
        print(
            f"{sum(counts.values())} calls, {n} instruction halfwords, {data} bytes of data or alignment"
        )


if __name__ == "__main__":
    main()
