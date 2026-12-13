# Active piece update at 0x4044

The 1,168-byte frame update completes the 5,484-byte unit at 0x2f68.
All 18 function addresses match. The earlier 4,316 bytes still match
independently, including the shared words between rotation, DAS and gravity.

## Keeping the collision test in the condition

The [predicate study](2026-10-10-piece-predicate-lifetimes.md) identified
one promoted pressed byte used twice inside a logical OR. The original
stores the promotion at SP + 4 and loads it into R0 for the second test.

Keep the collision call on the right side of the same short-circuit
expression. With the call in a separate statement the shared input fits
in R4. With the call in the expression SHC gives it the second stack word.
That change also recovers the three independent R3 addresses for rotation,
row and column. Applying the same rule to the opposite direction restores
its distinct addressing sequence. No extra read of the buttons is needed.

## Debug shortcuts and sonic drop

The [base-first key load](2026-10-10-inline-lifetimes-piece-inputs.md)
also applies to the two 76-byte record writes. FIELD_BYTE retains both
32-bit terms in the address computation. Each access still reads the live
input or updates the addressed byte.

The drop calculation first saves the whole 16.16 return value in R4,
then shifts and sign-extends the high word before subtracting it from
the current row. The constant-false assignment of 20G affects SHC's order
for tied allocations. Removing it changes 40 bytes starting at 0x409e
without moving any function.

## Verification

The compiler tests check the full linked unit, its entry list and digest,
the earlier prefix and the DAS literal at 0x3f0c. They independently reject
changes to the debug record stride, random piece adjustment, turn counter,
second input mask, 20G allocation control, both drop comparisons and high-word shift. The shorter
permuter test still ends at 0x4044 and checks the original 4,316 bytes.
