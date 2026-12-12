# Startup and video initialization

The compiler emits both routines in a single 2,784-byte text section. The
2,440-byte startup routine now joins the 344 bytes already verified at
0x1108. Both entry offsets, all pools and all seven original register restores
match. This change adds 2,440 bytes of linked C. The separate 53 bytes of
boot-copied string data receive no code credit.

The complete unit uses the prefix verifier because it checks the original
placement and contents of the string section on every build. No text is
discarded. The boot copy table maps RAM 0x6030cfc to ROM 0x3149c. Both
message text and the intervening fill bytes matter.

## Recovering the stack layout

The startup frame is 292 bytes. Nine four-byte homes are shared across
disjoint lifetimes, leaving the same 256 unaddressed bytes already present in
the video initializer's compiler context. An indexed text loop generates a
cursor and a row coordinate. Initializing the table next to the outer timer
puts the pointer in a shared stack slot. The last warning case binds all four
sprite lists before the loop and takes a separate short copy of the object
index in each arm. A signed logo counter compared to an unsigned bound
reproduces the final register reuse.

Read-only observations of the original compiler reproduced 110 candidate
priorities, interference sets and sort positions. The compiler first assigns
nonconflicting spill slots and then orders them by combined use frequency.
The five named RAM status pointers initially had exactly the same priorities,
interference and output as the anonymous array expressions. Assigning two
of those pointers one additional use predicted the required ordering.
Discarded expressions in the diagnostic loop reproduce those ranks. The
discarded call just before the live callback also keeps the next timer test
in the correct scratch register. A discarded repeat of the title draw keeps
its string and renderer in r9 and r11. None of those hints emits a call or a
store. The three calls to the palette queue pass the observed zero in r4.

## Transfer to the main loop

The terminal sequence restores PR at 0x10ae and loads r1 at 0x10b0 from
0x1104. It restores r8 through r13 in order, jumps through r1 at 0x10be
and restores r14 in the delay slot. Form H checks exactly this order and
a unique normal edge from the PR restore to the defining load. Every later
edge through the jump must also be unique. It requires an original zero
addend, including the word in the compiler object. The form cannot authorize
a boot ROM tail.

The sole original relocation at text offset 0x984 is a global undefined
R_SH_DIR32 to _f_9b90. Its resolved 0x06009410 equals the independently
compiled main_loop entry at ROM 0x9b90. That 124-byte function saves r8
through r14 and PR, waits for each frame, updates the frame count and
dispatches the three top-level states in a loop.

The tests in tools/test_long_tail.py check the ordered restores, alternate
paths, register changes, relocation provenance and RAM-only restriction.
The native tests in tools/test_startup_entry.py check both entry points
and reject changed code, changed strings, incorrect placement, an unreviewed
target and a disabled literal-tail proof. Run with PREFIX_COMPILE_TESTS=1.
