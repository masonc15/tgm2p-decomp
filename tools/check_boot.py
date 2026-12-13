"""Recompile the boot C with stock GCC and compare complete board transactions.

Run after make check. Supply the sh-elf GCC 14.2.0 driver (installed or xgcc).
This oracle is entirely separate from the production compiler and linker.
"""

import argparse
import hashlib
import random
import struct
import subprocess
import tempfile
from pathlib import Path

import sh2isa
from difftest import sh2emu as sh

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src" / "boot.c"
HEADER = """/* In the independent build these operations are supplied by the test board. */
extern unsigned int _builtin_get_cr(void);
extern void _builtin_set_cr(unsigned int);
extern void _builtin_set_vbr(unsigned int);
extern void _builtin_set_sp(unsigned int);
extern void _builtin_nop(void);
"""
# GCC works at a different base and has its own stack. The test board
# intercepts only external calls, including the processor intrinsics.
SCRIPT = """SECTIONS
{
  .text 0x01000000 : { *(.text*) *(.rodata*) }
  .data : { *(.data*) }
  .bss : { *(.bss*) *(COMMON) }
}
__builtin_get_cr = 0x01100000;
__builtin_set_cr = 0x01100004;
__builtin_set_vbr = 0x01100008;
__builtin_set_sp = 0x0110000c;
__builtin_nop = 0x01100010;
_d_313fc = 0x313fc;
_d_31400 = 0x31400;
_d_31404 = 0x31404;
_d_31408 = 0x31408;
_d_3140c = 0x3140c;
_d_31410 = 0x31410;
_d_31414 = 0x31414;
_d_31418 = 0x31418;
_d_4 = 0x4;
_f_780 = 0x6000000;
_g_6060028 = 0x6060028;
_g_606002c = 0x606002c;
_g_6060030 = 0x6060030;
_g_60775a8 = 0x60775a8;
_g_60b13c0 = 0x60b13c0;
"""
base = 0x1000000
sentinel = 0x1200000
stack = 0x2001000
word = struct.Struct(">I")
half = struct.Struct(">H")
event = struct.Struct(">III")
# Flip one high bit immediately after the first write in a selected bank.
spots = {0x26004001: 1, 0x24001234: 2, 0x24040210: 4, 0x24050040: 8}
entries = [0x400, 0x686, 0x6AC, 0x6DC, 0x710]
stops = [0x658, 0x658, 0x6D0, 0x6FE, 0x71E]
image = b""
compiled = b""
symbols = {}


def compile_other(driver):
    if subprocess.check_output([driver, "-dumpfullversion"], text=True).strip() != "14.2.0":
        raise ValueError("requires the independent GCC 14.2.0 build")
    if subprocess.check_output([driver, "-dumpmachine"], text=True).strip() != "sh-elf":
        raise ValueError("requires a sh-elf target")
    prefix = ["-B" + str(driver.parent) + "/"] if driver.name == "xgcc" else []
    args = [
        "-m2",
        "-mb",
        "-fwrapv",
        "-ffreestanding",
        "-fno-builtin",
        "-fno-strict-aliasing",
        "-fno-delete-null-pointer-checks",
        "-fno-optimize-sibling-calls",
        "-std=c99",
        "-O2",
    ]
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "board.h").write_text(HEADER)
        (work / "image.ld").write_text(SCRIPT)
        subprocess.run(
            [driver, *prefix, *args, "-include", "board.h", "-c", SOURCE, "-o", "independent.o"],
            cwd=work,
            check=True,
        )
        subprocess.run(
            ["sh-elf-ld", "-T", "image.ld", "independent.o", "-o", "independent.elf"],
            cwd=work,
            check=True,
        )
        subprocess.run(
            ["sh-elf-objcopy", "-O", "binary", "independent.elf", "image.bin"], cwd=work, check=True
        )
        table = subprocess.check_output(["sh-elf-nm", "-n", "independent.elf"], cwd=work, text=True)
        names = {n: int(a, 16) for line in table.splitlines() for a, _, n in [line.split()]}
        return (work / "image.bin").read_bytes(), names


class Bus:
    """System memory with cache aliases. Capture address, width, direction and value.
    The ROM's PC-relative constant fetches and interrupt frame are tracked separately.
    """

    def __init__(self, banks, fail):
        self.work, self.video, self.io = map(bytearray, banks)
        self.banks = self.work, self.video, self.io
        self.fail = fail
        self.buf = bytearray()
        self.literals = set()
        self.pc_rel = False
        self.frame = None
        self.saves = []

    def addr(self, a):
        if a >= 0xFFFFFE00:
            return self.io, a - 0xFFFFFE00
        if a == 0x0305FFDD:
            return self.io, 512
        if a < 0x100000:
            return image, a
        k = a & 0x1FFFFFFF
        if 0x6000000 <= k < 0x6100000:
            return self.work, k - 0x6000000
        if 0x4000000 <= k < 0x4050200:
            return self.video, k - 0x4000000
        raise ValueError(hex(a))

    def read(self, a, w):
        b, i = self.addr(a)
        x = b[i] if w == 1 else (half if w == 2 else word).unpack_from(b, i)[0]
        if self.pc_rel:
            self.literals.add(a)
        elif self.frame and self.frame - 8 <= a < self.frame:
            self.saves.append((w, a, x))
        else:
            self.buf.extend(event.pack(w, a, x))
        return x

    def write(self, a, w, v):
        v = v & ((1 << (8 * w)) - 1)
        b, i = self.addr(a)
        if w == 1:
            b[i] = v
        else:
            (half if w == 2 else word).pack_into(b, i, v)
        if self.frame and self.frame - 8 <= a < self.frame:
            self.saves.append((w + 8, a, v))
        else:
            self.buf.extend(event.pack(8 + w, a, v))
        if self.fail and (flag := spots.get(a, 0)) & self.fail:
            b[i] ^= 128
            self.fail &= ~flag

    def r8(self, a):
        return self.read(a, 1)

    def r16(self, a):
        return self.read(a, 2)

    def r32(self, a):
        return self.read(a, 4)

    def w8(self, a, v, pc):
        self.write(a, 1, v)

    def w16(self, a, v, pc):
        self.write(a, 2, v)

    def w32(self, a, v, pc):
        self.write(a, 4, v)


class CPU(sh.CPU):
    def __init__(self, mem, stop):
        super().__init__(mem, lambda a: half.unpack_from(image, a)[0])
        self.stop = stop
        self.called = False

    def _decode_at(self, pc):
        h, n, m, i, name = super()._decode_at(pc)
        if h in (sh.h_movw_pc, sh.h_movl_pc):

            def fetch(cpu, n, m, i, pc):
                cpu.mem.pc_rel = True
                try:
                    return h(cpu, n, m, i, pc)
                finally:
                    cpu.mem.pc_rel = False

            self._cache[pc] = (fetch, n, m, i, name)
        return self._cache[pc]

    def in_region(self, p):
        return 0x400 <= p < 0x724 and p != self.stop

    def on_call(self, t, ret, at):
        assert (t, ret, at) == (0x6000000, 0x658, 0x654)
        self.called = True
        return ret

    def on_leave(self, p):
        assert p == self.stop, hex(p)


class OtherBus(Bus):
    """GCC's code, entropy global and stack occupy a private address space."""

    def __init__(self, banks, fail, seed):
        super().__init__(banks, fail)
        self.extra = bytearray(0x2000)
        self.scratch = bytearray(compiled) + bytearray(128)
        word.pack_into(self.scratch, symbols["_entropy"] - base, seed)

    def local(self, a):
        if base <= a < base + len(self.scratch):
            return self.scratch, a - base
        if stack - 4096 <= a < stack + 4096:
            return self.extra, a - stack + 4096
        return None

    def read(self, a, w):
        own = self.local(a)
        if own:
            b, i = own
            return int.from_bytes(b[i : i + w], "big")
        return super().read(a, w)

    def write(self, a, w, x):
        own = self.local(a)
        if own:
            b, i = own
            b[i : i + w] = int(x & sh.MASK).to_bytes(4, "big")[-w:]
            return
        super().write(a, w, x)


class GCC(sh.CPU):
    def __init__(self, mem, sr, sp, vbr):
        super().__init__(mem, lambda a: half.unpack_from(compiled, a - base)[0])
        self.region = base, base + len(compiled)
        self.R[15] = stack
        self.pr = sentinel
        self.control = sr
        self.soft_sp = sp
        self.vbr = vbr
        self.called = False
        self.barriers = 0

    def in_region(self, p):
        return False

    def on_leave(self, p):
        assert p == sentinel, hex(p)

    def on_call(self, t, ret, at):
        if t == symbols["_f_780"]:
            self.called = True
            return sentinel
        if t == symbols["__builtin_nop"]:
            self.barriers += 1
        elif t == symbols["__builtin_get_cr"]:
            self.R[0] = self.control
        elif t == symbols["__builtin_set_cr"]:
            self.control = self.R[4]
        elif t == symbols["__builtin_set_sp"]:
            self.soft_sp = self.R[4]
        elif t == symbols["__builtin_set_vbr"]:
            self.vbr = self.R[4]
        elif self.region[0] <= t < self.region[1]:
            return t
        else:
            raise ValueError((hex(at), hex(t)))
        return ret


def trial(which, fail):
    rng = random.Random(20261213 + which + fail)
    banks = tuple(rng.randbytes(n) for n in (0x100000, 0x50200, 513))
    r = [rng.getrandbits(32) for _ in range(16)]
    r[15] = 0x060CCB88 if which else word.unpack_from(image, 4)[0]
    seed, sp = r[12], r[15]
    sr = 0x303 if which else 0xF0
    vbr = 0x120 if which else 0
    b = OtherBus(banks, fail, seed)
    g = GCC(b, sr, sp, vbr)
    key = f"_f_{entries[which]:x}"
    g.run(symbols[key], 60000000)
    tb = Bus(banks, fail)
    t = CPU(tb, stops[which])
    t.R = r[:]
    t.set_sr(sr)
    t.vbr = vbr
    if which >= 2:
        tb.frame = sp
    t.run(entries[which], 30000000)
    assert g.called == t.called == (which < 2)
    assert b.fail == tb.fail == 0
    if which >= 2:
        # RTE is beyond the integer interpreter. Verify its address and slot
        # directly and check both registers on the real interrupt stack.
        assert sh2isa.decode(half.unpack_from(image, t.stop)[0], t.stop).mnemonic == "rte"
        assert sh2isa.decode(half.unpack_from(image, t.stop + 2)[0], t.stop + 2).mnemonic == "nop"
        assert t.R == r
        assert tb.saves == [(12, sp - 4, r[0]), (12, sp - 8, r[1]), (4, sp - 8, r[1]), (4, sp - 4, r[0])]
        k = sp - 0x6000000
        tb.work[k - 8 : k] = banks[0][k - 8 : k]
    else:
        assert g.barriers == 19 - fail.bit_count()
        assert t.get_sr() == 0
        stats = struct.unpack_from(">6I", tb.work, 0x775A8)
        assert stats[:4] == tuple(0 if fail & (1 << j) else 0x35530F0F for j in range(4))
        assert (
            word.unpack_from(tb.work, 0xB13C0)[0]
            == t.R[12]
            == ((seed + sum(memoryview(banks[0]).cast("b"))) & sh.MASK)
        )
        assert stats[5] == sum(x[0] for x in struct.iter_unpack(">I", image[:0x36304])) & sh.MASK
        assert tb.work[:0x30C7C] == image[0x780:0x313FC]
        assert tb.work[0x30C7C:0x35B64] == image[0x3141C:0x36304]
    assert (b.read(symbols["_entropy"], 4), g.control, g.soft_sp, g.vbr) == (
        t.R[12],
        t.get_sr(),
        t.R[15],
        t.vbr,
    )
    assert b.banks == tb.banks
    assert b.buf == tb.buf, f"{key}: ordered memory transactions differ"
    print(
        f"{key} faults={fail:#x} {len(b.buf) // event.size} identical transactions "
        f"sha256={hashlib.sha256(b.buf).hexdigest()}",
        flush=True,
    )


def main():
    global image, compiled, symbols
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gcc", type=Path)
    parser.add_argument("--each-bank", action="store_true", help="inject each failure in isolation too")
    args = parser.parse_args()
    image = (ROOT / "build/prog.bin").read_bytes()
    assert (
        hashlib.sha256(image).hexdigest()
        == "d194be16dc778cdc21fe3507b3e6253f69696a08e7d4d9bf031bbe69b45896c7"
    )
    assert (ROOT / "build/tgm2p.bin").read_bytes() == image
    compiled, symbols = compile_other(args.gcc.resolve())
    print(
        f"GCC 14.2.0 {len(compiled)} bytes at {base:#x} sha256={hashlib.sha256(compiled).hexdigest()}",
        flush=True,
    )
    for index, fail in [(2, 0), (3, 0), (4, 0), (1, 15), (0, 0)]:
        trial(index, fail)
    if args.each_bank:
        for fail in spots.values():
            trial(0, fail)


if __name__ == "__main__":
    main()
