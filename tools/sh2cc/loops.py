"""Induction-variable updates for forward copy loops."""

from pycparser import c_ast as A

from .expressions import Value
from .target import ZERO, indirect, move_op
from .typesys import VOID


def advancing_pointer(fn, node):
    if not (
        isinstance(node, A.UnaryOp)
        and node.op == "*"
        and isinstance(node.expr, A.UnaryOp)
        and node.expr.op == "p++"
        and isinstance(node.expr.expr, A.ID)
    ):
        return None
    p = fn.vars.get(node.expr.expr.name)
    if isinstance(p, Value) and p.ty.to and not p.ty.const and p.reg not in fn.regs.permanent:
        return p
    return None


def forward_copy(fn, node):
    """At a leaf exit both cursors are dead. Use post-increment loads
    and fold destination increments into indexed stores. Keep the exit
    test after each transfer so that overlap and short tails work."""
    unroll = fn.unit.mode.unroll
    if fn.ret != VOID or not isinstance(node, A.DoWhile) or not unroll:
        return False
    body = node.stmt
    if isinstance(body, A.Compound):
        if len(body.block_items or []) != 1:
            return False
        body = body.block_items[0]
    if not isinstance(body, A.Assignment) or body.op != "=":
        return False
    src = advancing_pointer(fn, body.rvalue)
    dst = advancing_pointer(fn, body.lvalue)
    if not src or not dst or dst.ty.to.const or src.ty.to.base() != dst.ty.to.base():
        return False
    width = src.ty.to.size
    if width not in (1, 2, 4) or ZERO in fn.regs.permanent:
        return False
    test = node.cond
    if not (isinstance(test, A.BinaryOp) and test.op in ("<", ">")):
        return False
    l, r = (test.left, test.right) if test.op == "<" else (test.right, test.left)
    if not (isinstance(l, A.ID) and isinstance(r, A.ID) and fn.vars.get(l.name) == src):
        return False
    end = fn.vars.get(r.name)
    if not isinstance(end, Value) or not end.ty.to or len({ZERO, src.reg, dst.reg, end.reg}) < 4:
        return False
    code = fn.code
    start, done = code.new(), code.new()
    code.mark(start)
    for i in range(unroll):
        code.emit(move_op(width), indirect(src.reg) + "+", ZERO)
        target = indirect(dst.reg) if not i else f"@({i * width},{dst.reg})"
        code.emit(move_op(width), ZERO, target)
        code.emit("cmp/hi", src.reg, end.reg)
        if i + 1 == unroll:
            code.adjust(dst.reg, width * unroll)
            code.emit("bt", start)
        else:
            code.emit("bf", done)
    code.mark(done)
    return True
