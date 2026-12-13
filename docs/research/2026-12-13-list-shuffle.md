# The 38-entry list at 0x21d94

One ordinary SHC object spans 0x21d94 through 0x2261b. The producer
contributes 2,128 new bytes and its shared pool contributes 34. The
22-byte copy routine at 0x225e4 already counted. The net gain is 2,162
bytes, taking the linked count to 196,730 of 200,698.

## Recovering the frame

The boot table at 0x313fc maps ROM 0x3141c to RAM 0x06030c7c. That
puts the five original group numbers 1 through 5 at ROM 0x35df0.
The next table starts at 0x35df6 and gives 13 row offsets. The first
entry, five groups of 13, 2, 2, 4 and 3, and the remaining 13 entries
fill all 38 slots. Ten pairs of random draws permute the group order.
Equal draws skip just the exchange.

The eight genuine aggregate copies, short positions and consumed
pointers recover the 296-byte stack frame. Accessing the five-byte
order directly lets SHC reuse the base at SP+60 without lifting a
separate member pointer. The five group bases have distinct homes.
The working cursor, order cursor and group index use SP+0, SP+4 and
SP+8. Advancing the output row after the table write reproduces the
schedules in all five cases. Indexing the last table at n + 1 gives
the postincrementing long load for the final 13 entries.

## The last two register choices

A three-element array at offsets 0xa8, 0xaa and 0xac expresses the three
row markers. This changes which occurrence of unsigned zero SHC sees
first in the task setup. The coordinate loop inherits zero in R12 and
starts a separate byte offset at zero in R4. With scalar markers SHC
instead extended the lifetime of the shared zero into the byte offset
initializer and put the counter in R10.

Both inactive statements are allocation controls. Removing the one
before the group loop changes 46 bytes. Removing the earlier reference
to the order array leaves eight differences, all exchanges of R6 and
R7 in the swap. A model of the 68 middle-pass candidates predicted
that raising the order address priority from 8 to 9 would exchange
just the two pointers. The diagnostic pass reproduced the stock register
and intermediate streams for each input. Its final graph showed that
increase and a one-point increase for zero. All 68 physical assignments
agreed with the prediction. The ordinary build uses unchanged SHC 5.0
Release 32 with -macsave=1 -optimize=1 -speed.

## Independent checks

The complete object has SHA-256
`cce7101eacf0d2cf492a17e452e69e1f70b1e4971552fc5c73092356abace147`.
The tests also check the two entries separately. Eleven loads in the
producer and two in the copy account for every byte in 0x225fa..0x2261c,
including the 0x0128 frame cleanup word at 0x22606. The copy retains
its original control-flow and changed-literal tests. Eight producer
mutations check register choice, control flow, row placement and task
coordinates against the first changed ROM byte.
