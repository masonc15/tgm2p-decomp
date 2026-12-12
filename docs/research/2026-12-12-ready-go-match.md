# READY and GO at 0x7c08

The 816 bytes from 0x7c08 up to 0x7f38 build as a single C function
including its literal pool. The function draws the two announcements,
updates the upcoming piece and reads the player's initial rotation input.

## Scheduling the prologue

The [original instruction queue analysis](2026-10-04-announcer-scheduler-queue.md)
showed why the pointer to the global flags loaded after the stack adjustment.
The save of r9 took the memory slot that the load needed. There is a second
way to obtain the original order in that queue. Move the address request
after the load of the constant 10 in its input sequence. The scheduler
can then pair the two before it considers the next save.

Assigning the pointer in the first mode test, after saving the player ID,
gives that order with the ordinary compiler. A separate assignment changes
nine bytes beginning at 0x7c18. Nesting the mode mask under the menu
condition selects r2 for the call to the input check at 0x7c74.

## Selecting the input and rotating

The [previous allocation study](2026-10-04-announcer-scratch-closure.md)
found that the late input pointer won r4 ahead of the widened index.
Load the key array base, widen the saved byte, then use a constant-false
assignment that references the saved byte twice. This affects allocation
without generating a store. It gives the index r4 and the array base r5,
preserving both input reads. Removing the hint changes nine bytes from
0x7ec4 onward.

The direction branches each take a signed remainder by four before
assigning the local result. SHC shares the remainder call and the final
store. Taking one remainder of a conditional sum changes six bytes,
including the key test in r2 and the remainder helper address in r3.
Changing the reverse increment from three to two changes one byte at
0x7ef1. The real compiler tests check all three rejection addresses
as well as the complete linked interval.
