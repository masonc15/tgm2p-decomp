# Demo controller at 0x15794

The final 1,916 bytes complete the nine functions in src/rank_tail_149b4.c.
The build links the entire 5,468-byte object at 0x149b4. The earlier
dispatch source remains a test fixture. The tests also prove the switch
in the production unit and the tail at 0x14cf4 in the original middle range.

Three recordings start at 0x60337e7, 0x60341bf and 0x6034b97. Consecutive
addresses differ by 2,520. Each contains two 1,260-byte player streams.
Taking the address of the current frame in each stream of the same
recording gives SHC the four base slots at SP+56, +52, +48 and +44 within
a 60-byte frame. The initial polls, game loop and both exit waits each
consume the two addresses in a call to f_2ba08. Exchanging the players at
the first poll changes four bytes starting at 0x15aea. Reducing the stride
by one changes four bytes starting at 0x15b2b.

The dispatcher enters the demo only for states 4 through 6. The fields
receive separate seeds before the game restores the saved seed. The first
seed local then counts the opening polls. The high flag on both fields
is set after the last frame. Interrupts and normal expiry take separate
paths. The latter polls through two waits before selecting the next screen.

The flag word at offset 14 in g_6064884 receives 0xffff as an unsigned
short. The caller passes a zero-extended palette byte to f_185f0 and
uses the full return register from f_e39c. Narrowing those expressions
to match other translation units introduces extra extensions here.
The text call has five arguments, including a zero flag.

Two inert control-flow choices affect the scratch registers around
f_2edb8. An empty conditional separates initialization from the flag
load. A disabled copy of the state 6 sequence reset follows the call.
Removing either changes bytes at 0x15848 or 0x1585c respectively.
The generator trace on a diagnostic control reproduced the ordinary
compiler streams before inspection. The recent-register mask after the
flag test changed the following indirect calls from r2/r3/r2/r3/r2 to
r2/r1/r2/r1/r2. Only the standard compiler builds the accepted object.

The linked unit SHA-256 is
c8fdc601551aee45caa9b5b1da968b06af7140d7d361dc95c35dc6e88aa1eb44.
The demo alone hashes to
dd1811faa668f1b18f056d7452ac0ab1c3b89b412c3053d97eae6f729d0443a0.
