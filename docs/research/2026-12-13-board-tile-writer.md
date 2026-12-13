# Board tile writer at 0x274c0

SHC emits all 984 bytes from the queue wrapper at 0x27310 to 0x276e8.
The 42-byte wrapper, 390-byte producer and 478-byte writer link together.
The 74-byte callback dispatcher and pool retain the existing independent
dynamic tail proof. Both sources compile the same four bodies. The tests
check the full context in each case, including the previously excluded
writer. The existing partial-source tests keep their inputs as fixtures.

## Reconstructing the inner loop

The low ten bits of each descriptor coordinate form a signed quantity.
A short assignment narrows the result before signed division by 16.
The first descriptor also carries the count in the high six bits of y.
The low nibbles of height and width are inclusive limits. Rows outside
the clip window consume a tile number for every skipped cell.

In the earlier source the row sum was written outside the column loop.
The compiler recognized a constant row offset for that loop and saved
the masked and scaled address in an extra stack slot. Declaring both
coordinates inside the loop lets SHC lift the row sum to r14 and leave
the address calculation inside the successful clipping branch. This
recovers the 32-byte frame. The row computation and the masked offset
now occur on opposite sides of the column test.

## Register choices

The direct field and slot indices let SHC select the short offsets and
retain the two bases across the early return. A separate descriptor
iterator lets the count use r7. Naming the destination cell after
computing its two offsets lets the address reuse r8 as the column
coordinate dies. Adding the row stride in longwords before the column
offset gives the required shift order.

The order of equally profitable register candidates depends on the
priority of the coordinate read. A model of SHC's sort and allocation
reproduced all 34 assignments for the two address forms. It predicted
that a reduction of one to five priority units for the first raw value
would recover the missing column register. Putting the read in the sign
test did so. Moving only the second read back out changes two bytes at
0x27592 and 0x27594. That control has the same sizes and entry points.

The writer reads the mask 0x03ff at 0x276dc and the division helper
address 0x060305c0 at 0x276e0. Its three cross-boundary loads are
checked on every build. The tests also reject changes to the count,
column limit, clip window, tile increment and descriptor step.

The SHA-256 of the four linked functions and their pools is
ddbf5357f63ce0d5d0e80fd151fbd5ac9a15013397dce272fb77d2ecc03f5574.
