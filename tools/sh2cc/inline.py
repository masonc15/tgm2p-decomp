"""Generate the SHC header interface and standalone assembler includes.

Each leaf must use the ordinary ABI and fall straight through with a value
in R0. There is no provision for inserting text supplied as assembly.
"""

from pycparser import c_ast as A

from .frontend import Mode, name_of
from .lower import Function
from .target import Instruction
from .typesys import require


def signature(ty):
    require(ty.integer and ty.size == 4, "inline ABI requires int or unsigned int")
    require(not ty.volatile and not ty.const, "inline ABI needs unqualified integers")
    return "int" if ty.signed else "unsigned int"


def expand(unit):
    require(unit.mode == Mode(), "inline headers require ordinary ABI")
    files = []
    for node in unit.tree.ext:
        require(isinstance(node, A.FuncDef), "expected an inline function", node)
        decl = node.decl
        name_of(decl.name)
        require(
            decl.storage == ["static"] and decl.funcspec == ["inline"], "expected static inline", decl
        )
        fn = Function(unit, node)
        require(decl.type.args is not None, "inline arguments must be declared", decl)
        args = []
        for arg in decl.type.args.params:
            name_of(arg.name or "")
            args.append(signature(unit.types.get(arg)) + " " + arg.name)
        prototype = f"static {signature(fn.ret)} {decl.name}(" + ", ".join(args) + ")"
        fn.parameters()
        body = node.body.block_items or []
        require(
            len(body) == 1 and isinstance(body[0], A.Return), "inline leaf requires one return", node
        )
        fn.stmt(body[0], last=True)
        require(
            not fn.code.pool
            and not fn.code.has_call
            and all(isinstance(op, Instruction) for op in fn.code.ops)
            and all(reg.index < 8 for reg in fn.regs.touched),
            "inline leaf requires straight line code and scratch registers",
            node,
        )
        files.append((decl.name, prototype, "".join(op.text().upper() + "\n" for op in fn.code.ops)))
    require(files, "empty inline header")
    return files
