# sh2cc 1.3.0

This project includes a small freestanding C compiler for big-endian SH-2.
It is a new implementation developed during reconstruction. Its scheduling,
register allocation and literal placement are informed by the target. The
gameplay translation units use the unmodified Hitachi compiler with
[one shared inline C helper](research/2026-12-13-fixed.md) compiled by sh2cc.
[Boot qualification](research/2026-12-13-boot.md) covers the first use.

## Reproduce the compiler checks

Use the project's Python 3.12 environment and GNU sh-elf binutils.
The existing build also requires the original game EPROMs and SHC.

```sh
. tools/env.sh
"$PY" -m pip install --no-deps --only-binary=:all: --require-hashes -r tools/sh2cc/requirements.txt
make split check report
"$PY" -m unittest discover -s tools -p 'test_sh2cc.py' -v
"$PY" -m unittest discover -s tools -p 'test_runtime.py' -v
"$PY" -m unittest discover -s tools -p 'test_fixed.py' -v
```

The driver checks the SHA-256 of the compiler manifest and the exact Python
module set and hashes for both the compiler and pycparser 3.0 on each build.
The build always recompiles these units. After removing the build header, it
passes C on standard input to a new Python process running in a temporary
directory containing only the verified modules. Python's isolated mode
ignores user packages and environment overrides. The driver sends the
resulting text directly to GNU as for standalone objects. In the inline
case Hitachi's assembler reads compiler-generated include files. Neither
path edits the assembler output.

The compiler has no reference input, disassembler, split map or linker script.
It never receives the desired size, file path, target bytes or comparison
results. Source names appear as C identifiers. Renaming tests cover internal
and external names. The test suite executes separate programs, including
modified operators, branches, byte sums, rotations, word counts and volatile
stores at different load addresses. It also checks module and manifest drift,
rejected inputs, boot mutations, entries, relocations and raw linked bytes.

## Language and ABI

The parser and typed trees support a subset of preprocessed integer C.
The data model is ILP32 with signed plain char, wrapping integer arithmetic
and addressable hardware including the low ROM at zero. It supports
qualifiers, pointers, external arrays, register locals, enums, static
read-only storage, branches, loops and ordinary integer returns. It does
not implement the whole C language. Stack parameters, register spills,
floating point, structures, general function calls, and arbitrary inline
assembler are outside the subset. Unsupported features should produce a
diagnostic. Use the stock compiler for ordinary game units.

* `frontend.py` builds the translation unit from pycparser declarations.
  `typesys.py` implements integer widths, promotions and constant evaluation.
* `lower.py` maps lexical lifetimes to registers and constructs control flow.
  `expressions.py` selects loads, stores, ALU operations and predicates.
  `target.py` manages registers, instructions and pending literal objects.
  GNU as resolves local labels, branches and PC-relative loads.
* The ordinary leaf ABI takes up to four arguments in R4 through R7, returns
  in R0 and preserves R8 through R15. The compiler reuses registers when a
  scope closes. A read-only file object keeps storage even if no code reads
  it. Lexically local static constants join the literal pool of their uses.
* A `#pragma sh2cc startup(...)` entry is frameless and must never return.
  It can initialize SP, transfer to another startup entry or invoke a
  nullary subroutine. A label declared with `entry(...)` exports an alternate
  entry into such a function. A function declared with `interrupt(...)`
  saves the registers it uses and returns through the exception frame.
  `global_register(name=Rn)` reserves a machine register as C storage for
  an incoming value. These declarations do not supply executable text.
* The CPU intrinsics access SR, GBR, VBR and SP or request a single wait
  instruction. The backend provides no instruction-string operand.
  `--reserve` removes registers from allocation, `--clear-xor` chooses
  self-XOR for zero, and `--save-pair` includes R0 and R1 in the interrupt
  save set. The command line and pragmas are checked independently.

* The private leaf ABI (`--regparm`) places the first arguments in R0
  through R3, returns through R0 and preserves R2 through R15.
  `leaf.py` schedules the stack saves needed along each return path.
  `division.py` handles integer quotient and remainder operations.
  Signed widening of a machine word followed by division and conversion
  to a machine word is supported when both operands fit in signed words.
  See the [arithmetic checks](research/2026-12-13-runtime-division.md).

* Variable shifts normally use a counted loop. `--table-shifts` selects
  a table for a single shift returned from a private leaf when the value
  and count arrive in R0 and R1. The compiler recognizes optional guards
  on negative and large counts. It derives signed byte displacements from
  labels on the shift chains. `--share-right` lets signed right shifts
  transfer to the logical implementation for nonnegative words. Link one
  logical provider translation unit per temporary register convention.
  Multiple logical functions in that file share one exported dispatch.
* `--unroll N` selects groups of 1 through 16 transfers for a terminal
  forward copy loop. Each load precedes the matching store. The loop
  still tests the end pointer after each element, including short tails.
  [Copy and shift checks](research/2026-12-13-runtime-shifts.md) include
  overlapping ranges and unrelated programs.
* Static inline leaves in `src/inline/` take up to four 32-bit integers
  in the ordinary ABI. An external call is unnecessary. The driver emits
  each leaf separately and gives SHC a temporary `inline_asm` declaration
  with an include directive. This mechanism is reserved for compiler
  output. The maintained C headers contain only C.
* A terminal expression can form a 64-bit integer product and extract a
  word at a constant bit position. Both operands must be 32-bit integers
  of the same signedness. Cast one operand to `long long` or
  `unsigned long long` before multiplication to request widening.

## Changes

### 1.3.0 · 2026-12-13

Add variable shifts, shared dispatch and forward copy loop unrolling.
Link adjacent whole C objects with their native alignment. Let mod builds
override each group member and shared inline header independently, and
record the defining file for each function. The original 1,638 runtime
bytes now all have verified source.

### 1.2.0 · 2026-12-13

Add widening multiplication, extraction of product bits and inline headers.
Use one C function for all 49 live fixed-point multiplies. Include a
standalone GCC comparison and header edit tests.

### 1.1.0 · 2026-12-13

Add signed and unsigned integer division, remainder, a register-argument ABI,
path-specific saves and delayed returns. Add independent arithmetic and
runtime accounting checks. The original boot bytes remain unchanged.

### 1.0.0 · 2026-12-13

Initial pinned compiler, driver, standalone tests and boot integration.
The ROM link checks definitions against the external address map. Cold
replays also compare objdiff's matched and complete byte counts against
the independently parsed splits.
