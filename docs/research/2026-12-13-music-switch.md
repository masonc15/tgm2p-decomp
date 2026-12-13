# The music switch at 0x96ac

The 1,252 bytes at 0x96ac–0x9b90 complete the VS unit at 0x85d8.
All 16 entries now compile together as one ordinary SHC object.

## Player selection

Each player can disable the track, select it from mode bits or choose it
by level. Both level paths clamp the input to 500 before calling 0x966c.
The early invalid exits go straight to their respective joins. The two
routes to track 2 share the assignment for each player. Keeping the
initial mode read in the controlling expression and the later polls
through the fixed flags address preserves the timing of those loads.
The two inactive stores rank constants 1 and 2. Removing either empty
conditional changes three bytes of the corresponding player test.

The picker combines the two requests and applies the override. It reads
the frame counter once when dispatching the fade state. Direct current
and target volume comparisons let SHC keep the volume in R12 and the
counter in the only stack slot. The two sound declarations agree with
the byte parameters in src/sound.c.

## What the breaks change

The previous candidate matched both clamps, the stack frame, all literal
pools and the first 0x364 bytes of the function. The remaining 38 bytes
differed in scratch registers across the three fade states.

Read-only observations of SHCGEN 5.0r32 show a saved register state at
the switch. A direct break sets the flag at 0x461544 via 0x4015db.
At the following case label 0x4253f3 calls 0x42b690 to restore that
state. In particular R3 still holds the frame counter address. Both
unsigned remainder calls select R2. Returning after the first volume
call instead changes the second fade from 0x9b18. Putting the inactive
phase store after the active clear also keeps the last zero in R1.
Both volume calls are tail jumps to 0x0602e72a, through R2 at 0x9b14
and R3 at 0x9b64.

## Verification

Run `make split check report` with the pinned compiler and verified ROMs.
The 5,560 bytes have SHA-256
`c878bef2469bb21cab6c9ab1273c5c74dd9bb3a04e6e632a05d0c3510e7c21f2`.
The picker alone has SHA-256
`7f21ecb17da52bb861c53ad659ea571fe18a95b4bfeea0d13e1b3365e4a630ec`.

The real compiler tests retain the earlier subrange, call, literal and
mutation checks. They also check the linked full context, all entries
and both volume tails. The nonmatching list is now empty. Its default
relink must match the original image with zero changed fixups.
The shiftable tests also replay the previous music replacement against
the verified 4,308-byte prefix in a temporary fixture, checking alignment
and all five original threshold words in its literal island.
