# Reading the first board slot at 0x262cc

The 182 bytes at 0x26264–0x2631a complete the 3,456-byte board object.
All 15 entries from 0x255dc through 0x2631a now compile together with
SHC 5.0r32 using the original flags. This includes the previously separate
[board update](2026-10-03-board-compiler-breakthrough.md) at 0x259ea.

## A discarded read with a specific schedule

After choosing the animation ID, the ROM recomputes the board address
from the saved index, stride 0xe50 and base 0x060ad6a0. It adds 24 in
R3 and reads a signed word at 0x262cc. The load has no consumer. At
0x262d0 R3 receives the animation list pointer from the stack.

SHC [removes an ordinary unused load](2026-10-03-shc-dead-read.md).
A direct volatile load survives, but its [scheduling barrier](2026-10-03-shc-read-scheduling.md)
moves the second multiply past the load. The original multiply at
0x262c4 and its result at 0x262ce straddle that load.

The matching source uses a pointer to a const volatile board. Taking the
address of the first slot and dereferencing it into an unused short
preserves the one observed read. No dormant store is needed. In a
read-only SHCGEN trace the direct control and the address form both
select R3 at 0x40654d. The address form emits a memory operand with
flags 0x08 where the direct control emits 0x88. The three stage outputs
agree with uninstrumented SHCGEN in each case. Assigning the list cursor
before clearing the duration then restores the order at 0x262d8.

The address in the ROM identifies the first slot. In this expression
SHC also emitted the same address for other constant subscripts on a
discarded result. Changing the member to the array at offset 56 changes
the immediate at 0x262bf. The source expresses the observed read and
does not establish the spelling used by the original authors.

## Reproduction

Run `make split check report` with the verified ROMs and pinned tools.
The full linked range has SHA-256
`1adabfc85758c5e0e91c508a502a21105866e5bb483c382840b44498559e4df2`.
The new 182 bytes have SHA-256
`f2856e10e6c8df32c8da83e4b761ddc37e84d579701a9cf070296be31489768e`.

With `PREFIX_COMPILE_TESTS=1` the board tests recompile the whole
object, check the previous ranges and their shared literals, and verify
all five pool loads in the new routine. They retain the earlier eight-entry
update proof using the original prefix of the unified file. Mutations
delete the read, change the access form or board member, move the cursor,
change the duration factor and split the update assignment.
