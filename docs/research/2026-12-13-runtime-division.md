# Private ABI arithmetic in C

The interval `[0x30d40, 0x3106c)` covers five compiler support entries.
The C source is [runtime_division.c](../../src/runtime_division.c).
It contains ordinary division and remainder expressions, a zero check and
a status write. Signed 32-bit division widens the numerator before computing
the quotient or remainder, so the most negative integer divided by −1
has a defined low word. Word arguments take their values from the low 16
bits. The error write uses the full 32-bit object at 0x060b19b0.

This is a reconstruction using the project-developed [sh2cc](../SH2CC.md)
1.1.0 compiler. SHC v5.0r32 calls these helpers when compiling such C.
Its original calling convention places the divisor in R0, the numerator
in R1 and the result in R0. Every return preserves R2 through R15.

## How the compiler handles division

The backend implements binary division on the SH-2 integer unit. See the
[Renesas software manual, DIV0S through DIV1](https://www.renesas.com/en/document/mas/sh-1sh-2sh-dsp-software-manual#page=175).
Operand types determine whether the numerator and partial remainder fit in
one register. Each DIV1 consumes a bit. A full-width operation passes the
next numerator bit via T. The result operation determines whether to
extract the quotient or correct the residual for the sign of the dividend.
The allocator and scheduler handle independent returns, register saves
and load delays. The same arithmetic works under both argument conventions.

The compiler was developed with the target scheduling visible. It does
not read the ROM, select code by helper name, call the original helpers
or use encoded instruction data. The ordinary-ABI arithmetic tests ran
before the first comparison with the runtime block. The first comparison
matched all 812 bytes. Qualification then caught a missing constant-zero
diagnostic and excessive temporary lifetimes in a compound expression.
The fixes preserved the complete arithmetic object.

## Independent checks

```sh
. tools/env.sh
make split check report
"$PY" -m unittest discover -s tools -p 'test_runtime.py' -v
"$PY" tools/check_runtime.py --cc clang --cc gcc-16
```

Each host compiler builds the same C source independently. The oracle
also computes results with unbounded Python integers, truncating toward
zero. It executes the verified linked program through the SH-2 interpreter.
A default run covers 16,761 cases per entry, including zero divisors,
signed limits, narrow inputs with unrelated upper bits and random pairs.

| ROM entry | C function | Size |
|---|---|---:|
| 0x30d40 | `_divls` | 180 |
| 0x30df4 | `_divlu` | 168 |
| 0x30e9c | `_divws` | 80 |
| 0x30eec | `_modls` | 200 |
| 0x30fb4 | `_modlu` | 184 |

All 83,805 cases agreed, including error state and register preservation.
Execution reached all 382 instruction halfwords. Five pools with natural
alignment occupy the remaining 48 bytes. The unlinked object contains
exactly five DIR32 relocations against the error variable. The full linked
range has SHA-256
`efe5474f29c55318f9388a347817f4cf31122a9368802a27da326cc66e01b00b`.

The independent [runtime verifier](../../tools/runtime_proof.py) locks the
two original intervals, source, unlinked section contents, function offsets,
relocations, final symbol bindings and linked bytes. The tests include
mutations to the operation, failure condition, status value and destination,
renaming controls, unrelated expressions, reversed argument order, multiple
register allocations, and rejection of any unverified split.
