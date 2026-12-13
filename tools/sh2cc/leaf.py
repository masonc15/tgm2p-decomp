"""Register-argument leaf ABI and scheduling for short return paths."""

import re

from pycparser import c_ast as A

from .frontend import name_of
from .target import GPR, ZERO, Instruction, Label, Reg, pop, push
from .typesys import VOID, require


def regs_used(ops):
    out = set()
    for op in ops:
        if not isinstance(op, Instruction):
            continue
        for operand in op.args:
            if isinstance(operand, Reg):
                out.add(operand)
            elif str(operand).startswith("@"):
                out.update(GPR[int(n)] for n in re.findall(r"\br(\d+)\b", operand))
    return out


def ins(op, name):
    return isinstance(op, Instruction) and op.op == name


def epilogue(saved):
    # A delayed return restores the oldest saved register in the slot.
    restores = [pop(x) for x in sorted(saved, reverse=True)]
    slot = restores.pop() if restores else Instruction("nop", ())
    return [*restores, Instruction("rts", ()), slot]


def assign_result(ops, src, dst):
    """Coalesce a last definition with the return register if it is a
    simple register copy or a copy followed by a two-address operation."""
    if len(ops) not in (1, 2) or not ins(ops[0], "mov") or ops[0].args[1] != src:
        return None
    start = ops[0].args[0]
    out = [] if start == dst else [Instruction("mov", (start, dst))]
    for op in ops[1:]:
        if (
            not isinstance(op, Instruction)
            or op.op not in ("add", "sub", "and", "or", "xor")
            or op.args[1] != src
            or op.args[0] in (src, dst)
        ):
            return None
        out.append(Instruction(op.op, (op.args[0], dst)))
    return out


def exits(ops):
    """Duplicate a final return over a diamond with a shared result copy.
    Identify the branch arms by their labels and check both data flows."""
    if not ops or not ins(ops[-1], "mov") or len(ops) < 2 or not isinstance(ops[-2], Label):
        return [ops]
    src, dst = ops[-1].args
    if not isinstance(src, Reg) or not isinstance(dst, Reg):
        return [ops]
    join = ops[-2].name
    incoming = {}
    for i, op in enumerate(ops):
        if isinstance(op, Instruction) and op.op in ("bt", "bf", "bra"):
            incoming.setdefault(op.args[0], []).append(i)
    if len(incoming.get(join, ())) != 1:
        return [ops]
    index = incoming[join][0]
    if (
        not ins(ops[index], "bra")
        or index + 2 >= len(ops) - 2
        or not ins(ops[index + 1], "nop")
        or not isinstance(ops[index + 2], Label)
    ):
        return [ops]
    other = ops[index + 2].name
    if len(incoming.get(other, ())) != 1:
        return [ops]
    k = incoming[other][0]
    if k >= index or not (ins(ops[k], "bt") or ins(ops[k], "bf")):
        return [ops]
    left = assign_result(ops[k + 1 : index], src, dst)
    right = assign_result(ops[index + 3 : -2], src, dst)
    if left is None or right is None:
        return [ops]
    return [ops[: k + 1] + left, [ops[index + 2]] + right]


def store_slot(ops):
    """Separate a literal load from the store that consumes it by
    advancing an independent constant return value one operation."""
    if len(ops) < 3:
        return ops
    load, store, value = ops[-3:]
    if (
        ins(load, "mov.l")
        and ins(store, "mov.l")
        and ins(value, "mov")
        and load.args[1] == store.args[0]
        and str(store.args[1]).startswith("@")
        and str(value.args[0]).startswith("#")
        and value.args[1] not in regs_used([store])
    ):
        return ops[:-2] + [value, store]
    return ops


def interleave(ops, saves):
    """Move a save over an independent ALU operation to separate stack
    accesses. Never move one past a label, branch or use of the register."""
    ops = list(ops)
    out = []
    ordered = sorted(saves)
    for i, reg in enumerate(ordered):
        if ops and isinstance(ops[0], Instruction):
            op = ops[0].op
            extend = op.startswith(("exts.", "extu."))
            alu = i and op in {"mov", "xor", "add", "and"}
            if (extend or alu) and not regs_used(ops[:1]).intersection(ordered[i:]):
                out.append(ops.pop(0))
        out.append(push(reg))
    return out + ops


def finish(paths, saved, common=()):
    seq = []
    for path in paths:
        seq.extend(store_slot(path))
        seq.extend(epilogue(saved))
    return interleave(seq, set(saved) - set(common))


def simple_exit(node):
    if isinstance(node, A.Compound):
        return (
            node.block_items
            and isinstance(node.block_items[-1], A.Return)
            and all(isinstance(x, (A.Decl, A.Assignment, A.FuncCall)) for x in node.block_items[:-1])
        )
    return isinstance(node, A.Return)


def guarded(fn, guard, fast):
    """Shrink-wrap saves for a simple early return. Released argument
    registers and any common frame slots may be reused on the cold arm."""
    code = fn.code
    regs = fn.regs
    slow = guard.iftrue
    entry = code.new()
    header, late = [], []
    for ext in code.ops:
        r = ext.args[-1]
        use = fn.uses(guard.cond, r) or fn.uses(slow, r)
        (header if use else late).append(ext)
    code.ops = header
    fn.prefer_tst = True
    fn.branch(guard.cond, entry, True)
    fn.prefer_tst = False
    test = code.ops
    code.ops = late
    fn.stmt(fast, last=True)
    hot_paths = exits(code.ops)
    live = set(GPR[2:15]) - regs.permanent
    hot = live & set().union(*(regs_used(path) for path in hot_paths))

    code.ops = []
    with fn.scope():
        # Free parameters that have no use past the guard on this edge.
        regs.bound = regs.permanent | {ZERO} | {r for r in regs.bound if fn.uses(slow, r)}
        if len(hot) == 1:
            regs.order = (*hot, *GPR)
        fn.stmt(slow, last=True)
    cold_paths = exits(code.ops)
    cold = live & set().union(*(regs_used(path) for path in cold_paths))

    before = live & regs_used(test)
    common = (hot & cold) | before
    hot |= before
    cold |= before
    if (
        len(common) == 1
        and not before
        and len(test) >= 2
        and (ins(test[-1], "bf") or ins(test[-1], "bt"))
    ):
        save = push(next(iter(common)))
        branch = test.pop()
        if len(test) == 1:
            test.extend((save, branch))
        else:
            test.extend((Instruction(branch.op + "/s", branch.args), save))
    else:
        test = [push(r) for r in sorted(common)] + test
    return test + finish(hot_paths, hot, common) + [Label(entry)] + finish(cold_paths, cold, common)


def simple_test(node):
    if isinstance(node, A.UnaryOp) and node.op == "!":
        return simple_test(node.expr)
    if isinstance(node, A.BinaryOp) and node.op in ("==", "!=", ">", ">=", "<", "<="):
        return all(isinstance(x, (A.ID, A.Constant)) for x in (node.left, node.right))
    return isinstance(node, A.ID)


def compile_leaf(fn):
    """The first four arguments use R0..R3. Preserve R2 and higher.
    Use GNU as for natural, executable alignment before literal pools."""
    code = fn.code
    code.fill = None
    items = fn.f.body.block_items or []
    if fn.unit.mode.tables:
        from .shifts import Shift, Table

        plan = Shift.analyze(fn, items)
        if plan:
            return Table(fn, plan).generate()
    if (
        len(items) == 2
        and isinstance(items[0], A.If)
        and items[0].iffalse is None
        and simple_exit(items[0].iftrue)
        and isinstance(items[1], A.Return)
        and simple_test(items[0].cond)
        and not fn.unit.fold(items[0].cond)
    ):
        code.ops = guarded(fn, items[0], items[1])
    else:
        returns = fn.stmt(fn.f.body, last=True)
        require(returns or fn.ret == VOID, "missing return", fn.f)
        if fn.returned:
            code.mark(fn.exit)
        saved = (set(GPR[2:15]) - fn.regs.permanent) & regs_used(code.ops)
        # Whole-frame prologues keep a contiguous save area, except for fixed
        # registers. Shrink-wrapped exits above save each live set separately.
        if saved:
            saved = set(GPR[2 : max(saved).index + 1]) - fn.regs.permanent
        code.ops = [push(r) for r in sorted(saved)] + code.ops + epilogue(saved)
    require(not fn.refs - fn.defined, "undefined label", fn.f)
    return code.render(
        name_of(fn.name),
        saved=[],
        interrupt=False,
        public="static" not in fn.f.decl.storage,
        no_return=True,
    )
