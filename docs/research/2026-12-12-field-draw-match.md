# Direct field drawing at 0x163fc

The direct renderer covers 1,340 bytes up to 0x16938. The queued
renderer follows at 0x16938. Nine instructions in the direct renderer read
eight words or longwords from the following pool. The original prefix
test checks these loads independently of the whole-unit comparison.

## Recovering the source

The direct renderer chooses the cell outline using four bits for the empty
neighbors. Its default frame is a single record. Taking its address keeps
the two loads separate, including the literal after the last switch case.
An explicit field width and the grouped column increment keep the right
neighbor calculation in the same order as the compiled game.

The countdown must be decremented in its zero test. Splitting the word
mask from the shifted count and using an unsigned short for the palette
index recover the stack slots and the reload of the countdown. Testing the
neighbors for emptiness directly and leaving the switch early for hidden
cells also recover the scratch registers for the final drawing call. The
marked unreachable assignment affects allocation without executing a store.

The next function needs the alternate wide frame before testing the mode.
It places four shared word literals at their original addresses. The two
functions start at 0x163fc and 0x16938. The word at 0x169c4 is data.

## Validating the outline switch

The original compiler text matched before any change to the checker.
The default control-flow check rejected MOVA at 0x16634, and the existing
13-entry layout did not describe this instruction sequence.

The additional guarded layout starts at 0x16626. It extends the low word
of r5 into r0 and subtracts one. The unsigned comparison against 15 sends
zero and every mask larger than 15 to the default at 0x166c0. The remaining
values index the 30 bytes from 0x16648 up to 0x16666. The signed offsets
are relative to 0x1663c. All 15 cases and the default are distinct local
targets. The normalization and dispatch sequence must be unrelocated
original compiler text. The verifier checks the original table, exclusive
entry chain, delay slot, all destinations and separation of data from code.
The two existing 13-entry layouts keep their bounds and checks.

Run the guarded-switch tests with PREFIX_COMPILE_TESTS=1. Structural
fixtures change the instruction stream and comparison input together.
Controls include entry past normalization, incorrect register and bias,
relocations on the dispatch and final table words, and destinations in
data or outside the function. Real SHC tests also reject a changed final
case displacement and a changed literal supplied by the next function.

## Queued drawing at 0x16938

The second renderer adds 2,084 bytes. The complete 3,424-byte translation
unit now builds as ordinary C. Its text runs through 0x1715b, including
the shared pool and both switch tables. Its SHA-256 is
`0486d25cd85750ca07e5b0acec6fb4efb309585f29124a066af5b7a78608af44`.

This path selects a frame, copies the record into the queue and patches
the position and palette. Two early exits skip hidden cells and expired
timers before the copy. The flush loop puts the batch count in the top
six bits of the first x coordinate and advances by at most 31 records.

The queued renderer uses a short flag tested inside the frame-selection
guard. It initializes the column after computing the starting x and before
masking y. A local copy of the low four cell bits supplies three palette
lookups. These lifetimes preserve the stack slots and scratch registers
while retaining the original literal references in the direct renderer.

Two constant-false statements guide SHC allocation. Neither runs or
contributes code to the ROM. Removing the size assignment changes ten
bytes in the queued renderer. Removing the column-dependent queue advance
changes 70. Each change still matches the direct renderer, which is why
the real compiler test checks the entire linked image as well as the
original prefix proof. A separate control changes the batch size to 30.
