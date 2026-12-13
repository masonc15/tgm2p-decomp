"""SH-2 register file, machine operations, and text-section layout.

Labels represent control flow and read-only objects. GNU as handles the
PC-relative displacements and the linker resolves external references.
"""

from contextlib import contextmanager
from dataclasses import dataclass

from .typesys import Ref, require, signed, unsigned


@dataclass(frozen=True, order=True)
class Reg:
    index: int

    def __post_init__(self):
        require(0 <= self.index < 16, "bad register number")

    def __str__(self):
        return f"r{self.index}"


GPR = tuple(Reg(i) for i in range(16))
ZERO, SP = GPR[0], GPR[15]


@dataclass(frozen=True)
class Instruction:
    op: str
    args: tuple

    def text(self):
        return "\t" + self.op + ("\t" + ",".join(map(str, self.args)) if self.args else "")


@dataclass(frozen=True)
class Label:
    name: str

    def text(self):
        return self.name + ":"


@dataclass(frozen=True)
class Entry:
    name: str

    def text(self):
        return f"\t.global {self.name}\n\t.type {self.name}, @function\n{self.name}:"


@dataclass(frozen=True)
class Align:
    log: int
    fill: int | None

    def text(self):
        suffix = "" if self.fill is None else f",{self.fill}"
        return f"\t.p2align {self.log}{suffix}"


@dataclass(frozen=True)
class Object:
    name: str
    width: int
    value: int | Ref

    def text(self):
        directive = {1: ".byte", 2: ".short", 4: ".long"}[self.width]
        value = self.value if isinstance(self.value, Ref) else hex(unsigned(self.value, self.width * 8))
        return f"{self.name}:\n\t{directive}\t{value}"


def indirect(reg):
    return "@" + str(reg)


def indexed(base, delta):
    require(ZERO in (base, delta), "SH indexed addressing requires r0")
    other = base if delta == ZERO else delta
    return f"@(r0,{other})"


def imm(x):
    require(-128 <= x <= 255, "immediate out of bounds")
    return f"#{x}"


def push(reg):
    return Instruction("mov.l", (reg, "@-r15"))


def pop(reg):
    return Instruction("mov.l", ("@r15+", reg))


def move_op(width):
    return {1: "mov.b", 2: "mov.w", 4: "mov.l"}[width]


class Registers:
    """Scoped register reservation and temporary allocation, without spills."""

    def __init__(self, reserved):
        self.permanent = set(reserved) | {SP}
        self.bound = self.permanent.copy()
        self.busy = set()
        self.touched = set()
        self.order = GPR

    def take(self, reg=None, *, temporary=False, avoid=()):
        if reg is None:
            reg = next(
                (r for r in self.order if r not in self.busy and r not in self.bound and r not in avoid),
                None,
            )
        require(reg is not None, "out of registers")
        require(
            reg not in self.busy and reg not in self.bound and reg not in avoid,
            f"register conflict on {reg}",
        )
        (self.busy if temporary else self.bound).add(reg)
        self.touched.add(reg)
        return reg

    def temp(self, prefer=None, avoid=()):
        if prefer in self.bound or prefer in self.busy or prefer in avoid:
            prefer = None
        return self.take(prefer, temporary=True, avoid=avoid)

    @contextmanager
    def scratch(self):
        before = self.busy.copy()
        try:
            yield
        finally:
            self.busy = before


class Machine:
    """Each function owns a pool. Natural non-fallthrough points let the
    assembler place data close to its users without executing it."""

    def __init__(self, labels, zero_by_xor=False, pool_fill=0):
        self.new = labels
        self.zero_by_xor = zero_by_xor
        self.fill = pool_fill
        self.ops = []
        self.pool = {}
        self.has_call = False

    def emit(self, op, *args):
        self.ops.append(Instruction(op, args))

    def mark(self, label):
        self.ops.append(Label(label))

    def jump(self, label, drain=True):
        self.emit("bra", label)
        self.emit("nop")
        if drain:
            self.flush()

    def flush(self):
        if self.pool:
            self.ops.append(Align(2, self.fill))
            self.ops.extend(self.pool.values())
            self.pool.clear()

    def barrier(self):
        if self.pool:
            after = self.new()
            self.jump(after)
            self.mark(after)

    def literal(self, value, width=4, name=None):
        key = name if name else (width, value)
        if key not in self.pool:
            self.pool[key] = Object(self.new(), width, value)
        return self.pool[key].name

    def const(self, value, reg):
        if isinstance(value, int):
            value = signed(value)
            if not value and self.zero_by_xor:
                self.emit("xor", reg, reg)
                return
            if -128 <= value <= 127:
                self.emit("mov", imm(value), reg)
                return
        self.emit("mov.l", self.literal(value), reg)

    def copy(self, src, dst):
        if dst != src:
            self.emit("mov", src, dst)

    def narrow(self, width, is_signed, src, dst):
        if width == 4:
            self.copy(src, dst)
        else:
            require(width in (1, 2), "invalid integer extension")
            self.emit(("exts." if is_signed else "extu.") + ("b" if width == 1 else "w"), src, dst)

    def adjust(self, dst, n):
        require(-128 <= n <= 127, "offset too large")
        if n:
            self.emit("add", imm(n), dst)

    def call(self, reg):
        self.has_call = True
        self.emit("jsr", indirect(reg))
        self.emit("nop")

    def shift(self, direction, count, reg):
        require(0 <= count < 32, "shift count outside [0,31]")
        for step in [1] if direction == "shar" else [16, 8, 2, 1]:
            while count >= step:
                self.emit(direction + (str(step) if step > 1 else ""), reg)
                count -= step

    def render(self, name, *, saved, interrupt, public, no_return):
        prefix = [push(r) for r in saved]
        suffix = []
        if self.has_call and not no_return:
            prefix.append(Instruction("sts.l", ("pr", "@-r15")))
            suffix.append(Instruction("lds.l", ("@r15+", "pr")))
        suffix.extend(pop(r) for r in reversed(saved))
        if not no_return:
            suffix.append(Instruction("rte" if interrupt else "rts", ()))
            suffix.append(Instruction("nop", ()))
        self.ops.extend(suffix)
        self.flush()
        out = [f"\t.global {name}"] if public else []
        out.extend([f"\t.type {name}, @function", name + ":"])
        out.extend(x.text() for x in prefix + self.ops)
        # Alternate entry points can split this body. Like SHC, leave symbol
        # extents unspecified and let the next entry delimit the range.
        return "\n".join(out)
