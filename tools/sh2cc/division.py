"""Integer division for the big-endian SH-2.

DIV1 is one non-restoring step. The low half of the state holds the
unconsumed numerator and the quotient in progress, the high half a
partial remainder. T carries a bit between steps. See the SH-1/SH-2
Software Manual, DIV0S, DIV0U and DIV1.
"""

from dataclasses import dataclass

from pycparser import c_ast as A

from .typesys import INT, require, usual


@dataclass(frozen=True)
class Division:
    bits: int
    signed: bool
    remainder: bool

    @property
    def packed(self):
        # A pair of halfwords fits in a single machine register.
        return 2 * self.bits <= 32

    def steps(self, code, denominator, high, low):
        for _ in range(self.bits):
            if not self.packed:
                code.emit("rotcl", low)
            code.emit("div1", denominator, high)

    def lower(self, code, temp, dividend, divisor, result):
        """Arguments are non-aliasing. The dividend and, for the packed
        case, the divisor are writable. Other input values stay live."""
        # The unsigned remainder has two possible definitions at loop exit.
        # Reserve a destination before allocating the working state so their
        # live ranges don't interfere. Tail merging may eliminate this copy.
        merge = temp() if self.remainder and not self.signed else None
        zero = temp() if self.signed else None
        high = dividend if self.packed else temp()
        sign = temp() if self.signed and self.remainder else None
        if self.signed:
            code.const(0, zero)
            # The signed recurrence uses a one's-complement numerator.
            # Keep the original sign only if we need a remainder. Start
            # aligning the divisor early when T must live across MOVT.
            if self.packed and sign:
                code.shift("shll", self.bits, divisor)
            code.emit("div0s", zero, dividend)
            if sign:
                code.emit("movt", sign)
            if not self.packed:
                code.emit("subc", high, high)
            code.emit("subc", zero, dividend)
            if self.packed and not sign:
                code.shift("shll", self.bits, divisor)
            code.emit("div0s", divisor, high)
            self.steps(code, divisor, high, dividend)
        else:
            code.const(0, high)
            # Keep the original divisor live through the final correction.
            den = temp() if merge else divisor
            code.copy(divisor, den)
            code.emit("div0u")
            self.steps(code, den, high, dividend)
        if not self.remainder:
            q = dividend
            if self.packed:
                q = result
                code.narrow(self.bits // 8, True, dividend, q)
            code.emit("rotcl", q)
            if self.signed:
                code.emit("addc", zero, q)
            code.copy(q, result)
        elif self.signed:
            # The sign of the residual must be that of the original
            # dividend. Correct a disagreement by one final step with the
            # shifted partial remainder and restore the numerator bias.
            done = code.new()
            code.emit("div0s", zero, high)
            code.emit("movt", zero)
            code.emit("xor", sign, zero)
            code.emit("rotcr", zero)
            code.emit("bf", done)
            code.emit("div0s", divisor, high)
            code.shift("shar", 1, high)
            code.emit("div1", divisor, high)
            code.mark(done)
            if self.packed:
                code.shift("shlr", self.bits, high)
            code.emit("add", sign, high)
            code.narrow(self.bits // 8, True, high, result)
        else:
            # T clear denotes a negative residual. Add the divisor back.
            negative, done = code.new(), code.new()
            code.emit("bf", negative)
            code.copy(high, merge)
            code.jump(done, drain=False)
            code.mark(negative)
            code.copy(divisor, merge)
            code.emit("add", high, merge)
            code.mark(done)
            code.copy(merge, result)


def division_node(node):
    return isinstance(node, A.BinaryOp) and node.op in ("/", "%")


def emit_division(fn, node, into, *, cast=None, last_use=False):
    from .expressions import Value

    def operand(expr):
        # A widening conversion followed by a low-word result needs only
        # the narrow arithmetic when both inputs fit signed machine words.
        if isinstance(expr, A.Cast):
            ty = fn.unit.types.get(expr.to_type)
            if ty.integer and ty.size == 8:
                require(
                    ty.signed and cast and cast.integer and cast.size == 4,
                    "unsupported wide division",
                    expr,
                )
                return fn.read(expr.expr), True
        return fn.read(expr), False

    denominator = fn.unit.fold(node.right)
    require(denominator is None or denominator.value != 0, "constant division by zero", node)
    # Limit temporary lifetimes to this subexpression. Only the quotient or
    # remainder may reach another operation in the enclosing expression.
    live = fn.regs.busy.copy()
    a, aw = operand(node.left)
    b, bw = operand(node.right)
    ty = usual(a.ty, b.ty)
    if aw or bw:
        require(a.ty.promoted().signed and b.ty.promoted().signed, "wide unsigned operand", node)
        ty = INT
    require(ty.size == 4, "unsupported division width", node)
    packed = ty.signed and a.ty.signed and b.ty.signed and max(a.ty.size, b.ty.size) <= 2
    operation = Division(16 if packed else 32, ty.signed, node.op == "%")
    result = fn.dest(into)

    def writable(r):
        return r in fn.regs.busy or (last_use and r not in fn.regs.permanent)

    x, y = a.reg, b.reg
    if x == y or not writable(x):
        x = fn.regs.temp()
        fn.code.copy(a.reg, x)
    if packed and not writable(y):
        y = fn.regs.temp()
        fn.code.copy(b.reg, y)
    operation.lower(fn.code, fn.regs.temp, x, y, result)
    fn.regs.busy = live
    return Value(cast or ty, fn.dest(result))
