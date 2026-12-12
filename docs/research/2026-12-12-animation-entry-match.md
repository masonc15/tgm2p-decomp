# Animation entry lookup at 0x2722c

The 228 bytes at 0x2722c through 0x2730f now match in the original
940-byte context starting at 0x26f64. Both earlier wrappers still match.
The 572-byte redraw loop at 0x26ff0 remains assembly.

The helper computes the field address before reusing its short input
for the current record selector. That places the field in r14 and the
zero-extended selector in r4. The record pointer subsequently reuses r14.
The original extends the record ID without a sign before testing it. An
early return for a missing animation recovers the r3 load and sign check
at 0x27270. Negative rows wrap through the current or alternate strip.
The last division takes the row modulo the height of the selected entry.

The redraw routine supplies the long remainder address at 0x272cc.
The animation helper uses the short remainder address at 0x272d8.
Compiling only the helper loses the first obligation. In the full context,
the redraw routine keeps the record and destination in addressable locals.
Initializing the row between the scroll and source coordinate expressions
preserves the second horizontal scroll load. The compiler emits both
remainder addresses in their original positions.

The real compiler tests check all four entry addresses, the two wrappers,
the complete lookup, both remainder literals and their original consumers.
Changing either target or selecting a different field word fails the
comparison. Only the wrappers and the lookup are retained from this unit.
