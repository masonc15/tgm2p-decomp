"""Instruction selection for scalar C expressions."""

from dataclasses import dataclass

from pycparser import c_ast as A

from .division import division_node, emit_division
from .frontend import name_of
from .target import GPR, SP, ZERO, imm, indexed, indirect, move_op
from .typesys import INT, UINT, VOID, CType, Diagnostic, Ref, require, usual


@dataclass(frozen=True)
class Value:
    ty: CType
    reg: object


@dataclass(frozen=True)
class Memory:
    ty: CType
    operand: str


ALU = {"+": "add", "-": "sub", "&": "and", "|": "or", "^": "xor"}
PREDICATES = {"==", "!=", ">", ">=", "<", "<="}


class Expressions:
    def dest(self, into=None):
        if into is None:
            return self.regs.temp()
        self.regs.touched.add(into)
        if into not in self.regs.bound and into != SP:
            self.regs.busy.add(into)
        return into

    def uses(self, node, reg):
        if isinstance(node, A.ID):
            v = self.vars.get(node.name)
            return isinstance(v, Value) and v.reg == reg
        return any(self.uses(child, reg) for child in node)

    def as_reg(self, value, into):
        if into is None or into == value.reg:
            return value
        self.code.copy(value.reg, self.dest(into))
        return Value(value.ty, into)

    def location(self, node):
        if isinstance(node, A.ID):
            k = node.name
            if k in self.vars:
                loc = self.vars[k]
                require(isinstance(loc, Value), "static object is not assignable", node)
                return loc
            require(k in self.unit.objects, f"undeclared identifier {k}", node)
            ty = self.unit.objects[k]
            if k in self.unit.static:
                require(ty.size in (2, 4), "PC-relative objects must be words", node)
                return Memory(ty, self.unit.static[k][0].name)
            r = self.regs.temp()
            self.code.const(Ref(name_of(k)), r)
            return Memory(ty, indirect(r))
        if isinstance(node, A.ArrayRef):
            ptr = self.read(node.name)
            ty = ptr.ty.to
            require(ty and ty.size, "cannot subscript this value", node)
            addr = self.subscript(ptr, node.subscript, ty.size)
            return Memory(ty, addr)
        if isinstance(node, A.UnaryOp) and node.op == "*":
            p = node.expr
            # A byte-address sum followed by a cast to the transfer size
            # can fold into SH's indexed mode independently of that size.
            if isinstance(p, A.Cast) and isinstance(p.expr, A.BinaryOp) and p.expr.op == "+":
                cast = self.unit.types.get(p.to_type)
                require(cast.to and cast.to.size, "expected a data pointer", p)
                a = self.read(p.expr.left)
                scale = a.ty.to.size if a.ty.to else 1
                return Memory(cast.to, self.subscript(a, p.expr.right, scale))
            ptr = self.read(p)
            require(ptr.ty.to and ptr.ty.to.size, "invalid dereference", node)
            return Memory(ptr.ty.to, indirect(ptr.reg))
        raise Diagnostic(f"unsupported lvalue at {node.coord}")

    def subscript(self, ptr, index, scale):
        require(scale in (1, 2, 4), "invalid array element width", index)
        v = self.read(index)
        require(v.ty.integer, "index must be an integer", index)
        r = v.reg
        if scale != 1:
            r = self.regs.temp()
            self.code.copy(v.reg, r)
            self.code.shift("shll", scale.bit_length() - 1, r)
        if ZERO in (ptr.reg, r):
            return indexed(ptr.reg, r)
        base = self.regs.temp()
        self.code.copy(ptr.reg, base)
        self.code.emit("add", r, base)
        return indirect(base)

    def load(self, loc, into=None, discard=False):
        if isinstance(loc, Value):
            return self.as_reg(loc, into)
        dst = self.dest(into)
        ty = loc.ty
        self.code.emit(move_op(ty.size), loc.operand, dst)
        if ty.size < 4 and not ty.signed and not discard:
            self.code.narrow(ty.size, False, dst, dst)
        return Value(ty, dst)

    def store(self, loc, src):
        require(not loc.ty.const, "write to read-only storage")
        if isinstance(loc, Value):
            self.code.narrow(loc.ty.size, loc.ty.signed, src.reg, loc.reg)
            return loc
        self.code.emit(move_op(loc.ty.size), src.reg, loc.operand)
        return Value(loc.ty, src.reg)

    def assign_reg(self, loc, node):
        require(loc.ty.size in (1, 2, 4), "invalid register type", node)
        v = self.read(node, into=loc.reg)
        if loc.ty.size < 4 and loc.ty.base() != v.ty.base():
            self.code.narrow(loc.ty.size, loc.ty.signed, v.reg, loc.reg)
        return loc

    def assign(self, node, discard):
        loc = self.location(node.lvalue)
        require(not loc.ty.const, "read-only assignment", node)
        if node.op == "=":
            if isinstance(loc, Value):
                return self.assign_reg(loc, node.rvalue)
            value = self.read(node.rvalue)
        else:
            old = self.load(loc)
            value = self.binary(node.op[:-1], old, node.rvalue, old.reg)
        result = self.store(loc, value)
        if not discard and isinstance(loc, Memory) and loc.ty.size < 4:
            r = self.regs.temp()
            self.code.narrow(loc.ty.size, loc.ty.signed, result.reg, r)
            return Value(loc.ty, r)
        return result

    def increment(self, node, discard):
        loc = self.location(node.expr)
        v = self.load(loc)
        old = None
        if node.op.startswith("p") and not discard:
            old = self.as_reg(v, self.regs.temp())
        delta = v.ty.to.size if v.ty.to else 1
        require(delta, "invalid pointer increment", node)
        self.code.adjust(v.reg, -delta if "-" in node.op else delta)
        result = self.store(loc, v)
        if not discard and isinstance(loc, Memory) and loc.ty.size < 4:
            self.code.narrow(loc.ty.size, loc.ty.signed, result.reg, result.reg)
        return old or result

    def binary(self, op, lhs, right, into):
        dst = self.dest(into)
        const = self.unit.fold(right)
        immediate = const and isinstance(const.value, int)
        if op in ("<<", ">>") and immediate:
            self.code.copy(lhs.reg, dst)
            ty = lhs.ty.promoted()
            self.code.shift("shll" if op == "<<" else "shar" if ty.signed else "shlr", const.value, dst)
            return Value(ty, dst)
        if op in ("<<", ">>"):
            ty = lhs.ty.promoted()
            count = self.read(right)
            require(count.ty.integer, "invalid variable shift", right)
            loop, done = self.code.new(), self.code.new()
            counter = self.regs.temp()
            self.code.copy(count.reg, counter)
            self.code.copy(lhs.reg, dst)
            self.is_zero(counter)
            self.code.emit("bt", done)
            self.code.mark(loop)
            self.code.shift("shll" if op == "<<" else "shar" if ty.signed else "shlr", 1, dst)
            self.code.emit("dt", counter)
            self.code.emit("bf", loop)
            self.code.mark(done)
            return Value(ty, dst)
        scale = lhs.ty.to.size if lhs.ty.to else 1
        if lhs.ty.to:
            require(op in ("+", "-") and scale, "invalid pointer operation")
        if op in ("+", "-") and immediate:
            n = const.value * scale * (1 if op == "+" else -1)
            if -128 <= n <= 127:
                self.code.copy(lhs.reg, dst)
                self.code.adjust(dst, n)
                return Value(lhs.ty if lhs.ty.to else usual(lhs.ty, const.ty), dst)
        if op in ("&", "|", "^") and immediate and dst == ZERO and 0 <= const.value <= 255:
            self.code.copy(lhs.reg, dst)
            self.code.emit(ALU[op], imm(const.value), dst)
            return Value(usual(lhs.ty, const.ty), dst)
        rhs = self.read(right)
        if scale != 1:
            require(rhs.ty.integer and scale in (2, 4), "unsupported pointer arithmetic")
            rhs = self.as_reg(rhs, self.regs.temp())
            self.code.shift("shll", scale.bit_length() - 1, rhs.reg)
        ty = lhs.ty if lhs.ty.to else usual(lhs.ty, rhs.ty)
        require(ty.size <= 4, "wide arithmetic requires a supported wide operation")
        if op == "*":
            self.code.emit("mul.l", rhs.reg, lhs.reg)
            self.code.emit("sts", "macl", dst)
        else:
            require(op in ALU, "unsupported binary operation " + op)
            if rhs.reg == dst and lhs.reg != dst:
                if op in ("+", "&", "|", "^"):
                    lhs, rhs = rhs, lhs
                else:
                    rhs = self.as_reg(rhs, self.regs.temp())
            self.code.copy(lhs.reg, dst)
            self.code.emit(ALU[op], rhs.reg, dst)
        return Value(ty, dst)

    def read(self, node, into=None, discard=False):
        c = self.unit.fold(node)
        if c is not None:
            require(c.ty.size <= 4, "wide constant as a word", node)
            reg = self.dest(into)
            self.code.const(c.value, reg)
            return Value(c.ty, reg)
        if isinstance(node, A.ID):
            var = self.vars.get(node.name)
            if var and not isinstance(var, Value):
                label = self.code.literal(var.init, name=var.ident)
                return self.load(Memory(var.ty, label), into, discard)
            return self.load(self.location(node), into, discard)
        if isinstance(node, A.ArrayRef):
            return self.load(self.location(node), into, discard)
        if division_node(node):
            return emit_division(self, node, into)
        if isinstance(node, A.Cast):
            ty = self.unit.types.get(node.to_type)
            if division_node(node.expr) and ty.integer and ty.size == 4:
                return emit_division(self, node.expr, into, cast=ty)
            if ty == VOID:
                require(discard, "void value", node)
                return self.read(node.expr, discard=True)
            require(ty.size in (1, 2, 4), "unsupported cast", node)
            v = self.read(node.expr, into)
            if ty.size == 4 or v.ty.base() == ty.base():
                return Value(ty, v.reg)
            dst = self.dest(into)
            self.code.narrow(ty.size, ty.signed, v.reg, dst)
            return Value(ty, dst)
        if isinstance(node, A.Assignment):
            return self.as_reg(self.assign(node, discard), into)
        if isinstance(node, A.UnaryOp):
            if node.op == "*":
                return self.load(self.location(node), into, discard)
            if node.op in ("++", "--", "p++", "p--"):
                return self.as_reg(self.increment(node, discard), into)
            if node.op in ("~", "-", "+"):
                v = self.read(node.expr)
                reg = self.dest(into)
                if node.op == "+":
                    self.code.copy(v.reg, reg)
                else:
                    self.code.emit("not" if node.op == "~" else "neg", v.reg, reg)
                return Value(v.ty.promoted(), reg)
            if node.op == "!":
                return self.boolean(node, into)
        if isinstance(node, A.BinaryOp):
            if node.op in PREDICATES or node.op in ("&&", "||"):
                return self.boolean(node, into)
            prefer = into if into is not None and not self.uses(node.right, into) else None
            lhs = self.read(node.left, prefer)
            return self.binary(node.op, lhs, node.right, into)
        if isinstance(node, A.TernaryOp):
            other, done = self.unit.fresh(), self.unit.fresh()
            self.branch(node.cond, other, False)
            reg = self.dest(into)
            with self.regs.scratch():
                x = self.read(node.iftrue, reg)
            self.code.jump(done)
            self.code.mark(other)
            with self.regs.scratch():
                y = self.read(node.iffalse, reg)
            self.code.mark(done)
            return Value(usual(x.ty, y.ty), reg)
        if isinstance(node, A.FuncCall) and isinstance(node.name, A.ID):
            ctls = {"_builtin_get_cr": "sr", "_builtin_get_vbr": "vbr", "_builtin_get_gbr": "gbr"}
            if node.name.name in ctls and not node.args:
                r = self.dest(into)
                self.code.emit("stc", ctls[node.name.name], r)
                return Value(UINT, r)
        raise Diagnostic(f"unsupported {type(node).__name__} at {node.coord}")

    def boolean(self, node, into):
        yes, done = self.unit.fresh(), self.unit.fresh()
        self.branch(node, yes, True)
        dst = self.dest(into)
        self.code.const(0, dst)
        self.code.jump(done)
        self.code.mark(yes)
        self.code.const(1, dst)
        self.code.mark(done)
        return Value(INT, dst)

    def branch(self, node, label, sense):
        const = self.unit.fold(node)
        if const is not None:
            if bool(const.value) == sense:
                self.code.jump(label)
            return
        if isinstance(node, A.UnaryOp) and node.op == "!":
            self.branch(node.expr, label, not sense)
            return
        if isinstance(node, A.BinaryOp) and node.op in ("&&", "||"):
            if (node.op == "||") == sense:
                self.branch(node.left, label, sense)
                self.branch(node.right, label, sense)
            else:
                skip = self.unit.fresh()
                self.branch(node.left, skip, not sense)
                self.branch(node.right, label, sense)
                self.code.mark(skip)
            return
        with self.regs.scratch():
            if isinstance(node, A.BinaryOp) and node.op in PREDICATES:
                op = node.op
                x = self.read(node.left)
                c = self.unit.fold(node.right)
                if op in ("==", "!=") and c and c.value == 0:
                    self.is_zero(x.reg)
                elif (
                    op in ("==", "!=")
                    and c
                    and x.reg == ZERO
                    and isinstance(c.value, int)
                    and -128 <= c.value <= 127
                ):
                    self.code.emit("cmp/eq", imm(c.value), x.reg)
                else:
                    y = self.read(node.right)
                    if op in ("==", "!="):
                        self.code.emit("cmp/eq", y.reg, x.reg)
                    else:
                        sign = not (x.ty.to or y.ty.to) and usual(x.ty, y.ty).signed
                        relation = (
                            ("ge" if sign else "hs") if op in (">=", "<") else ("gt" if sign else "hi")
                        )
                        self.code.emit("cmp/" + relation, y.reg, x.reg)
                if op in ("!=", "<", "<="):
                    sense = not sense
            else:
                self.is_zero(self.read(node).reg)
                sense = not sense
            self.code.emit("bt" if sense else "bf", label)

    def is_zero(self, reg):
        if reg == ZERO and not self.prefer_tst:
            self.code.emit("cmp/eq", imm(0), reg)
        else:
            self.code.emit("tst", reg, reg)

    def call_stmt(self, node):
        name = node.name.name if isinstance(node.name, A.ID) else None
        args = node.args.exprs if node.args else []
        if name == "_builtin_nop":
            require(not args, "nop takes no arguments", node)
            self.code.emit("nop")
            return False
        system = {
            "_builtin_set_cr": "sr",
            "_builtin_set_gbr": "gbr",
            "_builtin_set_vbr": "vbr",
            "_builtin_set_sp": "sp",
        }
        if name in system:
            require(len(args) == 1, "control register write arity", node)
            key = system[name]
            if key == "sp":
                require(self.startup, "stack assignment outside startup", node)
                self.read(args[0], SP)
                self.code.barrier()
            else:
                r = self.regs.temp(prefer=ZERO if key == "sr" else GPR[3])
                self.read(args[0], r)
                self.code.emit("ldc", r, key)
            return False
        require(not args, "only nullary calls supported", node)
        if name in self.unit.startup:
            require(self.startup, "entry transfer outside startup", node)
            self.code.jump(name_of(name))
            return True
        require(self.startup, "ordinary nested calls unsupported", node)
        reg = self.regs.temp(GPR[3])
        ptr = self.read(node.name, reg)
        require(ptr.ty.to and ptr.ty.to.function, "non-function called", node)
        self.code.call(ptr.reg)
        return False
