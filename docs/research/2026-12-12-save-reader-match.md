# EEPROM reader at 0x13380

The 260 bytes from 0x13380 up to 0x13484 now match in the original
668-byte context. The retained range starts at the existing eight-byte
dirty setter at 0x13378. Its two literal loads now refer to words inside
the same retained range. The separate checksum range at 0x131e8 remains
132 bytes. The writer at 0x1326c still belongs to assembly.

## Source

The [middle-pass analysis](2026-10-05-save-reader-materialization.md)
identified two register swaps. The first loop needs the buffer in R10
and the offset in R11. The last loop needs the counter in R10 and the
offset in R11. Bind the buffer in the offset expression in all three
loops, and use an explicit addition for the first increment. The key
remaining change is a separate assignment of the computed short offset
to the call argument in the first and third loops. The middle loop
passes the computed offset directly. No EEPROM declaration changed.

## Reproduction

Run `make split check report` with the pinned toolchain.
The range manifest in
`build/obj/save_checksum_131e8_013378.prefix.json` must retain only
`_f_13378` and `_f_13380`, with 268 bytes and no external literal
dependencies. The complete retained bytes have SHA-256
`8d31d2e85487e795b6786ed348fbe531c9622c65a8dd09bf018dfacfa2cd9a39`.
The test in `tools/test_c_prefix.py` checks the retained object against
the ROM and requires rejection when an eight-byte read becomes six.
The original checksum and setter controls still check their own
boundaries independently.
