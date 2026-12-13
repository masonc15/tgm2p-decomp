"""Freestanding C translation unit. No inline assembly or bytecode extension."""

import re
from dataclasses import dataclass

from pycparser import c_ast as A
from pycparser import c_parser

from .target import GPR, Align, Object
from .typesys import (
    INT,
    Constant,
    Diagnostic,
    Ref,
    Types,
    const_bin,
    parse_integer,
    require,
)


def name_of(name):
    require(re.fullmatch(r"[a-zA-Z_]\w*", name, re.ASCII), "invalid symbol name")
    return "_" + name


@dataclass(frozen=True)
class Mode:
    fixed: tuple = ()
    clear_by_xor: bool = False
    preserve_pair: bool = False
    regparm: bool = False
    unroll: int = 0
    tables: bool = False
    share_right: bool = False


def clean(source):
    # Integer-only subset, including preprocessed programs. Compiler pragmas
    # have a closed grammar and never contribute text to an assembler operand.
    s = re.sub(r"/\*.*?\*/", lambda m: " " + "\n" * m[0].count("\n"), source, flags=re.DOTALL)
    s = re.sub(r"//[^\n]*", "", s)
    require(
        not re.search(r"^\s*#(?!\s*pragma\b)", s, re.MULTILINE), "preprocess the file before compiling"
    )
    return s


class Unit:
    def __init__(self, source, mode):
        self.mode = mode
        self.types = Types()
        self.consts = {}
        self.static = {}
        self.arrays = {}
        self.entries = set()
        self.exported = set()
        self.shared_dispatches = set()
        self.objects = {}
        self.registers = {}
        self.functions = {}
        self.defined = set()
        self.irq = set()
        self.startup = set()
        self.sequence = 0
        self.tree = c_parser.CParser().parse(clean(source))
        for item in self.tree.ext:
            if isinstance(item, A.Typedef):
                self.types.names[item.name] = self.types.get(item)
            elif isinstance(item, A.Pragma):
                self.pragma(item)
            elif isinstance(item, A.Decl):
                self.top(item)
            elif isinstance(item, A.FuncDef):
                require(not item.param_decls, "K&R declarations unsupported", item)
                name = item.decl.name
                require(name not in self.defined, "duplicate definition", item)
                self.defined.add(name)
                self.top(item.decl)
            else:
                raise Diagnostic("unsupported external declaration")
        require(not self.startup & self.irq, "conflicting calling conventions")
        require((self.startup | self.irq) <= self.defined, "missing exception entry")
        require(self.registers.keys() <= self.objects.keys(), "missing register declaration")
        require(not set(mode.fixed) & set(self.registers.values()), "fixed register conflict")

    def fresh(self):
        self.sequence += 1
        return ".L" + str(self.sequence)

    def pragma(self, node):
        match = re.fullmatch(r"\s*(?:sh2cc\s+)?(\w+)\s*\(([^()]*)\)\s*", node.string)
        require(match, "malformed pragma", node)
        kind, spec = match.groups()
        for operand in spec.split(","):
            arg = operand.strip()
            if kind in ("interrupt", "startup", "entry"):
                name_of(arg)
                group = {"interrupt": self.irq, "startup": self.startup, "entry": self.entries}
                group[kind].add(arg)
            elif kind == "global_register":
                m = re.fullmatch(r"(\w+)\s*=\s*[rR](\d+)", arg)
                require(m and 0 <= int(m[2]) < 15, "invalid register", node)
                reg = GPR[int(m[2])]
                require(
                    m[1] not in self.registers and reg not in self.registers.values(),
                    "repeated register allocation",
                    node,
                )
                self.registers[m[1]] = reg
            else:
                raise Diagnostic("unsupported pragma")

    def top(self, decl):
        if isinstance(decl.type, A.Enum):
            nxt = 0
            for k in decl.type.values.enumerators:
                if k.value is not None:
                    nxt = self.const(k.value).value
                require(isinstance(nxt, int) and INT.convert(nxt) == nxt, "invalid enumerator", k)
                self.consts[k.name] = Constant(INT, nxt)
                nxt += 1
            return
        name = decl.name
        name_of(name)
        if isinstance(decl.type, A.ArrayDecl):
            require("extern" in decl.storage and not decl.init, "only external arrays", decl)
            self.arrays[name] = self.types.get(decl.type.type)
            return
        ty = self.types.get(decl)
        if ty.function:
            self.functions[name] = decl
            return
        require(ty.size in (1, 2, 4), "unsupported object type", decl)
        self.objects[name] = ty
        if name in self.registers:
            require(
                not decl.init and ty.size == 4 and not ty.const and not ty.volatile,
                "bound registers are uninitialized machine words",
                decl,
            )
        elif decl.init is not None:
            require(ty.const and not ty.volatile, "only read-only storage can be defined", decl)
            require(name not in self.static, "duplicate storage definition", decl)
            value = self.const(decl.init).cast(ty).value
            public = "static" not in decl.storage
            storage = name_of(name) if public else self.fresh()
            self.static[name] = (Object(storage, ty.size, value), public)
        else:
            require("extern" in decl.storage, "missing initialization", decl)

    def const(self, node):
        c = self.fold(node)
        require(c is not None, "expected a constant expression", node)
        return c

    def fold(self, node):
        if isinstance(node, A.Constant):
            n, ty = parse_integer(node.value)
            return Constant(ty, n)
        if isinstance(node, A.ID):
            if node.name in self.arrays:
                return Constant(self.arrays[node.name].pointer(), Ref(name_of(node.name)))
            if node.name in self.functions:
                return Constant(
                    self.types.get(self.functions[node.name]).pointer(), Ref(name_of(node.name))
                )
            return self.consts.get(node.name)
        if isinstance(node, A.Cast):
            x = self.fold(node.expr)
            return x.cast(self.types.get(node.to_type)) if x else None
        if isinstance(node, A.UnaryOp):
            if node.op == "sizeof" and isinstance(node.expr, A.Typename):
                return Constant(INT, self.types.get(node.expr).size)
            if node.op == "&" and isinstance(node.expr, A.ID):
                n = node.expr.name
                if n in self.functions:
                    return self.fold(node.expr)
                if n in self.objects and n not in self.registers:
                    sym = self.static[n][0].name if n in self.static else name_of(n)
                    return Constant(self.objects[n].pointer(), Ref(sym))
                return None
            if node.op not in ("+", "-", "~", "!"):
                return None
            x = self.fold(node.expr)
            if x is None:
                return None
            if node.op == "!":
                return Constant(INT, int(not x.value))
            ty = x.ty.promoted()
            return Constant(ty, ty.convert({"+": x.value, "-": -x.value, "~": ~x.value}[node.op]))
        if isinstance(node, A.BinaryOp):
            x = self.fold(node.left)
            if not x:
                return None
            if node.op == "&&" and not x.value or node.op == "||" and x.value:
                return Constant(INT, int(bool(x.value)))
            y = self.fold(node.right)
            return const_bin(node.op, x, y) if y else None
        if isinstance(node, A.TernaryOp):
            c = self.fold(node.cond)
            if c:
                return self.fold(node.iftrue if c.value else node.iffalse)
        return None

    def translate(self):
        from .lower import Function

        out = ["\t.text"]
        for f in self.tree.ext:
            if isinstance(f, A.FuncDef):
                out.append(Function(self, f).generate())
        require(self.entries == self.exported, "missing alternate entry label")
        for obj, public in self.static.values():
            if public:
                out.append(f"\t.global {obj.name}")
            if obj.width > 1:
                out.append(Align(obj.width.bit_length() - 1, None).text())
            out.extend([f"\t.type {obj.name}, @object", obj.text(), f"\t.size {obj.name}, {obj.width}"])
        return "\n".join(out) + "\n"
