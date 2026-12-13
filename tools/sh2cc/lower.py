"""Control-flow lowering and allocation of locals."""

from contextlib import contextmanager
from dataclasses import dataclass

from pycparser import c_ast as A

from .division import division_node, emit_division
from .expressions import Expressions, Value
from .frontend import name_of
from .products import product_return
from .target import GPR, ZERO, Entry, Machine, Registers
from .typesys import VOID, Diagnostic, require


@dataclass(frozen=True)
class Stored:
    ty: object
    init: object
    ident: str


class Function(Expressions):
    def __init__(self, unit, definition):
        self.unit = unit
        self.f = definition
        self.name = definition.decl.name
        self.irq = self.name in unit.irq
        self.startup = self.name in unit.startup
        self.ret = unit.types.get(definition.decl).to
        self.code = Machine(unit.fresh, unit.mode.clear_by_xor)
        self.regs = Registers(set(unit.registers.values()) | set(unit.mode.fixed))
        self.vars = {k: Value(unit.objects[k], v) for k, v in unit.registers.items()}
        self.targets = {}
        self.refs = set()
        self.defined = set()
        self.loops = []
        self.exit = unit.fresh()
        self.returned = False
        self.prefer_tst = False

    def parameters(self):
        args = self.f.decl.type.args
        if not args:
            return
        if len(args.params) == 1 and self.unit.types.get(args.params[0]) == VOID:
            return
        require(not self.irq and not self.startup, "exception or startup arguments", args)
        require(len(args.params) <= 4, "stack parameters are unsupported", args)
        for pos, decl in enumerate(args.params):
            require(isinstance(decl, A.Decl) and decl.name, "unnamed parameter", decl)
            ty = self.unit.types.get(decl)
            require(ty.size in (1, 2, 4), "invalid argument width", decl)
            first = 0 if self.unit.mode.regparm else 4
            reg = self.regs.take(GPR[first + pos])
            self.vars[decl.name] = Value(ty, reg)
            self.code.narrow(ty.size, ty.signed, reg, reg)

    def generate(self):
        self.parameters()
        if self.unit.mode.regparm:
            from .leaf import compile_leaf

            require(not self.startup and not self.irq, "separate calling conventions required")
            return compile_leaf(self)
        ends = self.stmt(self.f.body, last=True)
        require(not self.refs - self.defined, "undefined label", self.f)
        if self.startup:
            require(ends and not self.returned, "startup entry must not return", self.f)
            saved = []
        elif self.irq:
            require(self.ret == VOID, "interrupt must return void", self.f)
            used = self.regs.touched.copy()
            if self.unit.mode.preserve_pair:
                used.update(GPR[:2])
            if self.code.has_call:
                used.update(GPR[:8])
            saved = sorted(used)
        else:
            require(ends or self.ret == VOID, "missing return", self.f)
            saved = sorted(r for r in self.regs.touched if r.index >= 8)
        if self.returned:
            self.code.mark(self.exit)
        return self.code.render(
            name_of(self.name),
            saved=saved,
            interrupt=self.irq,
            public="static" not in self.f.decl.storage,
            no_return=self.startup,
        )

    @contextmanager
    def scope(self):
        old_vars, old_regs = self.vars.copy(), self.regs.bound.copy()
        try:
            yield
        finally:
            self.vars = old_vars
            self.regs.bound = old_regs

    def local(self, decl):
        name = decl.name
        ty = self.unit.types.get(decl)
        require(
            name not in self.vars
            and name not in self.unit.consts
            and name not in self.unit.objects
            and name not in self.unit.functions,
            "shadowing unsupported",
            decl,
        )
        require(
            not ty.volatile and ty.size in (1, 2, 4),
            "automatic storage requires a register-sized, nonvolatile type",
            decl,
        )
        if "static" in decl.storage:
            require(ty.const and decl.init and ty.size == 4, "expected a read-only word", decl)
            v = self.unit.const(decl.init).cast(ty)
            self.vars[name] = Stored(ty, v.value, self.unit.fresh())
            return
        require(set(decl.storage) <= {"register", "auto"}, "unsupported local storage", decl)
        # Keep the argument bank available for temporary values when locals
        # live over a loop in the register calling convention.
        bank = GPR[:4] if self.unit.mode.regparm else ()
        v = Value(ty, self.regs.take(avoid=bank))
        if decl.init is not None:
            with self.regs.scratch():
                self.assign_reg(v, decl.init)
        self.vars[name] = v

    def target(self, label):
        if label not in self.targets:
            self.targets[label] = self.unit.fresh()
        return self.targets[label]

    def loop(self, node):
        body, step, done = (self.unit.fresh() for _ in range(3))
        repeat = isinstance(node, A.DoWhile)
        pretested = not repeat and node.cond is not None
        infinite = node.cond is None
        if node.cond is not None:
            constant = self.unit.fold(node.cond)
            if constant is not None and constant.value:
                infinite = True
                pretested = False
        with self.scope():
            if isinstance(node, A.For) and node.init:
                self.stmt(node.init)
            if pretested:
                self.code.mark(step if isinstance(node, A.While) else body)
                self.branch(node.cond, done, False)
            else:
                self.code.mark(body)
            loop = [step, done, False]
            self.loops.append(loop)
            self.stmt(node.stmt)
            self.loops.pop()
            if not (pretested and isinstance(node, A.While)):
                self.code.mark(step)
            if isinstance(node, A.For) and node.next:
                self.stmt(node.next)
            if repeat and not infinite:
                self.branch(node.cond, body, True)
            else:
                self.code.jump(step if pretested and isinstance(node, A.While) else body)
            self.code.mark(done)
        return infinite and not loop[2]

    def if_statement(self, node, last):
        cond = self.unit.fold(node.cond)
        if cond is not None:
            return self.stmt(node.iftrue if cond.value else node.iffalse, last=last)
        if not node.iffalse and isinstance(node.iftrue, A.Goto):
            self.refs.add(node.iftrue.name)
            self.branch(node.cond, self.target(node.iftrue.name), True)
            return False
        other = self.unit.fresh()
        self.branch(node.cond, other, False)
        a = self.stmt(node.iftrue, last=last and not node.iffalse)
        if not node.iffalse:
            self.code.mark(other)
            return False
        done = self.unit.fresh()
        if not a:
            self.code.jump(done)
        self.code.mark(other)
        b = self.stmt(node.iffalse, last=last)
        self.code.mark(done)
        return a and b

    def stmt(self, node, last=False):
        if node is None or isinstance(node, A.EmptyStatement):
            return False
        if isinstance(node, A.Compound):
            with self.scope():
                items = node.block_items or []
                end = False
                for i, item in enumerate(items):
                    end = self.stmt(item, last=last and i + 1 == len(items))
                return end
        if isinstance(node, A.DeclList):
            for d in node.decls:
                self.local(d)
        elif isinstance(node, A.Decl):
            self.local(node)
        elif isinstance(node, A.Label):
            require(node.name not in self.defined, "duplicate label", node)
            self.defined.add(node.name)
            if node.name in self.unit.entries:
                require(
                    self.startup and node.name not in self.unit.exported,
                    "alternate entry requires a unique startup label",
                    node,
                )
                self.unit.exported.add(node.name)
                self.code.ops.append(Entry(name_of(node.name)))
            self.code.mark(self.target(node.name))
            return self.stmt(node.stmt, last=last)
        elif isinstance(node, A.Goto):
            self.refs.add(node.name)
            self.code.jump(self.target(node.name))
            return True
        elif isinstance(node, (A.Break, A.Continue)):
            require(self.loops, "loop transfer outside a loop", node)
            loop = self.loops[-1]
            out = isinstance(node, A.Break)
            if out:
                loop[2] = True
            self.code.jump(loop[int(out)])
            return True
        elif isinstance(node, A.If):
            return self.if_statement(node, last)
        elif isinstance(node, (A.For, A.While, A.DoWhile)):
            if last and self.unit.mode.regparm:
                from .loops import forward_copy

                if forward_copy(self, node):
                    return False
            return self.loop(node)
        elif isinstance(node, A.Return):
            self.returned = True
            if node.expr:
                require(self.ret != VOID, "return value in void function", node)
                with self.regs.scratch():
                    expr = node.expr
                    cast = self.unit.types.get(expr.to_type) if isinstance(expr, A.Cast) else None
                    if product_return(self, expr):
                        pass
                    elif self.ret.integer and self.ret.size == 4 and division_node(expr):
                        emit_division(self, expr, ZERO, last_use=True)
                    elif (
                        self.ret.integer
                        and self.ret.size == 4
                        and cast
                        and cast.integer
                        and cast.size == 4
                        and division_node(expr.expr)
                    ):
                        emit_division(self, expr.expr, ZERO, last_use=True, cast=cast)
                    else:
                        self.assign_reg(Value(self.ret, ZERO), expr)
            else:
                require(self.ret == VOID, "expected a return value", node)
            if not last:
                self.code.jump(self.exit)
            return True
        elif isinstance(node, A.FuncCall):
            with self.regs.scratch():
                return self.call_stmt(node)
        elif isinstance(node, A.ExprList):
            for e in node.exprs:
                self.stmt(e)
        elif isinstance(node, (A.Assignment, A.Cast, A.UnaryOp, A.ID, A.ArrayRef)):
            with self.regs.scratch():
                self.read(node, discard=True)
        else:
            raise Diagnostic(f"unsupported statement {type(node).__name__} at {node.coord}")
        return False
