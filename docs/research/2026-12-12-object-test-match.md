# Matching the object test at 0xa608

The object test completes the [settings translation unit](2026-11-18-settings-unit-match.md).
The new range covers 1,748 bytes from 0xa608 up to 0xacdc. The functions on
both sides keep their existing splits.

## What changed

The previous C already placed all the calls, branches and data at the right
addresses. Of 31 differing bytes, 20 came from stack locations for the two
current inputs, their history and the count temporary. The remaining 11
came from a permutation of r4, r5 and r6 in the two brightness writes.

The compiler ranks competing values before assigning registers. It then
sorts the stack slots by access frequency. Equal frequencies preserve the
reverse order in which these slots were allocated. This explains why a
seemingly unrelated input reference could change both the key comparisons
and the final sprite stores.

A model of the original C reproduced all 94 allocation decisions and the
final order of all 27 stack slots, including the address-taken selection.
It predicted that an extra use of the mask 0x80, the existing coordinate
275 and a common constant spanning the last wait could resolve both ties.
The two marked, unreachable C blocks do this. They refine the earlier
inert use of the wait variable. They emit no statements and make no live
writes. They describe a reproducible compiler choice, with no claim that
these hints appeared in the original source.

## Verification

The ordinary range proof compiles the complete unit with SHC 5.0r32 and
the existing flags. The compile regression test compares the SHA-256 of
all 19,268 context bytes against 0x9c0c through 0xe74f and checks the
2,402 bytes of read-only data at 0x603290c against the ROM copy at
0x330ac. It also checks the single exported function in the kept object.
Changing the exit value from 125 to 124 breaks the byte at 0xacbf.
Changing a single letter in the object number label fails the data proof.

    . tools/env.sh
    make split check report
    PREFIX_COMPILE_TESTS=1 "$PY" -m unittest discover -s tools -p test_c_prefix.py
    cmp build/prog.bin build/tgm2p.bin

The new range has SHA-256
6c8b0a57170810afd783d7150af84b58ea00894b50c8b0897ed58ad5aed113b4.
