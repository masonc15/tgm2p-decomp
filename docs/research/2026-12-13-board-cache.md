# Board cache update at 0x27862

The last 94 bytes of the C unit from 0x26f64 to 0x278c0 now match.
The instruction at 0x2789c calls the redraw wrapper at 0x26f64 directly.
Starting the translation at the setters loses that local call. Combining
the two wrappers, the previous redraw context, animation lookup, queue,
tile writer, callback dispatch and setters puts the call at its ROM
address. The first 940 bytes still equal the existing redraw context.
Only the last function is linked here. The routine at 0x26ff0 remains
outside the proof and has its own assembly range.

## Source evidence

The VM layout in src/vm_f6f8.c puts a short at offset 0x52 and 32 signed
longs at 0x80 before the slots at 0x100. The update saves the short, reads
the upper half of the indexed long and then reads the same long again
after storing that half. It stores the lower half, sets the lock, calls
the wrapper with the saved short and zero, then clears the lock.

The old third argument was inferred from the indexed address in r6.
The separate callers in src/state_1715c.c and src/settings_reset_9c0c.c
pass two arguments. The wrapper ignores the mode. Those calls and the
exact code here support the two-argument declaration, though the original
prototype is unknown. The compiler still uses r6 for the second address.
Explicitly passing the pointer with the same signed fields changes 17
bytes. An unsigned cast before shifting changes 37 bytes.

## Verification

The ordinary SHC 5.0r32 speed build uses the existing c-range verifier.
The 2,396-byte linked context hashes to
`9299ef89a4321e2eb351ce14d71f50b38972c319c7902e3b55097a76cd81b2ab`.
The retained code and pool hash to
`79aea5f25700043345dca4f69c4d93422de718224ea48dc5b929b3527115a4ac`.
Both hashes are SHA-256. The direct call reaches a named entry. All
literal reads are inside the slice. Tests check the exported root and
reject changes to the player offset, second index, lock writes and mode.
