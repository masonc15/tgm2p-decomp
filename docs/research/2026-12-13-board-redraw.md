# Board redraw at 0x26ff0

The 572 bytes from 0x26ff0 up to 0x2722c complete the contiguous C object
from 0x26f64 up to 0x278c0. The two wrappers, lookup, queue, writer,
callback, setters, toggle and cache update were already counted. The
cache calls the first wrapper with player and mode zero. The wrapper
ignores the mode.

The redraw fills 32 rows of 16 tiles each. It wraps the destination
column modulo 16 and row modulo 32. Each row comes from the strip
selected by the lookup at 0x2722c. A signed remainder, corrected for
negative inputs, chooses the source column. A wide tile supplies all
32 bits. In the other format the entry supplies the low 16 bits and
the strip supplies the shared flags.

## Compiler evidence

The unmodified SHC 5.0r32 compiler uses -macsave=1 -optimize=1 -speed.
The field lookup follows the initial zeroing of the remaining row count.
The redraw guard uses the result of setting w86. Keeping the intermediate
x coordinate wide until after the y calculation reproduces the extension
and test order. Both loops have a typed row pointer, an explicit output
pointer and a register column remainder. Putting the shared flags on
the left of the OR avoids an extra saved register.

An inert conditional after the row loop influences SHC allocation only.
Removing it interchanges the homes of sx and py at sp+24 and sp+28.
All four redraw entries and the length are unchanged. Exactly seven
bytes differ at 0x2706b, 0x270d5, 0x270ff, 0x27115, 0x27185, 0x271e5
and 0x271ed. The conditional emits no comparison or branch.

## Independent comparisons

The following SHA-256 hashes cover original ROM bytes in half-open ranges.

| Range | Bytes | SHA-256 |
| --- | ---: | --- |
| 0x26ff0 to 0x2722c | 572 | e007cb524bdd13e99b299029a035326a0c85f25ae845f0e3ecf912cf88fb71c0 |
| 0x26f64 to 0x27310 | 940 | c1a5decbc547b6dd4c98332bd56fab2e1c8631232f630c1c66ec0449e42f14cf |
| 0x26f64 to 0x278c0 | 2396 | 4fa15391f6a87755e2331091c9893f4e1fad3c3d91474ef9cb73b0243870fde3 |

The normal linker uses the complete compiler object. Tests independently
compile the same unit for five adjacent proofs, check all 18 function
addresses and compare the whole linked context in each case. The dynamic
callback proof and the separate tile writer and setter fixtures still
exercise their original contracts. Negative cases change the stack hint,
row mask, signed remainder correction, format flag and final reduction.
