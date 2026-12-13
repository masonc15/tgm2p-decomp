# Title screen at 0x152d4

The title loop adds 1,216 bytes to the original 1,798-byte rank range.
All nine entries in the compilation at 0x149b4 have their original
addresses. The first 3,552 bytes match through the end of the title loop.
Only 0x14bce through 0x15794 is retained here. Two earlier objects cover
the first 538 bytes and the following demo stays outside the range.

## Initial values and stack reuse

The [staged context study](2026-10-17-staged-rank-context.md) identified
the 36-byte frame, the completion flag at SP + 32 and the short life of
the setup palette pointer. The short exit counter also kept the same zero
live inside the main loop. Use int for both waits and compare their signed
low words as in the neighboring screens. The initialization zero now stays
in R14 until the animation starts. R14 then holds one.

Assign the palette pointer inside the upload call. The following call
reads it from the stack. The second player pointer reuses that slot after
setup. Direct array indexing lets SHC generate the repeated pointer stores
at 0x15476 without manual copies. Use the same palette address at setup
and at each blink to keep the two button pointers at SP + 24 and SP + 28.

## Animation and transitions

The animation advances by two 12-byte records at a time. The earlier
screen still steps by one. Each player writes two mode words in the same
record at offsets 10 and 12. The second player's guard rejects either
active flag before the credit call. The transition compares a single
unsigned snapshot of the frame counter to the previous maximum.

The existing CFG and relocation check on the tail at 0x14cf4 still
resolves f_12fa8. Native compiler tests pin the longer range and reject
changes to timer, palette, frame mask, stride, blink period, maximum
comparison and return value.
