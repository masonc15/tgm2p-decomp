# HUD counter selection at 0x1050e

The selector matches the 172 bytes from 0x1050e through 0x105b9. It uses
18 literal loads from the pool inside the following marker routine.
The same 7,104-byte translation unit still has six differences in f_10788.
That separate routine remains outside this range.

The earlier source loaded both counter bytes into local integers, then
selected their sum or one value. The compiler loaded the address of
g_6064760 in R3 and g_6064761 in R2. Reversing the initializers reversed
their pool words as well. Four bytes in the selector differed with the
original ordering.

Two source changes work together.

- The second alternate-frame call reads the position as a word at offset
  0x314 in the player record. This is the same short as pos[0]. The call
  itself remains byte-identical. In the next block SHC now loads the
  first counter address into R2 and the second into R3.
- The selection arms read the signed counters directly. SHC shares the
  loads and schedules the read through R3 at 0x1056a, then the read
  through R2 in the branch slot at 0x10574. Between them it uses R3
  again for the settings word.

Using only the indexed position load leaves seven differing bytes. Using
only the direct selection expressions reproduces the previous four-byte
mismatch. The regression tests restore that exact rejection, verify the
standalone selector and check its full list of dependencies. The other HUD
ranges use the same context and retain their own checks.
