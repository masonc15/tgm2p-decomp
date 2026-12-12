# VS round decision at 0x8c96

The judge contributes 998 new bytes. The six functions from 0x8b20 through
0x917f now compile together as one ordinary 1,632-byte C unit. Its SHA-256
is a5fd9f61ded159f1cfaea9149f8e7f6cb89c606d13e359737ab11d522bc966dd.
The earlier 0x907c and 0x9098 context files remain available to the existing
range tests. Neither is a link input.

## Evidence

The original code saves the other player's byte offset at SP+8. It computes
the current player's offset separately in the two judgement branches and
at the next-round write. Only the first level read uses an inline helper.
A direct read on timeout keeps both address constants live until the
second level has been read. Using the helper there as well changes the
first register at 0x8dd4. Keeping the two win tests nested in the positive
round-result branch preserves the mask already in R3. The ten score copies
belong in the other arm of the tie-break check.

The short return local stays in R9 until the signed extension into R0.
Three inactive assignments control SHC's ranking of that local, the saved
level and the second win result. None emits a load or store. Checking all
eight subsets left only the complete set byte-exact. SHC also emits the
timer comparison with ten directly before the decrement.

The score layout is the same one used by startup at 0x780. The second
word of section zero lies at 0x06065650 + 0x48, with eight bytes per
section. The loop saves its low twenty bits into the array at 0x06065750.
The shared pool holds the destination, mask and source at 0x90c4,
0x90c8 and 0x90cc respectively. Changing the mask to 0xffffe changes
exactly the byte at 0x90cb, beyond the end of the judge itself. The
full-unit test covers that pool in addition to both adjacent routines.

The earlier 374-byte prefix, the initial two functions and the reviewed
tail to f_20250 are still checked independently. The build uses the
unchanged SHC 5.0 release 32 with -macsave=1 -optimize=1 -speed.
