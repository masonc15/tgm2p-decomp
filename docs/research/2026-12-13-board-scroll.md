# Board scroll update at 0x2657c

The board scroll update and all 20 following routines compile as one
ordinary 4,932-byte object with SHC 5.0r32 and the standard flags
`-macsave=1 -optimize=1 -speed`. The scroll update adds 1,844 bytes.
Its previous functional build override is gone.

## Scroll requests

A negative layer index skips the update. Otherwise w84 selects the
bank. The first two row requests use the visible height of 20 or 28
rows, clamped to 30. The next two requests use the relative layer
position and clear w90. The four stacked row arguments are px, row,
py, x. A large pending movement triggers a full redraw. Smaller
movements write each exposed strip, then keep the signed remainder
modulo 16. The column cutoff uses an arithmetic right shift while its
loop count uses division toward zero. This distinction matters for
negative deltas between tile boundaries.

## Allocation and verification

The two short horizontal coordinates keep the local column in R8
and the scrolled coordinate at SP+4. The original code recomputes the
local coordinate. Later column loops use short conversions before the
one- or two-column adjustment, allowing a shared w56 read but separate
l24 loads. The field pointer initially occupies SP+0, which the first
row's py reuses. The row count occupies SP+12. After the conversion to
pixels its old slot holds the later py values. This accounts for the
28-byte frame and preserves the original call sites and literal pools.

Three marked inactive statements affect register ranking, the lifetime
of the field pointer and the reload of the pixel height. They emit no
runtime checks or calls. Removing the x use first differs at 0x26585.
Dropping the w6 test first differs at 0x2659e. Removing the inactive
call before the height lookup first differs at 0x26749.

The independent prefix tests compare each of seven consecutive ranges,
all 21 entry offsets and the whole object. Negative cases change the
coordinate order, row height, redraw thresholds, increments, remainders
and allocation choices. The existing strip, redraw, tile, callback and
cache checks still apply.

| Original ROM range, end excluded | Bytes | SHA-256 |
| --- | ---: | --- |
| 0x2657c to 0x26cb0 | 1844 | 9a95df95f737cc3ec25b668a3be5844920120f1bfe42bb777c142cdb9c4dd2a4 |
| 0x2657c to 0x278c0 | 4932 | 7ff7064d27b1e95cdde538e62dabc3de83bfbfa42e38419db11267c5a3750fba |
