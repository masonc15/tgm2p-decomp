# Player menu at 0x20be

The 2,348 bytes through 0x29e9 complete the 19-function startup unit
in `src/startup_tail.c`. The regular SHC object now owns 0x1278 through
0x2f3b. The earlier slices remain as regression fixtures for setup,
reset, dispatch, literal provenance and the shiftable source build.
The nonmatching menu and its map entry have been removed.

## Last register exchange

The original implicit test produced the correct result but exchanged R4
and R5 at six bytes. Widening the short before the test got the registers
right and reversed the two instructions. A shared unsigned long holds
0x10000000 for the optional fifth choice. The short peer-state load in
case 30 precedes its last use. A comma expression consumes the mask,
widens the state, then folds both state tests into the result in order.
The remaining bit test is short-circuited. At offsets 0x80a and 0x80c
the result is `and r5,r8` followed by `exts.w r7,r4`.

The compiler ranks the palette routine against the mask. A replay of
all 61 allocation decisions predicted that three further references
to the routine would give R9 to the palette calls and R8 to the mask.
The labelled inactive block uses the highlight and two menu palettes.
No call from that block is emitted. This also removes the old inactive
assignment to g_6060008. Removing each reference separately changes
the first byte at 0x23e2, 0x20f4 and 0x20f4 respectively. Splitting the
mask accumulation into separate statements changes the register order.

## Reproduction

Use `make split check report` with the pinned SHC 5.0r32 toolchain.
Run `PREFIX_COMPILE_TESTS=1 PYTHONPATH=tools "$PY" -m unittest test_startup_menu`
after sourcing `tools/env.sh`. The regression links the uncut object at
its original RAM location and compares all 7,364 bytes and every entry.
Changing the mask, the five-way modulus, state 7 or state 11 first changes
0x216c, 0x2553, 0x28cf or 0x28d7 respectively.

| ROM range (end exclusive) | SHA-256 |
| --- | --- |
| 0x20be..0x29ea | `2510ca935691a26e07a7a73197f353c33ae514be309da1bedef3981ac667ee1b` |
| 0x1278..0x2f3c | `f8ec962f82d12cc35e72137fc99af53223c1363449d2bb1dc08d4c426e1774b6` |
