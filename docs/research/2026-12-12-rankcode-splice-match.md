# Ranking-code splice at 0x238a8

This 84-byte leaf owns 74 instruction bytes and a 10-byte pool. It clears
the next link on node 13 and connects nodes 14 and 15 to the neighbors
around the insertion point. The byte offset on the left side narrows to
an unsigned byte. On the right side it narrows to a signed short before
the code advances one node.

The first byte of the first node and the address of the array coincide.
They have different expression trees in SHC. Using the byte address
through the write to node 15 and the array address for the last link
gives the compiler two distinct reusable expressions. Interchanging
the operands of the address additions alone made no difference.

A register declaration on the index changes the allocator's ordering.
In the accepted object the original base in r5 conflicts with seven
other values. The other base in r6 conflicts with six. The high priority
of the index affects the average of those six neighbors more strongly.
The measured profits are -9361 and -10918 respectively. Both offsets use
r7 at different times. The final address copy reuses r4 when the index
dies. The tests reject removal of the declaration, collapse of the bases,
a change to the first offset width and a change to the cut point.

The pool contains offsets 164, 168 and 180 followed by the table address
0x06077608. The complete linked SHA-256 is
5253e4e52141c5be45733b31b9c797d435419c5cf67cbc7cd9f31f4c2868e5cc.
The separate ranking-code generator starts at 0x238fc.
