# Piece drawing at 0x15fae

The preview palette selector and piece drawer now form a complete 1,260-byte
C unit from 0x15f10 up to 0x163fc. The first 158 bytes were already matched.
The 1,102 added bytes cover the active piece, preview and drop shadow.
The later routines at 0x163fc and 0x16938 remain separate.

## Recovering the frame

The earlier context kept the piece type, color adjustment, y displacement
and cell step in separate variables. Those extra lifetimes interfered with
the saved registers and put the scaled rotation and rotation byte in
different stack slots. Reusing the piece, color and y coordinates across
the three paths avoids that overlap. The signed return type of f_3f92
also preserves the sign extension in the drop calculation.

The matched effect at f_183a0 uses the same palettes and 4 by 4 cell table.
Its separate palette lookups, row pointer and order of increments recover
the original unrolled loop, including the delay slots. SHC now uses a
28-byte frame and reuses offset 20 for both the rotation and its scaled
offset. At this point every instruction had the right operation, with 92
bytes of register differences.

## Register choices

A model of the compiler's allocation order reproduced 51 assignments and
seven stack slots for that intermediate source. Three extra references
to the color variable were predicted to place it in r12 without spilling
the preview selector. One marked, unreachable assignment supplies these
references. It has no runtime effect. Removing it changes 80 bytes in the
final source.

Widening the state byte before selecting the preview piece puts the state
in r4 and the mode in r5. Replacing the remaining conditional expression
with two assignments exchanges the scratch registers for the mask and
global address. This fixes the final six bytes.

## Reproduction

Run the normal split, check and report targets with the pinned compiler.
With PREFIX_COMPILE_TESTS=1 the original prefix test still checks all 13
literal dependencies. The additional test compares the complete context
hash and all 1,102 bytes of the second function. Negative controls change
the state test, change a palette index and remove the allocation hint.
