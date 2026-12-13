"""Integer and pointer types for big-endian, ILP32, freestanding C."""

import re
from dataclasses import dataclass, replace

from pycparser import c_ast as A


class Diagnostic(ValueError):
    pass


def require(condition, msg, node=None):
    if not condition:
        where = getattr(node, "coord", None)
        raise Diagnostic(f"{where}: {msg}" if where else msg)


def unsigned(x, bits=32):
    return x & ((1 << bits) - 1)


def signed(x, bits=32):
    top = 1 << (bits - 1)
    return (x & (top - 1)) - (x & top)


@dataclass(frozen=True)
class CType:
    size: int
    signed: bool = False
    to: "CType | None" = None
    const: bool = False
    volatile: bool = False
    function: bool = False

    def qualified(self, quals):
        require(not set(quals) - {"const", "volatile", "restrict"}, "unsupported qualifier")
        return replace(
            self, const=self.const or "const" in quals, volatile=self.volatile or "volatile" in quals
        )

    def base(self):
        return replace(self, const=False, volatile=False)

    def pointer(self):
        return CType(4, to=self)

    @property
    def integer(self):
        return self.to is None and self.size > 0

    def promoted(self):
        require(self.integer, "integer expression required")
        return INT if self.size < 4 else self.base()

    def convert(self, n):
        require(self.size > 0, "cannot convert to void")
        return (signed if self.signed else unsigned)(n, self.size * 8)


VOID = CType(0)
INT = CType(4, True)
UINT = CType(4)
LLONG = CType(8, True)
ULLONG = CType(8)


def usual(left, right):
    a, b = left.promoted(), right.promoted()
    if a.size != b.size:
        return a if a.size > b.size else b
    return CType(a.size, a.signed and b.signed)


def parse_integer(text):
    m = re.fullmatch(r"(0[xX][0-9a-fA-F]+|0[0-7]*|[1-9][0-9]*)([uUlL]*)", text)
    require(m, f"unsupported literal {text}")
    digits, suffix = m.groups()
    suffix = suffix.lower()
    require(suffix in ("", "u", "ul", "lu", "l", "ll", "ull", "llu"), "bad suffix")
    radix = 16 if digits.lower().startswith("0x") else 8 if digits.startswith("0") else 10
    val = int(digits, radix)
    for width in [8] if "ll" in suffix else [4, 8]:
        if "u" not in suffix and val < (1 << (width * 8 - 1)):
            return val, CType(width, True)
        if ("u" in suffix or radix != 10) and val < (1 << (width * 8)):
            return val, CType(width)
    raise Diagnostic("integer literal out of range")


class Types:
    def __init__(self):
        self.names = {}

    def get(self, node):
        if isinstance(node, (A.Typename, A.Decl, A.Typedef)):
            return self.get(node.type)
        if isinstance(node, A.PtrDecl):
            return self.get(node.type).pointer().qualified(node.quals)
        if isinstance(node, A.TypeDecl):
            return self.get(node.type).qualified(node.quals)
        if isinstance(node, A.FuncDecl):
            return CType(0, to=self.get(node.type), function=True)
        if isinstance(node, A.Enum):
            return INT
        require(isinstance(node, A.IdentifierType), "unsupported type", node)
        n = node.names
        if len(n) == 1:
            if n[0] in self.names:
                return self.names[n[0]]
            if n[0] == "void":
                return VOID
        require(
            all(k in ("char", "short", "int", "long", "signed", "unsigned") for k in n)
            and all(n.count(k) <= (2 if k == "long" else 1) for k in n)
            and not ("signed" in n and "unsigned" in n)
            and not ("char" in n and any(k in n for k in ("short", "int", "long")))
            and not ("short" in n and "long" in n),
            "unsupported integer type",
            node,
        )
        w = 1 if "char" in n else 2 if "short" in n else 8 if n.count("long") == 2 else 4
        return CType(w, "unsigned" not in n)


@dataclass(frozen=True)
class Ref:
    """An address, resolved by the assembler or by the linker."""

    name: str
    offset: int = 0

    def plus(self, n):
        return replace(self, offset=self.offset + n)

    def __str__(self):
        return self.name + (f"{self.offset:+}" if self.offset else "")


@dataclass(frozen=True)
class Constant:
    ty: CType
    value: int | Ref

    def cast(self, ty):
        if isinstance(self.value, Ref):
            require(ty.size == 4, "address must be 32 bits wide")
            return Constant(ty, self.value)
        return Constant(ty, ty.convert(self.value))


def const_bin(op, lhs, rhs):
    a, b = lhs.value, rhs.value
    if lhs.ty.to and rhs.ty.integer and op in ("+", "-"):
        require(isinstance(b, int) and lhs.ty.to.size, "invalid pointer offset")
        off = b * lhs.ty.to.size * (1 if op == "+" else -1)
        return Constant(lhs.ty, a.plus(off) if isinstance(a, Ref) else unsigned(a + off))
    require(isinstance(a, int) and isinstance(b, int), "unsupported address arithmetic")
    if op in ("<<", ">>"):
        ty = lhs.ty.promoted()
        require(0 <= b < ty.size * 8, "out of range shift")
        return Constant(ty, ty.convert(a << b if op == "<<" else a >> b))
    ty = usual(lhs.ty, rhs.ty)
    a, b = ty.convert(a), ty.convert(b)
    if op in ("==", "!=", "<", "<=", ">", ">=", "&&", "||"):
        predicates = {
            "==": a == b,
            "!=": a != b,
            ">": a > b,
            ">=": a >= b,
            "<": a < b,
            "<=": a <= b,
            "&&": a and b,
            "||": a or b,
        }
        return Constant(INT, int(bool(predicates[op])))
    if op in ("/", "%"):
        require(b, "constant division by zero")
        q = abs(a) // abs(b)
        if (a < 0) != (b < 0):
            q = -q
        value = q if op == "/" else a - q * b
    else:
        ops = {"+": a + b, "-": a - b, "*": a * b, "&": a & b, "|": a | b, "^": a ^ b}
        require(op in ops, "unsupported constant operator")
        value = ops[op]
    return Constant(ty, ty.convert(value))
