"""Selection and table lowering for variable machine-word shifts.

The ordinary path in expressions.py uses a counted loop. In a leaf return
we can jump to a suffix shared by multiple counts. GNU as computes all table
displacements from labels. This module never supplies instruction encodings.
"""

from dataclasses import dataclass
from itertools import groupby

from pycparser import c_ast as A

from .expressions import Value
from .frontend import name_of
from .leaf import epilogue
from .target import GPR, ZERO, Align, Entry, Ref, imm, indirect, push

BYTE = 8


def single_return(node):
    if isinstance(node, A.Compound) and len(node.block_items or []) == 1:
        node = node.block_items[0]
    return node.expr if isinstance(node, A.Return) else None


def is_id(node, name):
    return isinstance(node, A.ID) and node.name == name


def bound(unit, node, name):
    """Classify a signed comparison by its first excluded value."""
    if not (isinstance(node, A.BinaryOp) and is_id(node.left, name)):
        return None
    v = unit.fold(node.right)
    if not v or not v.ty.integer or not v.ty.signed or v.ty.size > 4:
        return None
    if node.op in ("<", "<="):
        return "below", v.value + (node.op == "<=")
    if node.op in (">=", ">"):
        return "above", v.value + (node.op == ">")
    return None


@dataclass
class Shift:
    value: Value
    count: Value
    operation: str
    bits: int
    negative: object = None
    large: object = None

    @classmethod
    def analyze(cls, fn, items):
        if not items or not fn.ret.integer or fn.ret.size != 4 or fn.code.ops:
            return None
        tail = single_return(items[-1])
        if not (
            isinstance(tail, A.BinaryOp)
            and tail.op in ("<<", ">>")
            and isinstance(tail.left, A.ID)
            and isinstance(tail.right, A.ID)
        ):
            return None
        lhs = fn.vars.get(tail.left.name)
        rhs = fn.vars.get(tail.right.name)
        if not all(isinstance(arg, Value) and arg.ty.integer and arg.ty.size == 4 for arg in (lhs, rhs)):
            return None
        if lhs.reg != ZERO or rhs.reg != GPR[1] or not rhs.ty.signed:
            return None
        op = "shll" if tail.op == "<<" else "shar" if lhs.ty.signed else "shlr"
        result = cls(lhs, rhs, op, lhs.ty.size * BYTE)
        # Merge pure guards with the dispatch. A different range, side
        # effect, or general expression falls back to ordinary C lowering.
        for test in items[:-1]:
            if not isinstance(test, A.If) or test.iffalse:
                return None
            expr = single_return(test.iftrue)
            if expr is None:
                return None
            which = bound(fn.unit, test.cond, tail.right.name)
            val = fn.unit.fold(expr)
            if which == ("below", 0) and result.negative is None:
                if is_id(expr, tail.left.name):
                    result.negative = "identity"
                elif val and val.ty.integer:
                    result.negative = val.value
                else:
                    return None
            elif which == ("above", result.bits) and result.large is None:
                if val and val.ty.integer:
                    result.large = val.value
                elif (
                    isinstance(expr, A.TernaryOp)
                    and lhs.ty.signed
                    and bound(fn.unit, expr.cond, tail.left.name) == ("below", 0)
                ):
                    yes, no = fn.unit.fold(expr.iftrue), fn.unit.fold(expr.iffalse)
                    if not (yes and no and yes.ty.integer and no.ty.integer):
                        return None
                    result.large = (yes.value, no.value)
                else:
                    return None
            else:
                return None
        return result


def suffix(count):
    """Whole-byte logical shifts. Order the small step first to share
    the last shift among counts with a common suffix."""
    return tuple(step for step in (BYTE, 2 * BYTE) if count & step)


def rotations(count, width):
    """When only a few bits survive, masking and rotating can be cheaper
    than entering the chain of single shifts plus its whole-byte steps."""
    keep = width - count
    return keep <= BYTE and keep + 1 < count % BYTE + len(suffix(count))


class Table:
    def __init__(self, fn, plan):
        self.fn = fn
        self.p = plan
        self.c = fn.code
        self.x, self.n = plan.value.reg, plan.count.reg
        self.tmp = fn.regs.temp()
        self.bits = plan.bits
        self.data = self.c.new()
        self.targets = [self.c.new() for _ in range(self.bits)]
        self.arithmetic = plan.operation == "shar"
        self.shared = fn.unit.mode.share_right
        # The unchecked logical entry expects the same arguments and saved
        # temporary as its caller. Its symbol is determined by that ABI.
        self.body = f"__sh2cc_lshr{self.bits}_r{self.tmp.index}"
        self.bias = self.bits - BYTE if self.shared and self.arithmetic else 0
        self.anchor = self.targets[
            self.bias if self.bias else self.bits - 1 if self.arithmetic else BYTE - 1
        ]

    def leave(self):
        self.c.ops.extend(epilogue([self.tmp]))

    def limits(self):
        p, c, t = self.p, self.c, self.tmp
        large = c.new() if p.large is not None else None
        negative = None
        c.ops.append(push(t))
        if p.negative is not None:
            negative = self.targets[0] if p.negative == "identity" else c.new()
            c.emit("cmp/pz", self.n)
            c.emit("bf/s" if large else "bf", negative)
        if large:
            c.const(self.bits, t)
            c.emit("cmp/ge", t, self.n)
            c.emit("bt", large)
        return negative, large

    def address(self):
        """Load a signed byte, add it to a span anchor and jump. Bias
        the index around the split when the table straddles the anchor."""
        c, t, n = self.c, self.tmp, self.n
        table = Ref(self.data, self.bias)
        anchor = Ref(self.anchor)
        if self.bias:
            data = c.literal(table)
            base = c.literal(anchor)
        else:
            base = c.literal(anchor)
            data = c.literal(table)
        c.emit("mov.l", data, t)
        if self.bias:
            c.adjust(n, -self.bias)
            c.emit("add", t, n)
            c.emit("mov.b", indirect(n), t)
        else:
            c.emit("add", n, t)
            c.emit("mov.b", indirect(t), t)
        c.emit("mov.l", base, n)
        c.emit("add", t, n)
        self.jump(n)

    def jump(self, reg):
        self.c.emit("jmp", indirect(reg))
        self.c.emit("nop")

    def dispatch(self):
        c, t = self.c, self.tmp
        if self.shared and self.arithmetic:
            # Logical right is equivalent for nonnegative numbers. The
            # first whole-byte step bounds the useful shared fast path.
            positive, local = c.new(), c.new()
            c.copy(self.x, t)
            c.emit("rotl", t)
            c.emit("bf", positive)
            c.mark(local)
            self.address()
            c.mark(positive)
            c.const(BYTE, t)
            c.emit("cmp/gt", t, self.n)
            c.emit("bf", local)
            c.const(Ref(self.body), t)
            self.jump(t)
        else:
            if self.shared and self.p.operation == "shlr":
                # The guard belongs to this function. Export the unchecked
                # dispatch once per ABI, even with multiple guarded callers.
                providers = self.fn.unit.shared_dispatches
                if self.body not in providers:
                    self.c.ops.append(Entry(self.body))
                    providers.add(self.body)
            self.address()
        c.flush()

    def fallback(self, label, value):
        if label is None or value == "identity":
            return
        c = self.c
        c.mark(label)
        if isinstance(value, tuple):
            negative = c.new()
            c.shift("shll", 1, self.x)
            c.emit("bt", negative)
            c.const(value[1], self.x)
            self.leave()
            c.mark(negative)
            value = value[0]
        c.const(value, self.x)
        self.leave()
        c.flush()

    def chain(self, counts, steps):
        """One jump target per count, entering a shared fall-through chain."""
        first = min(counts)
        for count in reversed(counts):
            self.c.mark(self.targets[count])
            if count != first:
                self.c.shift(self.p.operation, 1, self.x)
        for step in steps:
            self.c.shift(self.p.operation, step, self.x)
        self.leave()

    def logical(self):
        direct = [n for n in range(self.bits) if not rotations(n, self.bits)]
        for steps, counts in groupby(direct, suffix):
            self.chain(list(counts), steps)
        left = self.p.operation == "shll"
        for n in range(self.bits):
            if not rotations(n, self.bits):
                continue
            self.c.mark(self.targets[n])
            keep = self.bits - n
            mask = imm((1 << keep) - 1)
            if left:
                self.c.emit("and", mask, self.x)
            for _ in range(keep):
                self.c.emit("rotr" if left else "rotl", self.x)
            if not left:
                self.c.emit("and", mask, self.x)
            self.leave()

    def signed_right(self):
        # For a negative operand, the upper bits are ones. Once the sign
        # mask fits a signed byte, rotate the surviving bits to the bottom
        # and supply the sign bits with OR. For one byte use a pair of swaps.
        split = self.bias or self.bits
        self.chain(list(range(split)), ())
        c = self.c
        for n in range(split, self.bits):
            c.mark(self.targets[n])
            keep = self.bits - n
            mask = -(1 << (keep - 1))
            if keep == 1:
                c.const(mask, self.x)
            else:
                if keep == BYTE:
                    c.emit("swap.w", self.x, self.n)
                    c.emit("swap.b", self.n, self.x)
                else:
                    for _ in range(keep):
                        c.emit("rotl", self.x)
                c.const(mask, self.n)
                c.emit("or", self.n, self.x)
            self.leave()

    def generate(self):
        neg, large = self.limits()
        self.dispatch()
        self.fallback(neg, self.p.negative)
        self.fallback(large, self.p.large)
        if self.arithmetic:
            self.signed_right()
        else:
            self.logical()
        align = Align(2, 255).text()
        out = [align, f"{self.data}:"]
        out.extend(f"\t.byte {t}-{self.anchor}" for t in self.targets)
        out.append(
            self.c.render(
                name_of(self.fn.name),
                saved=[],
                interrupt=False,
                public="static" not in self.fn.f.decl.storage,
                no_return=True,
            )
        )
        out.append(align)
        return "\n".join(out)
