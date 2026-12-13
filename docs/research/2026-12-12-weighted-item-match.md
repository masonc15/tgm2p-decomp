# Weighted item selection

The selector at 0x7fa0 contributes 438 newly matched bytes. The two
callbacks at 0x8156 and 0x8164 keep all 118 of their previously verified
bytes including constants used by the draw. A single SHC compilation
of src/item_8164.c produces the entire range ending at 0x81cc.

The earlier declaration of f_608c used an unsigned short index. Its
definition in src/field_51f4.c takes an unsigned char. With the old
declaration SHC assigned the loop index directly to the second argument
register before general allocation. Using the actual parameter type
keeps the index in R9 across the mask test, the sum in R8 and the
retry flag on the stack. The same scratch pointer spans the four loops,
placing the bound 19 in R12 and the table base in R11.

The first two loops copy and filter the weights. The next adds the
survivors through a byte cursor. The draw keeps unsigned wrapping of
the counter sum before remainder. The alternate draw can be zero, so
the final mask check and retry are significant even after filtering.

Run make split check report in the project environment. The linked
556 bytes have SHA-256
c640bca694c4983b1515bc92910c00c7df5dc8afd12e7afb60b6b71ff3e98b10.
The compiler tests recheck all three entries and the original flag
callback tail. Independent draw, comparison and pool changes must all
fail at the first differing byte.
