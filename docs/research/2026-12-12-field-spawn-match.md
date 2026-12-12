# Piece spawn and rising rows

The normal SHC object from `src/field_51f4.c` now fills `0x51f4..0x7004`.
The first 4,060 bytes stay exact. The three new functions contribute 3,636
bytes. The object has 15 native entries and a linked SHA-256 of
`e0eb54c3fb146ccb4153649d5869670530892f8f10d48cc922dcaf4a9ec62381`.

| Entry | Bytes | Work |
| --- | ---: | --- |
| `0x61d0` | 1,196 | Draw the next piece, update history, try initial rotation and check for top-out |
| `0x667c` | 376 | Place the current piece and apply gravity |
| `0x67f4` | 2,064 | Insert and retire queued rows, then advance the field timer |

## Why the functions stay together

Direct calls from the first spawn path reach the existing randomizer and
level helpers. Compiling just through the second spawn appends 48 bytes
of constants and moves 19 references. The original compiler placed those
constants across the following function boundary.

The two history counters start in index then count order. The input table
uses the same two-by-two layout as `src/input_2d2bc.c`. Separate accesses
to the fixed-point positions produce SHC's own short-lived stack values
at the collision checks. Copying the pointer into a named local changes
those spills. Updating the rotation count in each arm keeps both signed
remainder calls. The matching Y coordinates retain the peer-mode test.

The conditional blocks guarded by constant zero control scheduling.
SHC sees their uses before removing the blocks. They emit no extra
operations. In particular the cell array base and the column index
exchange homes on the second unrolled copy without the timer references.
With the references the compiler also chooses R10 for the byte-extended
queue offset and R12 for the signed one.

## Reproduction

Run on the configured build host.

```sh
. tools/env.sh
make split check report
make status
PREFIX_COMPILE_TESTS=1 PYTHONPATH=tools "$PY" -m unittest -v test_field_spawn
```

The test links a fresh complete object at its RAM address and compares
every byte and each function address. Changing the draw limit, writing the
collision condition as an implicit truth test, and changing the cell timer
first diverge at `0x61ea`, `0x66bc`, and `0x6951` respectively. The ordinary
object uses the existing linker path. No prefix or exception is needed.
