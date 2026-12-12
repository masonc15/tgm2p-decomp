# VS match controller at 0x9180

The 1,080 bytes from 0x9180 through 0x95b7 match the original program.
The controller now shares the existing helper source beginning at 0x85d8.
The ordinary SHC 5.0 release 32 object reproduces the first 4,308 bytes
through 0x96ab, including the two already retained helper ranges.
The music picker at 0x96ac remains excluded. The range check resolves all
nine later literal reads from the controller, including both uses of
0x9630. The retained bytes have SHA-256
4b0f69727b390249769fb721b386db8cf0f92c5115aa23060132fbe62231646f.

## Source and compiler evidence

The caller consumes an int. The result local is a signed short in R10.
The loop ends on a nonzero result. The time update and the first switch
share an expression so SHC extends the short independently at 0x9554
and again after cleanup at 0x959a. The last branch at 0x959e really
targets the next instruction. Case 2 and the default share that return.
Caching a promoted copy across both switches would change the frame
or reuse the extended value. The four stack slots hold the two field
pointers, the frame count and the blink state.

The current-task pointer at 0x06064750 and match state at 0x06064884
use the original RAM addresses. These are the same locations accessed
by name in the earlier helpers. The compiler ranks the poll address
in R11 and the state address in R12. The selected field pointer stays
in R4 across the shift. The byte counter member keeps the call to
0x907c at 0x948c out of line.

The branch at 0x9496 skips the entire reset when bit 1 is set. The
alternative tests bit 2 and then the two fields. Expressing the active
case first gives the original MOV #4,R3 and TST R3,R4. Inverting the
first test and nesting the second produces R1 in place of R3. No
additional flag test or state change is needed.

## Regression checks

The controller test fixes the extent, full compiled context digest,
retained symbol and nine literal dependencies. Independent mutations
alter the task pointer, timeout, sound argument and final comparison.
Changing the timing input also exercises the check on the literal at
0x9610 outside the retained range. The two pre-existing helper tests
still exercise their own ranges and shared pools.
