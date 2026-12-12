# Player input and dispatch at 0x29ea

The five functions starting at 0x29ea, 0x2a92, 0x2c0a, 0x2d06 and 0x2d54
contribute 1,122 bytes through 0x2e4b inclusive. The range SHA-256 is
145cfb9ae22103251d6c981171c315e7bf065df217e9a9cd49839bba182b7591.

The source shares the original 0x1278 startup context with the 0x1c8c
range. Each range has its own strict check and exports only its own
functions. The menu at 0x20be still has six differing bytes in this
context. Its branch targets and length are right, but SHC exchanges R4
and R5 in a peer-state comparison. It retains its assembly owner and
its alternate source in the nonmatching build.

## Shared literals

The two-player dispatcher loads both sides of the comparison from the
same field array and raises the smaller value to the larger one. The
following drawing loop checks the second player separately before the
0x10000 test. Folding the two predicates into a single expression makes
SHC reload that mask and keep the drawing call in a register instead.
The loop needs the two loads of the call address and one shared mask.

The input sequences occupy three bytes per player. An indexed row
expression keeps the adjusted base in R14 while SHC separately extends
the sequence index for each lookup. A flat pointer caches row + i and
shortens the body. Skipping the completed sequence with continue keeps
the inner loop's entry branch and the literal pool at 0x2dfc. The latter
also holds the address of f_16938 used by the earlier drawing loop.

## Reviewed HUD call

The separately accepted HUD object hud_ranges_f958_010788.o exports
_f_10788 at offset zero as a global function. The linked ELF puts it at
0x06010008. Its 442 bytes end at the next function, f_10942. The player
dispatcher loads that address from 0x2cc0 into R1 at 0x2bf8, restores
its registers and jumps through R1 at 0x2c06. The original object has
a zero-addend R_SH_DIR32 relocation to the HUD entry. The existing tail
checker authenticates the path and relocation against the reviewed
registry. Removing this entry from the proof inputs rejects the range.

The prefix tests also reject changes to the repeat delay, the shared
mode mask, the drawing threshold and the index skipped on completion.
No earlier or later range earns additional credit for this context.

The function discovery heuristic had included the input helper and
subsequent routines in f_20be up to 0x2f1a. The shortened alternate
unit calls f_29ea externally. The differential test now ends the ROM
function at its independently verified next entry, 0x29ea, so both
traces record this call. The unadjusted trace executed the helper on
the ROM side and recorded an extra call only on the alternate side.
