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
from runtime_proof import REGIONS, UNITS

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
    "_slow_mvn": 0x3106C,
    "_sftl": 0x310C4,
    "_sftra": 0x31184,
    "f_3127c": 0x3127C,
    "_modws": 0x312BC,
    "_sftrl": 0x31344,
}
# Explicit data/alignment boundaries for the independent reachability check.
DATA = (
    (0x30DEA, 0x30DF4),
    (0x30E92, 0x30E9C),
    (0x30EE4, 0x30EEC),
    (0x30FAA, 0x30FB4),
    (0x31062, 0x3106C),
    (0x310A4, 0x310C4),
    (0x310DE, 0x310E8),
    (0x31162, 0x31184),
    (0x311B2, 0x311C0),
    (0x3127A, 0x3127C),
    (0x312BA, 0x312BC),
    (0x3131A, 0x31344),
    (0x3135E, 0x31368),
    (0x313E2, 0x313E4),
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
    if name.startswith("_sft"):
        count = ct.c_int32(b).value
        value = a & sh.MASK
        if count < 0:
            return value, None
        if name == "_sftra":
            return (ct.c_int32(value).value >> min(count, 31)) & sh.MASK, None
        if count >= 32:
            return 0, None
        return ((value << count) if name == "_sftl" else (value >> count)) & sh.MASK, None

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
    return ct.c_uint32 if name.endswith("u") or name in ("_sftl", "_sftrl") else ct.c_int32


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
    shifts = name.startswith("_sft")
    yield from itertools.product(values, range(-3, 38) if shifts else values)
    for _ in range(extra):
        x = rng.getrandbits(32)
        y = rng.randint(-3, 36) if shifts and rng.getrandbits(1) else rng.getrandbits(32)
        yield x, y


class ByteTrace(sh._FlatMem):
    """Record each byte read and written by a forward copy in execution order."""

    trace = None

    def r8(self, a):
        if self.trace is not None:
            self.trace.append(("read", a))
        return super().r8(a)

    def w8(self, a, v, pc):
        if self.trace is not None and not STACK - 12 <= a < STACK:
            self.trace.append(("write", a))
        super().w8(a, v, pc)


class Machine(sh.CPU):
    def __init__(self, data):
        mem = ByteTrace(data)
        super().__init__(mem, mem.r16)
        self.seen = set()

    def in_region(self, pc):
        return False

    def on_leave(self, pc):
        assert pc == STOP, hex(pc)

    def call(self, name, a, b, source=None, initial=None):
        regs = [((0x4AFD1B21 * i) ^ a ^ b) & sh.MASK for i in range(16)]
        regs[0], regs[1], regs[15] = a & sh.MASK, b & sh.MASK, STACK
        self.mem.b.clear()
        if source is not None:
            regs[2] = source
            self.mem.b.update(initial)
            self.mem.trace = []
        self.R = regs[:]
        self.pr = STOP
        special = (0x1313, 0x2525, 0x4646, 0x8787)
        self.mach, self.macl, self.vbr, self.gbr = special
        self.set_sr((a ^ b) & 0x3F3)
        self.steps = 0
        self.run(ADDRESSES[name] + sh.RAM_DELTA, 256 if source is None else 20000)
        assert self.R[2:] == regs[2:] and self.pr == STOP
        assert (self.mach, self.macl, self.vbr, self.gbr) == special
        assert self.get_sr() & 0xF2 == (a ^ b) & 0xF2
        writes = set(self.mem.b) - set(range(STACK - 12, STACK))
        if source is not None:
            assert writes == initial.keys()
            assert self.mem.trace == [
                pair for i in range(a) for pair in (("read", source + i), ("write", b + i))
            ]
            self.mem.trace = None
            return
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
            *(ROOT / u.preceding[0] for u in UNITS if u.preceding),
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
        f.argtypes = [t, ct.c_int32 if name.startswith("_sft") else t]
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


def copies(cpu, libs, name, rng):
    base = 0x06020000
    funcs = []
    for lib in libs:
        f = getattr(lib, name)
        f.argtypes = [ct.c_uint32, ct.c_void_p, ct.c_void_p]
        f.restype = None
        funcs.append(f)
    count = 0
    for n in [*range(260), 511, 512, 513, 1023, 1024]:
        for offset in [-17, -4, -1, 0, 1, 2, 3, 4, 17, 1200]:
            src = 29
            dst = src + offset
            before = rng.randbytes(2304)
            expected = bytearray(before)
            for i in range(n):
                expected[dst + i] = expected[src + i]
            cpu.call(name, n, base + dst, base + src, dict(enumerate(before, base)))
            assert bytes(cpu.mem.b[base + i] for i in range(len(before))) == expected, (n, offset)
            for f in funcs:
                data = (ct.c_uint8 * len(before)).from_buffer_copy(before)
                f(n, ct.byref(data, dst), ct.byref(data, src))
                assert bytes(data) == expected, (n, offset)
            count += 1
    return count


def compare_strings(cpu, libs, name):
    """Exercise the adjacent, ordinary SHC function in the same link group."""
    aa, bb = 0x06020000, 0x06021000
    functions = []
    for lib in libs:
        f = getattr(lib, name)
        f.argtypes = [ct.c_char_p, ct.c_char_p, ct.c_ulong]
        f.restype = ct.c_int
        functions.append(f)
    sets = [b"", b"A", b"B", b"Aa", b"Ab", b"A\x00b", b"\x80", b"\xff", b"x" * 64, b"x" * 63 + b"z"]
    count = 0
    for a, b, n in itertools.product(sets, sets, [0, 1, 2, 3, 5, 62, 63, 64, 65, 0xFFFFFFFF]):
        x = a + b"\0"
        y = b + b"\0"
        answer = 0
        for i, j in itertools.islice(zip(x, y), n):
            answer = i - j
            if answer or i == 0:
                break
        for f in functions:
            assert f(x, y, n) == answer
        initial = dict(enumerate(x, aa)) | dict(enumerate(y, bb))
        cpu.mem.b = initial.copy()
        cpu.steps = 0
        cpu.pr = STOP
        regs = [((j + 1) * 0x1234567) for j in range(16)]
        regs[4:7] = [aa, bb, n]
        regs[15] = STACK
        cpu.R = regs[:]
        cpu.run(ADDRESSES[name] + sh.RAM_DELTA, 2048)
        assert cpu.R[0] == answer & sh.MASK and cpu.R[8:] == regs[8:] and cpu.pr == STOP, (a, b, n)
        assert cpu.mem.b == initial
        count += 1
    return count


def check(libs, extra=0):
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    cpu = Machine(image())
    rng = random.Random(0x123E8)
    counts = {}
    for name in ADDRESSES:
        if name == "f_3127c":
            counts[name] = compare_strings(cpu, libs, name)
        elif name == "_slow_mvn":
            counts[name] = copies(cpu, libs, name, rng)
        else:
            counts[name] = arithmetic(cpu, libs, name, rng, extra)

    reached = {pc - sh.RAM_DELTA for pc in cpu.seen}
    data = {pc for a, b in DATA for pc in range(a, b, 2)}
    runtime = {pc for a, b, _ in REGIONS for pc in range(a, b, 2)}
    assert data <= runtime
    members = {pc for u in UNITS for pc in range(u.start, u.runtime_start, 2)}
    assert not members & runtime and len(members) * 2 == 62
    assert len(runtime) * 2 == 1638 and len(data) * 2 == 196
    assert reached & runtime == runtime - data
    wanted = (runtime - data) | members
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
            f"{sum(counts.values())} calls, {n} instruction halfwords including {sum(u.size - u.runtime_size for u in UNITS) // 2} in the preceding C routine, {data} bytes of data or alignment"
        )


if __name__ == "__main__":
    main()
