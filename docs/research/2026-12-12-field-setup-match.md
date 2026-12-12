# Field setup at 0x1340

The original SHC 5.0r32 compiler with -macsave=1 -optimize=1 -speed
reproduces 0x1278 through 0x1914. The five entries are 0x1278, 0x12e2,
0x1340, 0x1896 and 0x18ca. The 1,692-byte linked context hashes to
b5249b6a8658a8cec18086accafe68efb49365f2c2d522bbf6461de832e28d74
(SHA-256). Only the middle 1,366 bytes are new. The extended prefix
ends at 0x1896 and has 14 loads from the following shared pool. The
existing reset unit still owns the final 126 bytes and checks its two
tail transfers separately. The shiftable build uses the same ownership.

## Source decisions

* Give each arm of the player selection its own indexed assignment.
  The explicit zero-or-one conditional avoids an extra byte extension.
  The rate lookup uses the first element of the short array g_6060038.
* A 22-row board of 12 cells per row has the observed 1,584-byte stride.
  Taking its first cell as a row and column recovers the register copy at
  +0x39e. The wider shared mode uses both players' storage starting at
  board zero and the actual loop continues to use the runtime width.
* The mixed immediate and register tests in f_7658 and f_5b80 led to
  a control for literal promotion. A constant on the conditionally
  evaluated side of a logical expression can remain immediate even if
  the same value elsewhere lives in a register. Keep a pointer to the
  mode word, assign the nonzero field limit in the first operand, then
  test bit 2 in the second. SHC uses a full longword read and tst #4 at
  +0x168, while retaining R11 in other checks.
* The final medal call is void. Sequencing it with zero on the left
  of logical OR always evaluates the byte clear after the call. SHC
  rematerializes zero in R3 at +0x522. One explicitly unreachable
  repeat of the clear affects register ranking in the earlier nested loop
  without adding any access. Omitting it exchanges R4 and R5 at 13 sites,
  first at 0x175c.

## Checking the match

After make split check report, run the real compiler tests with
PREFIX_COMPILE_TESTS=1 and unittest discovery for test_startup_setup_prefix.py.
They check the earlier 106-byte prefix and six shared loads independently,
the extended prefix and all 1,692 bytes of linked context, and rejections for
a changed peer index, limit, register hint and final byte. The peer-index
mutation now moves long literals as well as word literals, so its first
failure moves from 0x1291 to 0x1289.
