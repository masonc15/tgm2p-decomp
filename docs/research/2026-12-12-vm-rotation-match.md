# VM rotation commands at 0xf29a and 0xf3a2

The 264-byte immediate command and 292-byte register command complete
the 972-byte unit from 0xf200 through 0xf5cb. All 23 functions, including
the empty callbacks, and both shared literal pools come from one ordinary
C object. The older partial source remains a fixture for the original
prefix, range and argument tail tests.

## Two different zero tests

The immediate command takes an eight-bit angle from the high half, a
signed frame count from the low half and the current angle from the
object. It checks for a no-op before expanding zero to a full turn.
Declaring the high field before the direction, object and frame count
recovers the entry schedule. Spelling the zero test as a negation instead
of a comparison changes the generated branch expression. With an explicit
comparison the next function would start four bytes early at 0xf39e.

The register command extracts all 16 high bits before testing zero. The
two reads of the same VM register share a load. The short frame count
and the later step occupy the same stack slot. This command sets the
busy bit before checking the expanded target and clears it on early return.

## Task arguments

Both paths bound the absolute distance twice. The upper bound branches
to the packing step. The task takes a short object index as argument
seven, also used for the upper half of the direction word. Taking the
addresses of the two other words on assignment controls their stack
locations. Removing the address expressions individually in the first
command gives the first differences at 0xf371 and 0xf354.

The three constant-false assignments are SHC allocation controls. Removing
the first changes 67 bytes starting at 0xf29a. Removing the second grows
the unit by four bytes and moves the register command to 0xf3a4. Removing
the third changes 41 bytes starting at 0xf3b2. None emits a store.

## Checks

The full-unit test compares the linked bytes, function list, digest and
the two reviewed leaf argument tails. Changing the immediate and register
masks independently changes one byte at 0xf329 and 0xf449 respectively.
Changing each complement from 255 to 254 changes one byte at 0xf431 and
0xf5a3 respectively. These last two literals lie beyond the commands
that consume them.
