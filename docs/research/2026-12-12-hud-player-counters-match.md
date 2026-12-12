# Player counters at 0x10788

The 442 bytes through 0x10941 match. The full HUD translation unit now
matches all 7,104 bytes with all 25 function entries at their ROM offsets.
The linked range keeps its original boundaries and checks five literal
loads in the following function. The separate nonmatching copy is removed.

The previous source differed at the second player byte load at 0x1082e
and the byte extension at 0x108b4, including the corresponding tests.
An earlier draft fixed the first pair but chose R1 at the extension.
Tracing the unmodified compiler's register choices showed why. After
the mask test, R2 was the last choice and only R3 was marked recent.
R1 won the tie with R0. Two consecutive stores inside a single inactive
block could instead leave R3, R2 and R1 recent. A diagnostic example
produced the correct R0 but displaced an earlier address from R8.

The final form writes through the existing settings pointer in that
inactive block before copying the counter byte. The earlier inactive
addition and settings access preserve R1 for the load and R2 for
the stacked zero. The live paths are unchanged. The compiler discards
all the inactive operations. No extra reads or writes run on the board.

Deleting only the second store changes six bytes starting at 0x108b4.
Deleting only the first changes 27 bytes starting at 0x107cc.
The regression tests reproduce both rejections, check the exported
function and external literals, and compare the full translation unit
digest to the corresponding ROM bytes.
