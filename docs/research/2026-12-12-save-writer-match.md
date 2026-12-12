# EEPROM writer at 0x1326c

All four functions in `src/save_checksum_131e8.c` now form one ordinary
668-byte C unit, from 0x131e8 up to 0x13484. The writer fills the last
268 bytes of assembly between the checksum and dirty setter. The setter
and [reader](2026-12-12-save-reader-match.md) retain their original
entry points at 0x13378 and 0x13380.

## Register lifetimes

The [seed investigation](2026-10-03-save-seed-allocation.md) showed that
a separate name for the shift input alone still let the compiler reuse
R4 for its output. Keep one dead expression using both `bit` and `mask`
after the shift. SHC assigns the seed to R5 and the result to R4. This
allows the helper's call delay slot to hold the copy from R5 to R0.
The expression emits no code. The two active operations that follow
invert the mask and clear the selected bit of the dirty word.

The first block write uses its row directly. The second and third
assign the row or element pointer while computing the EEPROM offset.
All three calls take the same short offset variable. The byte lengths
remain eight, eight and two. As before, the header checksum is written
first and each dirty row is followed by a frame wait.

## Verification

Run `make split check report` with the pinned toolchain. The entire
linked unit must equal SHA-256
`530c830a8fcd164379250c3e2f952ba32f70b872b5930a2b39e9d167c5a8b2b9`.
The prefix compiler tests still check the checksum, setter and reader
boundaries independently. They also check the 400-byte checksum and
writer together. Removing the dead use or changing the shift seed to
two must fail that comparison.
