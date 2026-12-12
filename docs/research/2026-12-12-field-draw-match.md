# Direct field drawing at 0x163fc

The direct renderer covers 1,340 bytes up to 0x16938. The queued renderer
that follows is compiler context. Nine instructions in the direct renderer
read eight words or longwords in that context. Those loads remain checked
against the original ROM on every build.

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
