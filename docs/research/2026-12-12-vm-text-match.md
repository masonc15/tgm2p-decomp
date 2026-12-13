# VM text renderer at 0xec0c

The standard SHC 5.0r32 build of src/vm_ec0c.c covers 0xec0c through
0xef04 (exclusive). The renderer contributes 656 new bytes. The remaining
104 bytes still begin at 0xee9c, 0xeeb0, 0xeeb4, 0xeeb8 and 0xeebc.
There is one ordinary C split. The old partial source remains a test
fixture for validating an excluded head and rejecting shifted tails.

The renderer copies the revealed text into three 30-byte rows. Each of
the four letters at the reveal boundary gets its own sprite. Using a
short ID in the inlined brightness setter recovers the store and two
independent loads of each ID. This also allows SHC to share the color
stores in pairs. The final three calls pass the short result directly to
the depth setter. The row pitch during the reveal is 29, while the final
three calls use 62, 34 and 4.

SHC takes the row address using a signed byte offset after multiplying by
30. Indexing the first store through the row array preserves the order of
the two stack loads. The terminators use byte accesses. Reading the
column from the zeroed row and the source index from the column gives the
three counters a common zero register.

One inactive block controls allocation. SHC counts its references before
eliminating the block. They keep the width table and height in R8 and R9
and place the four letter pointers at SP + 20, 28, 24 and 16. Removing
any one of the four statements changes the linked object. These statements
have no runtime effects. They reconstruct the compiler output without
claiming the original source had that block.

The full linked text SHA-256 is
7c14569c8cf823faaca9ab80de5a8ad02bac38802d3a8ea7e6ef23d4fa789254.
With PREFIX_COMPILE_TESTS=1, tools/test_vm_tail.py checks all six entry
points, the 760 linked bytes and the renderer hash. It independently
changes the row pitch, brightness and array access, then removes each
inactive statement and checks the first rejected byte. The existing
five-entry historical tests run separately.
