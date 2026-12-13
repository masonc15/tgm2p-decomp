# Board strip writers at 0x26cb0 and 0x26e18

These functions extend the existing redraw object back 692 bytes. All
20 functions from 0x26cb0 up to 0x278c0 now compile as one 3,088-byte
object under SHC 5.0r32 with -macsave=1 -optimize=1 -speed. The scroll
producer at 0x2657c remains a separate assembly range.

The column writer calls the animation lookup at 0x2722c. It writes two
extra rows above and below the visible rows. Giving the column base and
the masked index separate lifetimes puts the multiplied index in R10.
The row pointer starts at the data following the strip header. Advancing
it first by the row offset and then by the signed, corrected remainder
gives the original load in both formats.

The row writer receives the four stack arguments in the order px, row,
py, x. It clamps the visible width to 14 and includes one tile at each
edge. The first loop copies the destination coordinate before advancing
it. The other advances the original coordinate. The masked row offset,
the separate base pointer and the branch-local source coordinates keep
the 4-byte frame and place the column mask in R4.

Two inactive source statements guide SHC allocation and scheduling.
The unused assignment of 15 moves the mask load before both x loads.
Substituting 14 leaves 14 different bytes beginning at 0x26e6a. The
unused test of dx preserves the wide loop's register choices. Neither
statement adds a runtime check or store.

## Reproduction

The normal build links the whole compiler object. Independent prefix
tests verify both writers separately and together, including the local
call and pools. They compare the full context and all 20 entries, retain
the five later range proofs and reject coordinate, iteration, wrap,
remainder and allocation changes. The optional nonmatching build now
uses a shortened scroll producer with direct calls to the two writers.

| Original ROM range, end excluded | Bytes | SHA-256 |
| --- | ---: | --- |
| 0x26cb0 to 0x26e18 | 360 | 3096bcd2ee62ca6c9cb22338561b9ccda48166b87221389d482a09dadba13ff7 |
| 0x26e18 to 0x26f64 | 332 | 8ab5ec80580a9ea7e6e65b20c9c7f1d42984e25edf398d188ec60ea2bc4ae4c8 |
| 0x26cb0 to 0x26f64 | 692 | 8c4bb428d60cc974a7b3751d790d4ba152632970da44ff79b22b6184c339ec76 |
| 0x26cb0 to 0x278c0 | 3088 | f4cdc36b64532f703e8b7cd9e12e0eca1f92777193bf929b6af7181d349263e1 |
