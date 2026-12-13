"""Select a word of a double-width integer product in a terminal expression.

Track the source bit of each result bit through shifts and conversions.
This also handles the common middle-word extraction with a single XTRCT.
Only terminal expressions may release input registers for the high word.
"""

from pycparser import c_ast as A

from .target import ZERO
from .typesys import require, usual


def wide(unit, node):
    if isinstance(node, A.Cast):
        ty = unit.types.get(node.to_type)
        if ty.integer and ty.size == 8:
            return ty
    return None


def operand(fn, node):
    explicit = wide(fn.unit, node)
    arg = node.expr if explicit else node
    v = fn.vars.get(arg.name) if isinstance(arg, A.ID) else None
    require(
        v is not None and hasattr(v, "reg") and v.ty.integer and v.ty.size == 4,
        "widening product requires word operands",
        node,
    )
    return v, explicit or v.ty


def window(unit, ops, ty):
    # Number a double word from the least significant bit, with None for
    # bits shifted in from zero. All counts are compile-time constants.
    bits = list(range(64))
    for op in reversed(ops):
        if isinstance(op, A.Cast):
            ty = wide(unit, op)
            continue
        n = unit.const(op.right).value
        require(isinstance(n, int) and 0 <= n < 64, "invalid wide shift", op)
        if op.op == "<<":
            require(not ty.signed, "wide left shift requires unsigned value", op)
            bits = [None] * n + bits[: 64 - n]
        else:
            bits = bits[n:] + [bits[-1] if ty.signed else None] * n
    return bits[:32]


def product_return(fn, expr):
    if not (fn.ret.integer and fn.ret.size == 4 and not fn.startup and not fn.irq):
        return False
    node = expr
    if isinstance(node, A.Cast):
        ty = fn.unit.types.get(node.to_type)
        if ty.integer and ty.size == 4:
            node = node.expr
    ops = []
    while wide(fn.unit, node) or isinstance(node, A.BinaryOp) and node.op in ("<<", ">>"):
        ops.append(node)
        node = node.expr if isinstance(node, A.Cast) else node.left
    if not (
        isinstance(node, A.BinaryOp)
        and node.op == "*"
        and (wide(fn.unit, node.left) or wide(fn.unit, node.right))
    ):
        return False
    left, a = operand(fn, node.left)
    right, b = operand(fn, node.right)
    require(left.ty.signed == right.ty.signed, "mixed signedness needs a corrected high word", node)
    bits = window(fn.unit, ops, usual(a, b))
    start = bits[0]
    require(start is not None, "wide result is not a word slice", expr)
    n = min(32, 64 - start)
    require(
        bits[:n] == list(range(start, start + n))
        and (bits[n:] == [None] * (32 - n) or bits[n:] == [63] * (32 - n)),
        "unsupported wide extraction",
        expr,
    )
    code = fn.code
    out = fn.dest(ZERO)
    if start == 0:
        code.emit("mul.l", right.reg, left.reg)
        code.emit("sts", "macl", out)
        return True
    code.emit("dmuls.l" if left.ty.signed else "dmulu.l", right.reg, left.reg)
    if start >= 32:
        code.emit("sts", "mach", out)
        code.shift("shar" if bits[-1] == 63 else "shlr", start - 32, out)
        return True
    # Both operands die here. Reuse a caller-saved input if available.
    reusable = sorted(r for r in (left.reg, right.reg) if 0 < r.index < 8 and r not in fn.regs.permanent)
    hi = fn.dest(reusable[0]) if reusable else fn.regs.temp(avoid=(out,))
    code.emit("sts", "mach", hi)
    code.emit("sts", "macl", out)
    if start == 16:
        code.emit("xtrct", hi, out)
    else:
        code.shift("shll", 32 - start, hi)
        code.shift("shlr", start, out)
        code.emit("or", hi, out)
    return True
