# ROM checksum at 0x30880

The 452-byte reader completes the 1,216-byte unit in
src/checksum_30880.c. Its two successors start at 0x30a44 and 0x30c2e.
The independent range tests retain the original checks for both
successors, including the status display's 13 external literal loads.

The sound path waits for the low status bit to clear, reads one byte
and adds it to the current entry. A named unsigned byte lives in r6
while the 0x400000-iteration count lives in r5. All sound chip accesses
remain volatile. Reading directly in the compound update changes 50
bytes in the reader.

The earlier [bank analysis](2026-10-03-shc-bank-scratch.md) identified a
load into r2 where the original uses r1. On a diagnostic control with
the same bank calculation, the generator cached a branch operand in r3.
An intermediate branch left r2 as the most recent scratch register, which
made r1 the next choice. The read-only replay reproduced all three
generator streams and the selection model agreed on all 199 decisions.
In the final source an unreachable copy of the checksum reset gives
this branch and the required allocation. It emits no extra store.
Removing the arm moves the status function four bytes early.

Compute the byte count, then the bank count, before clearing both sums.
The wide loop counter needs no extension at the back edge. Each bank
uses the byte selectors at 0x2405fff2 and 0x2405fff3 followed by 0x8000
word reads at 0x24060000. A volatile low selector changes 11 bytes
starting at 0x30956 by moving the loop setup. The plain byte stores
match the startup code's access pattern. The regression tests change
the sound register, sample count, bank size, selector, increment, low
sum and final comparison independently.

The linked reader SHA-256 is
14aa386f6e82272bac4e222d89d2f2c8e46354526040b9173c940808393a851e.
The complete linked unit SHA-256 is
a1f02f777f012747aadb78b2a92dfa94f866fa73398c750ed73548f88fc8876c.
