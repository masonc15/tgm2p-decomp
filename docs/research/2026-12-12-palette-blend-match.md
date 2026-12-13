# Palette blending at 0x2ac4c

The blend and copy task setter now link as one 884-byte C unit.
The 786-byte blend uses the original 76-byte frame. Its neighbor starts
at 0x2af5e. The setter-only fixture still passes its own proof and fails
when asked to match the entire interval.

## Recomputing the row

Each palette contains 16 packed colors. The local buffer also exposes 32
halfwords for the upload. Using the same palette layout as the adjacent
copy functions, (SPALS + pal)[i].c[j] expresses the base and the current
row separately. This leaves the scaled palette offset at SP+8. SHC
recomputes the row from the short counter at SP+0, adds 0x24040000 and
executes the original 42-byte upload loop. The earlier explicit destination
pointer became a separate outer induction variable.

## Register allocation

The first argument packs the weight, count and palette number. Extracting
the latter two as unsigned bytes keeps the count in r5 through the first
test and spills the extended count to SP+4. Computing 64 minus the weight
at each channel lets SHC hoist the common expression into r8. Assigning
the source words in the red expressions preserves them for green and blue.

A diagnostic control differed in just 18 bytes, all in the first green
calculation. Both input bytes tied in the allocator. Replaying the sort
of the 64 logical values predicted that declaring the first source argument
and the palette count as register together would exchange only those two
channel registers. The prediction used a priority increase of 65,536.
The diagnostic compiler measured 65,535, which gave the same allocation.
The conflict graph was identical and all predicted physical assignments
held. Dropping either declaration alone changes 36 bytes.

The production path uses only the ordinary compiler and linker. The tests
reject changes to either declaration, every channel mask, the destination
base and both source strides. The complete linked SHA-256 is
e170af49459860770d200df9d69a71f6e484a98ce3a93c3fd21b2c9d8241fc45.
