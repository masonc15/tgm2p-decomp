# Field preparation at 0x8b86

The 272-byte preparation function completes the 374-byte source unit at
0x8b20. It links as ordinary C. The first two functions retain the same 15
literal loads from the shared pool, including the verified tail to f_20250.

The player index arrives in R4. Assigning the selected field to f inside
the call to f_331a lets SHC store the input byte at SP and reload it
unsigned before multiplying by 0x3b4. The field address in R4 is saved at
SP+4 in the call delay slot. The first mask after the call reads it back.
Neither the parameter nor the local requires an address hint.

Clearing bits with 0xc6 and then setting bit zero in separate statements
allows SHC to perform the mask in R2, move the result to R0, then use the
immediate OR. The generated code writes the global once. That move also
puts the shared word literals at their original addresses.

Moving the assignment before the call shortens the unit by ten bytes and
breaks the first literal load at 0x8b23. Combining the two flag statements
leaves the same unit length but changes 81 bytes starting at 0x8b25.
Both mutations are checked against the original ROM along with the full
unit and the earlier boundary proof. The next routine at 0x8c96 remains
outside this change.
