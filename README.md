# tgm2p-decomp

For ongoing work, start with [AGENTS.md](AGENTS.md) and the
[decompilation workflow](docs/DECOMP_WORKFLOW.md). The
[TH04 workflow review](docs/research/2026-10-10-th04-workflow-review.md) records
the methods adopted on 2026-10-10. Generate the current work queue with
`tools/frontier.py`; historical progress figures below are not the live baseline.

A matching-decompilation effort for *Tetris: The Absolute – The Grand Master 2 Plus* (Arika, 2000), the Psikyo PS5V2 arcade board version. The target is the 1 MB big-endian SH-2 program held in `2b.u21` + `1b.u22`. ROMs are not included; `roms` is a symlink you point at your own verified set (`mame -verifyroms tgm2p` should say it's good).

The [boot ROM](docs/research/2026-12-13-boot.md),
[division helpers](docs/research/2026-12-13-runtime-division.md) and
[fixed-point multiply](docs/research/2026-12-13-fixed.md) use
[sh2cc 1.2.0](docs/SH2CC.md), a separate C compiler developed for this project.
Its source, hashes, negative tests and independent GCC execution check are
included. The SHC version evidence below concerns the original game code.

## Which compiler built this ROM

The game was built with **Hitachi SHC v5.0, Release 32**, targeting `-cpu=sh2 -endian=big`, with optimization chosen per source file. Releases 26, 28 and 31 produce byte-identical output on every probe so far, so the evidence can't separate them from Release 32. Release 32 is simply the newest of the four, and it's the one the decomp.me patch uses. Release 10 and all six v5.1 releases are ruled out. GCC (the `cygnus-2.7-96Q3` build decomp.me offers for Saturn) is ruled out on sight: its prologues differ, and it never saves MACL.

Per-file flags seen so far:

| Source file (by ROM region) | Flags |
|---|---|
| Sound driver, `0x2e1b8`–`0x2fdd8` | `-optimize=0 -speed` |
| EEPROM driver, `0x2fdd8`–`0x30880` | `-optimize=0` |
| Other SHC examples including the main loop, playfield helpers, the RNG, timer and interrupt setup, and assorted small routines | `-optimize=1 -speed` |

MACL is saved as callee-saved, which is SHC's default (`-macsave=1`), so no flag is needed for that. Leaving the option off compiles byte-identically to `-macsave=1` on nuada, while `-macsave=0` changes `field_clear_flag`. The same kind of test shows `-division=cpu` is the default. One thing from the 1997 Hitachi manual worth knowing: `-speed` implies `-inline=20`, so small static helpers can get inlined without asking.

### Evidence

Every number below comes from `tools/shc_probe/probe.py`. It compiles each case with every SHC build decomp.me hosts, then compares the object halfword by halfword against the ROM region named in the case header. The only bytes it excuses are the 4-byte literal-pool words the object relocates (addresses of external symbols) and the displacement field of `bsr`/`bra` calls whose target lies outside the function. Everything else must match exactly: instructions, register choice, scheduling, intra-function branches, pool constants and pool placement. Scores are per function, measured over that function's own byte range inside the region.

Results under v5.0r32 (the full 11-version matrix is in `build/final_probe.txt` after a run):

| ROM | Function | Flags | Match |
|---|---|---|---|
| `0x2fdd8` | `eeprom_send_bit` | `-optimize=0` | 86/86 (100%) |
| `0x2fe84` | `eeprom_write_enable` | `-optimize=0` | 108/108 (100%) |
| `0x2ff5c` | `eeprom_write_disable` | `-optimize=0` | 112/112 (100%) |
| `0x3003c` | `eeprom_read_all` | `-optimize=0` | 225/225 (100%) |
| `0x301fe` | `eeprom_erase_all` | `-optimize=0` | 184/184 (100%) |
| `0x3036e` | `eeprom_write_all` | `-optimize=0` | 191/191 (100%) |
| `0x1260` | `f_1260` (ROM-header field → global) | `-optimize=1 -speed` | 6/6 (100%) |
| `0x126c` | `f_126c` (empty) | `-optimize=1 -speed` | 6/6 (100%) |
| `0x188ac` | `field_clear_flag` | `-optimize=1 -speed` | 82/82 (100%) |
| `0x8518` | `field_check_flag` | `-optimize=1 -speed` | 83/83 (100%) |
| `0x85be` | `field_inc_398` | `-optimize=1 -speed` | 13/13 (100%) |

That's eleven functions at 100%: six unoptimized and five optimized. The optimized evidence that really counts is `field_clear_flag` (a two-level unrolled loop) and `field_check_flag` (a nested loop with hoisted invariants); `f_126c` is empty and `field_inc_398` is a single increment. All linked code from `src/` matches too, and `make check` is the real test for it. Files used by `c-prefix` segments also contain explicitly marked, unlinked compiler-context functions; those are not counted as matched C. The table only lists the cases the version comparison runs on.

Here's why the version is pinned. Six v5.0 and v5.1 releases fail each test:

- **The EEPROM file** (`0x714` bytes, six functions) is 100% only under v5.0r10–r32. Every v5.1 release scores 15.5%, because v5.1 dumps literal pools at different points.
- **`field_clear_flag`** is 100% only under v5.0r26 and later. v5.0r10 unrolls the loop differently and scores 6.1%.

Only v5.0r26, r28, r31 and r32 pass both.

### Things the matching work turned up

These are the rules to expect when decompiling the rest of the game.

- **Literal pools are shared.** SHC emits one literal pool for a run of functions and dumps it after an unconditional branch. That can land in the middle of the *next* function, as it does throughout the EEPROM driver. A function can only be byte-matched when the source around it is in place, so cases are written as runs of functions in file order.
- **Unoptimized register choice is stateful.** At `-optimize=0`, SHC rotates its temp registers (`r0`–`r3`) with a counter that carries across every earlier statement in the file. The same function body gets different registers depending on what came before it. Unoptimized code therefore has to be decompiled from the start of its source file. The EEPROM driver starts on a fresh file, which is why it matches with no preamble.
- **Optimized code is stateful too.** At `-optimize=1 -speed` the same thing happens, only less often: the state left by earlier functions in the file decides register choice and even instruction order. A function with *n* global stores in front of the RE medal routine (`0x21a10`) cycles its codegen with period 4, and only *n* ≡ 3 reproduces the ROM. Functions that are never emitted (unused `static`, `#pragma inline`) don't advance it. The state isn't just the registers the previous function left in use: two identical copies of the effect spawner compile differently back to back, while in the ROM all eight are identical. So a function that won't match on its own may just need its real predecessors. `medal.c` is the example: the RE medal alone tops out at 85%, but compiled after the ST and AC medals, from a fresh file, all three match. `tools/shc_probe/funcscore.py` scores each function in a file on its own, comparing pool loads by value, so a case can carry its predecessors without wrecking the score the way it does in `probe.py`.
- **Pool padding is `0xFF`.** Unwritten alignment gaps before a pool read as `0xFF` in the ROM (erased EPROM), while `rof2elf.py` zero-fills them. The probe uses `rof2elf_fillff.py`, which is the stock script with its one gap-fill byte changed.
- **Cache-through addresses.** The code addresses hardware through the SH-2 cache-through mirror (`0x2xxxxxxx`): `0x23000004` is the EEPROM port MAME maps at `0x03000004`, `0x24000000` is sprite RAM (`0x04000000`), and `0x2004002c` reads the ROM header at `0x4002c`.
- **The game runs from RAM.** The boot code at `0x400` runs from ROM and copies ROM `0x780`–`0x313fc` to RAM at `0x06000000` (the table at `0x313fc` says so, and a RAM dump from MAME agrees), so every call and function pointer in the game names a RAM address: ROM offset + `0x5fff880`. The main loop's call to `0x6014390` is the function at ROM `0x14b10`. The linker script links that block at its RAM address, so a C file that takes the address of one of its own functions gets the same pool word the ROM has.
- **SHC's runtime library is at the end of that block.** The division routines start at ROM `0x30d40` (RAM `0x60305c0` is signed 32-bit division, `0x603076c` the remainder) and the variable shifts sit at RAM `0x6030944` (left) and `0x6030a04` (arithmetic right).
- **Only a real in-file call proves two units share a file.** SHC calls a function it has already seen in the same file with `bsr` and everything else with `jsr` through the pool, so putting a caller and callee in one file when the ROM uses `jsr` breaks the caller. Two units that each match alone and also match together may or may not be one file.
- **Source shapes that SHC keeps distinct.** A chained assignment (`a = b = c = 0`) stores in a different order from separate statements. `for (i = 0, p = arr; ...)`, `for (p = arr, i = 0; ...)` and a plain loop pick different registers. `if (k)` and `if (k != 0)` differ for a `short`. Declaring a prototype's parameters `short` rather than `int` changes how arguments are pushed. Even an argument the callee ignores matters: the effect spawners only match with the task allocator declared `f_17614(void)` rather than taking the field pointer. An assignment inside a call argument (`f(..., y = *p, ...)`) is evaluated right to left with the other arguments and spills `y`. A narrow array index sometimes shows up as the byte offset truncated after the multiply (`(unsigned char)(id * 72)`), which has to be written out; the signed form `(signed char)(k * 12)` shows up as an `exts.b` after the multiply. A pointer increment in the `for` header (`i++, m++`) stops SHC from strength-reducing other `x[i]` accesses into extra pointer registers, while `m++` at the end of the body doesn't. A trailing `break;` in a switch's last case changes the registers of the loop around it. SHC honors `register`, and a local pointer to a global table gets a callee-saved register and moves that literal to the front of the pool.
- **Unoptimized address reuse.** At `-optimize=0` SHC keeps a plain global's address in a register and reuses it in the next statement, but reloads a struct member's address on every access; a literal-address macro `*(T *)0x...` behaves like a member. The sound driver (`sound.c`) only matches with its state at `0x60b1860` declared as a struct. Labels, empty `do {} while (0)` blocks and pointer puns also force a reload, but with the wrong registers. Other `-optimize=0` shapes that differ: `((short *)p)[v]` gives `mov.w @(r0,rn)` where `*(short *)((int)p + v * 2)` gives `add` then `mov.w @r0`; `&&` and nested `if`s compile to the same code but place the literal pool differently; `!x` and `x == 0` pick different registers at a following loop label; the first-declared local gets the highest stack offset and unused locals still take frame space. `-speed` still matters there: without it `/4` becomes a runtime call.
- **Assignments in conditions and single-use locals.** `if ((r = f(x)) == 0)` can fix a whole function's register allocation where the same assignment as its own statement doesn't (`f_18d7c`, and `v` in `f_191a4`). A byte copied into a local used once still shows up as `exts.b`/`extu.b` into its own register, so `id = q->id; a[id]++;` has to be written out. A bare `return;` in a function returning `int` branches to the epilogue without setting `r0`, which the ROM does in `f_18d7c`; `return 0;` adds a `mov #0,r0`. An odd `mov.w @(r0,r15)` read far up the stack (`f_19014`, sp+0x30c) is an uninitialized local pointer being dereferenced. SHC names its unsigned division helpers `_divlu` and `_modlu`.
- **Switches and loops in the big handlers.** SHC shares one case's closing code (`state++` and the store) with other cases only for some source layouts: `if (c) { ...; break; } ...; state++; break;` or `if (!c) break;` rather than an if/else. A dense switch only gets a `braf` jump table when the missing values are written as cases (`case 7: case 8: case 9: default:`), and code follows source case order even with `default` in the middle. `-speed` unrolls simple counted loops by 2 to 4 with a remainder loop, and a `continue` in the body stops that, so write the plain loop. `if (a) if (b)` and `if (a && b)` compile differently; `y * x` and `x * y` swap the `muls.w` operands; `d < 0 ? -d : d` and `d >= 0 ? d : -d` branch in different orders. Unsigned divides by powers of two keep their shape (`/ 8 / 0x20000` becomes `>>3` then `>>17`), and a `mov.b` plus `extu.b` read of an argument means the parameter is `unsigned char`. `tools/cuts.py` counts literal words that disassemble as `bsr` as functions, so its function counts for these units are too high.
- **Operand order and assignment chains.** In `a ^= b` the loaded `a` is the register overwritten, so the ROM's `f_252f8` needs `a = b ^ a`. `o->a14 = o->a15 = 63` stores `a15` first and reuses one register. When both arms store to the same place, `if`/`else` lets SHC reuse a zero register where `?:` doesn't, and `if (x) return 1; return 0;` differs from `return x ? 1 : 0;`. `(v - v % 16) / 16` is literal source: the ROM calls the remainder helper for it.
- **Tests, loops and index types.** Whether a test is written `if (x)`, `if (x != 0)` or `!x` changes which temporaries SHC picks, sometimes elsewhere in the function, and sweeping those toggles fixed most register misses in the item handlers. A duplicated `bra` (`bf/s trampoline; ...; bra exit; trampoline: bra top`) comes from a `while (1) { ...; if (i == 10) break; }` loop rather than a `for`. SHC computes an array offset in the index's own type, so `d->c[(short)y][(char)x]` truncates to 16 and 8 bits. `exts.w` before a call means an `int` parameter given a `short` argument. Two adjacent files can be separated by an unwritten `0xFFFF` halfword, as at `0x1dc76`; `splits.txt` carries it as a `bin` segment.
- **Common subexpressions and frame layout.** A CSE'd temporary changes the stack slots SHC gives spilled variables; writing one occurrence differently (`&x[0]` for `x`) stops the CSE and can fix the whole frame. SHC doesn't CSE two `d >> 10` assignments into `short` targets but does for `long`. `muls.w` on a zero-extended byte comes from going through a `short` local; a direct `(short)` cast gives `mulu.w`.
- **Dead code still ranks registers.** A statement under `if (0)` emits nothing, but its constants count when SHC ranks which values to keep in registers: `f_1eb1c` needs `if (0) p->w[1] += 3;` and `f_202b0` `if (0) t->timer = 110;` (dead stores and `+=` count, a dead call doesn't). Loop variables are allocated per C variable across the whole function, so reusing `x` in one case can spill `y` in another (`f_1f5b4`). A short local only spills like the ROM's when it's a real statement (`a = e->a;`), not an assignment inside an expression. Passing a `d_` symbol as a call argument changes how the other constant arguments load; a literal address (`(struct frame *)0xa6eb4`) avoids it.
- **Statement splits that steer registers.** `x = C; x += expr;` as two statements makes the hoisted constant's register the destination of the `add`. `break` instead of `return` at the end of a found-branch changes the loop latch's temporaries. `(void)&x;` forces a local onto the stack. Wrapping a body in `if (x) {...}` and returning early compile differently. Extra or reordered `extern` declarations don't change file state; dummy functions that do loads do.
- **Pushed arguments, `continue` and member arrays.** A prologue that pushes an argument register is a local copy (`struct task *u = t;`) used after the calls; `f_23048` needed that. A `continue` in a `for` body makes SHC jump to the loop test at entry and spill the counter, and which sibling branches end in `continue` decides which call tails get cross-jumped. `pp = &t->owner; f = *pp;` gives `add #20` then `mov.l @r4` rather than `@(20,r4)`. Declaring a member as an array (`short pos[2]`) makes its address a spilled compiler temp, as the ROM has. Small static helpers get inlined and add parameter copies, which the ROM sometimes shows (`f_22e42`).
- **Loop bounds, tail falls and returns.** A tail call to the function defined right after compiles to nothing: control falls into it (`f_1735e`). An unsigned bound (`j < 4U`) keeps the ROM's up-counting `cmp/hs` loop where `j < 4` gets reversed into a count-down. `sum++; return sum;` differs from `return sum + 1;`. Passing a variable that was just stored (`f(S.w1e, S.lc)`) can reproduce a constant held in an argument register where the literal doesn't. Accessing a global struct directly (`g.w16[i]`) rather than through a local pointer gives the ROM's `base+22+offset` addressing.
- **Draft the big predecessor first.** Small functions that miss only on scheduling (prologue interleaving, filling a multiply's latency) can become byte-exact once a rough draft of the large function before them is in the file, as `f_2ab56`–`f_2abde` did after `f_2a576`; small dummy functions don't reproduce that state. SHC unrolls a plain `for` by 4 when the work goes through small `unsigned char` temporaries, but not when it's one big expression. `*(T *)((int)base + j * 4)` gives the ROM's add-based addressing with one shared offset register, where array indexing gives `@(r0,Rn)`. A call's address register (`r2` or `r3`) is tied to the next pool literal loaded after it.
- **`register` on a loop counter** fixes the "base loaded into one register, loop copy in another" swap (`f_252f8`, `f_2521e`). SHC unrolls a loop with 8 explicit stores by another 2, so a ROM loop with 16 stores can come from source with 8. `x += o->x;` makes `x` the destination of the `add` where `(x + o->x)` doesn't. Copying a struct through `*(struct T *)&g` stops SHC reusing `g`'s address from earlier field stores. `i = n = expr;` keeps `n` on the stack for a later call argument. For a global array with a known bound, SHC computes each index offset in the narrowest type that fits the index's range, even when the index is an `int`.
- **Stubs and constant hoisting.** Placeholder functions small enough to be inlined wreck their callers' codegen; give a stub a loop body (`f_14b10` went from 68% to 98.8%). In straight-line code a small immediate pushed as the first stack argument is never held in a register, but it is once the calls spread over a switch or several blocks. Stack-slot order comes from the allocator, not declaration order.
- **Hoist ranking and far calls.** SHC hoists values into `r8`–`r14` by use count, and ties go to the value used as the rightmost call argument; a dead store through a global (`if (0) g = 1;`) breaks a tie, a dead store to a local does nothing. SHC calls a same-file function with `jsr` through the pool instead of `bsr` when it's more than about 4 KB away (`f_10de6` calling `f_101b8`). `_divws` (signed 16-bit division) is at RAM `0x603071c`.
- **Local pointers the ROM doesn't have.** Indexing a global directly (`g_60ad6a0[i].x`) instead of through a local `struct field *f` fixed `f_255dc` from 53%. A small `static` helper inlined at its use changes which parameter gets which stack slot. The first function to use a constant already pending in a shared pool schedules its load after a `muls`, where a fresh constant is loaded before it, so write the real predecessors in the same pool run before tuning a small function.
- **Address parity and forced inlining.** A function that starts 2 mod 4 gets a different prologue order than the same function at 0 mod 4, so an earlier function that is 2 bytes off breaks everything after it. `#pragma inline(name)` has to come before the `static` definition; an inlined helper's parameters keep their own register or stack slot, which reproduced `f_2ce54`'s snapshot copy, its spill around a call and its odd 20-byte frame. A previous function's pool is emitted after the first unconditional branch of the next one, so that function's constants must be right before the next can be byte-exact. A bounded array declaration (`extern char g[8][60]`) gives the `exts.w` after `muls.w` that an unbounded one doesn't.
- **Demo playback.** The [demo controller](docs/research/2026-12-12-demo-controller-match.md) reads two contiguous 1,260-frame input streams from each recording. This gives SHC four distinct base spills. All nine functions including the [title screen](docs/research/2026-12-12-title-screen-match.md) now link as one ordinary C object from 0x149b4 to 0x15f10.
- **A byte-exact prefix can be linked on its own.** `tools/cuts.py` treats a range as one unit when any `bsr` or pool load crosses it, but assembly that branches *into* C is fine: the asm segments are raw halfwords at fixed addresses, so the branch still lands. The [rank screen](docs/research/2026-12-12-rank-controller-match.md) now links all 13 entries from 0x120c0 to 0x131e8 as one C unit, including the call from f_12ad4 to f_12a58. A standalone C object cannot be cut where it still needs its emitted pool or same-file calls. The `c-prefix` build mode below handles a narrower case: compile the surrounding context, verify the retained bytes and external literal values, then retain only the exact prefix. It does not turn a later function into a standalone unit or rewrite `bsr` into `jsr`. A K&R prototype for a callee (`extern void f();`) changes how constants in comma-expression arguments are shared.
- **Fixed-point multiplication and induction variables.** The [shared 16.16 C helper](src/inline/fixed.h) builds through the [two-compiler interface](docs/research/2026-12-13-fixed.md). `src/board_28334.c` is one 0x18c4-byte unit because each function's pool sits inside the next. There, `int i` never got the ROM's `4*i` induction variables but `register unsigned i` did, with `(int)i < 224` for the signed `cmp/ge`; SHC orders a commutative sum by operand type, so `(unsigned)ph + i` was needed for `mov i; add ph`; field offsets past `mov.w`'s 30-byte displacement make SHC build a base temp itself, as the ROM does; and an unused `long pad[1]` reserves a stack slot where an unused scalar vanishes.
- **Nested `if`s beat `&&` chains.** In `f_2d2e0` every `&&` chain had to be written as nested `if`s; the nesting is also what makes SHC test against a hoisted constant (`tst r12,r3`) instead of `tst #1,r0`. Loop syntax (`while`, `for`, `do`) and `+= 1` vs `++` made no difference there. Try a dead store (`if (0) g = 1;`) before adding a local when constants land in the wrong registers: a new local re-permutes them.
- **Inlining and tail calls follow node counts.** With `-speed`, small functions defined anywhere in the file get inlined, and a call in tail position becomes a `bra`/`jmp`. `f_11e98.c` needs three calls to an empty function after its last real call to stop both, so the original probably had statements that compile to nothing there.
- **Inlined helpers that return leave labels.** Each expansion of a `#pragma inline` function containing a `return` ends in a label, and a label in a loop body or switch arm stops SHC rotating the loop, hoisting into a preheader, unrolling a neighbouring counted loop and merging identical switch arms. The settings menus' centred print is such a helper (`static short cprint(char *s, short y) { return f_2bf58(s, y, (320 - f_2c0d0(s)) >> 1); }`); with it `f_d962` matches as a plain `while` loop. A hand-written unused label has the same effect, and without the pragma a helper with a `return` is not inlined. See [the note](docs/research/2026-11-12-inline-return-labels.md).

The VM frame handlers at `0xe834` now match in `src/vm_e834.c` without inline assembly. An uninitialized local pointer supplies SHC's `r15` value directly, while `(void)&local` reserves the original stack slot. This reproduces the same compiler behavior seen in `src/f_19014.c`; it is undefined in portable C and must not be treated as a general stack-pointer API. A separate `short` numerator local fixes the last five register differences in `f_e8ee`. The complete span passes the original ROM hash checks.

The state-4 cleanup in `src/item_19d68.c` needs explicit `if/else` branches with a `break` inside each. This fixes ten scratch-register differences; moving the final `break` outside the `else` also moves a store into the branch delay slot and changes the pool layout. The complete `0x19d68`–`0x1a7c8` span passes the original ROM hash checks.

In `src/effect_18064.c`, the piece-shaped draw loop uses an explicit table pointer and updates `p`, `i`, then `xx` in the `for` clause. Initializing `i` before `xx` preserves the loop-entry schedule. Writing the initial vertical adjustment as `y = y + 1` rather than `y++` fixes the final graphics-pointer/y register swap.

In `src/piece_44d4.c`, a local pointer to the coordinate record preserves the shared base used to load x and y. Keeping the masked rule byte in an ordinary `unsigned char` local fixes the register allocation and stack-slot order; a cast alone does not. The doubled-piece path must adjust y before x to get the loop-counter initialization register right. The complete `0x44d4`–`0x50e0` span passes isolated ROM verification.

### Lessons from the Dreamcast SHC decomps

No public Saturn decomp uses SHC, but two Dreamcast ones do: [sa2dc](https://github.com/Exant64/sa2dc) (*Sonic Adventure 2*, SHC v5.1r13 for SH-4) and [recv-dc-decomp](https://github.com/fmil95/recv-dc-decomp) (*Resident Evil Code Veronica*, built from sa2dc's template). [tokyo-bus-guide-decomp](https://github.com/lhsazevedo/tokyo-bus-guide-decomp) uses the same compiler but aims at functional equivalence, and its `docs/lessons_learned.md` records SHC codegen notes. The compiler release and CPU differ from ours, but the allocator is the same family and these source shapes carry over:

- **Empty conditionals fix register swaps.** sa2dc calls an r2/r3 swap "the usual if(0) type regswap" and fixes it with a statement that emits nothing: `if (0);`, `if (!i) {} else {}`, `if (1) ; else x = 0;`, or a dead call like `if (0) njPrintColor(0);`. Its author notes "you can put basically anything empty if related here and it matches", so placement matters more than content. A dead `if (0) { a = 0.1f; b = 0.05f; }` also reorders a function's literal pool, like this project's `if (0) g = 1;`.
- **A block-scoped copy of a pointer you already have** (`{ MOVE_WORK *move2 = tp->Data2; ... }`) fixed an r11/r12 swap in `alo_obake_head.c`, and a comma expression in a condition (`if (emotion = &p->Emotion, n <= 7)`) was the only form that matched `AL_EmotionAdd`.
- **Unused locals reserve stack.** `int a[3];` in `AL_ReturnBehavior` is "stack padding", the same as `long pad[1]` in `src/board_28334.c`.
- **Loop and return shapes.** A loop that "doesn't match as a for loop" matched as `i = 0; do { ... } while (...)`. A redundant `else return NULL; return NULL;` kept SHC from inlining a small function into its caller. In tokyo-bus-guide, `if (a) { if (b) break; } else if (...)` leaves the inner `break`'s branch behind as unreachable bytes; two independent `if`s with a `continue` don't.
- **Run the permuter on its output.** sa2dc's `al_gene.c` keeps decomp-permuter's output as is (`new_var2 = ...; new_var4 = new_var2;`). Here, decomp-permuter needs `--stack-diffs` to see stack-slot swaps at all; without it, `f_3a02`'s last difference was invisible. With it the permuter found `f->cells = f->cells;`, a no-op that changes which slots SHC gives two spilled loop counters.

`tools/shc_probe/idiom_sweep.py CASE.c FUNC` inserts each of these idioms, filled in with the function's locals, after every statement of one function and ranks the variants by funcscore. The permuter stumbles on some of these at random (it added `if (delay) {}` to `f_3c88`); the sweep tries all of them at every position. On `f_3c88` a dead store to a local right after its load, `rot = f->rot; if (0) rot = 0;`, took the function from 88 to 172 of 211, but no combination fixed its last real difference (where the DAS delay gets narrowed to a byte). Judge sweep results by `alignscore.py`, not the funcscore count: a second dead store reached 178 by lining up more instructions by position while breaking the code's structure (alignment 0.882 down to 0.853). Every sweep compile has a 2-minute timeout, because SHC under wibo now and then never returns. Newly generated permuter wrappers also enforce a timeout (`PERM_COMPILE_TIMEOUT`, default 120 seconds); older generated directories need new wrappers.

### Near misses worth coming back to

These are historical drafts in `tools/shc_probe/cases/wip/`, not a current coverage inventory. Check `splits.txt` and the linked `src/` files before investigating one: some old drafts still score poorly even though a newer version is already linked.

- **The medal icon draw at `0x216d0` (99.3%, `medal_216d0.c`).** Code and registers match; only its first two pool words are swapped (the ROM has `d_3b55c` before `d_3b58c`). About 25 placements of the table pointer failed.
- **`f_191a4` (91.4%, `playfield_1913c.c`).** Structure exact; `g_607c5d8`'s address and `v` swap `r11`/`r12`, and the tail call goes through `r3` instead of `r2`. About 60 variants failed; moving the unlink code into a `#pragma inline` helper fixes the allocation but adds a `mov r13,r5`.
- **The board clear at `0x278c0` (`board_278c0.c`), the board update at `0x27b50` (`board_27b50.c`) and the list shuffle at `0x21d94` (`shuffle_21d94.c`).** All held back by register allocation.
- **`f_1c200` (99.4%, `item_1c200.c`).** Four instructions in case 2's random-column loop swap `r2`/`r3`.
- **More script ops at `0xf200` (`vm_f200.c`).** `f_f200` is at 93.2%, with the sprite-result and zero temporaries swapped between `r5` and `r6`. `f_f29a` needs more than stack-slot reordering, and `f_f3a2` is still a stub in this draft. The empty handlers at `0xf4dc`–`0xf518` are linked separately. The old `vm_f958.c` and `vm_fdd8.c` drafts are superseded by `src/hud_f958.c`, which covers `0xf958`–`0x100a4`.
- **The task dispatch file at `0x23f08` (99.7%, `task_23f08.c`).** 22 of 23 functions are byte-exact; `f_2452e` swaps which of two registers receives a load. The empty handlers now in `stubs_23f08.c` belong to this file and must be defined before their uses (an `extern` function's address gets hoisted out of loops, a same-file one doesn't), so the finished case replaces that stub file. `objfile_248a8.c`, the file after it, is at 98.7%: only `f_251cc` (61%) is off, a pure register rotation that about 1,500 variants didn't move.
- **`0x27e70` (`fixmul_27e70.c`).** Two setters match; the two big functions use the same inline-asm 16.16 multiply as `0xef04`, which the build now supports, so what's left is drafting them.
- **The record save/load and the piece/playfield draw at `0x15f10` (`draw_15f10.c`).** The checksum and dirty setter are now retained in `src/save_checksum_131e8.c`; writer and reader still differ in register allocation. One of four draw functions matches.
- **The HUD unit at `0x101b8` (`hud_101b8.c`).** One 0x1360-byte unit of 16 functions sharing a pool; about half have exact code, but `f_103d0` (72%) throws off the three after it, and `f_10de6`, `f_11336` and `f_11424` aren't written yet.
- **The board file at `0x255dc` (97.9%, `board_255dc.c`).** 13 of 15 functions match; `f_259ea` has 19 temp-register swaps and `f_26264` needs a dead load in the ROM's `mov #24,rN; add rB,rN; mov.w @rN,rN` form, which only a `volatile` read produces here, and that breaks the scheduling around it.
- **The rest of `0x120c0`–`0x131e8` (99.0%, `f_120c0_full.c`).** `f_12ad4` swaps the registers of `y` and `rank` in one unrolled loop (about 250 variants failed) and `f_12fa8` has a two-instruction prologue swap. Using this unit as a predecessor didn't change the `0x131e8` save/load functions.
- **`f_26f64`/`f_26faa` and `0x60e8`.** The `0x2657c`–`0x278ae` file they sit in is one unit of about 20 functions tied together by `bsr`, and its shared pool at `0x27812` changes the scheduling of the setters around it, so it has to be matched whole.
- **The secret-code checker at `0x23828` (93.8%, `code_23828.c`).** Register choice only. The sprite draw at `0x2090c` beside it now matches as `src/draw_2090c.c`, once it uses the HUD units' short-argument `f_1159c` prototype.
- **`0xec0c` (`vm_ec0c.c`).** `f_ec0c` is about 52%; the small functions after it match. `char buf[2] = {0}` reproduces the ROM's copy from RAM `0x603343c`, an SHC initializer constant, so linking it would need that data placed there.

### Random-column item handler

`src/item_1c200.c` covers `0x1c200`–`0x1c708`. The case-2 rejection loop
uses an explicit `&& 1` condition and `continue` body. Both are semantically
neutral here, but together they restore four temporary-register choices in
SHC. The complete 1,288-byte unit is byte-identical after real-address linking.

### Effect setup prefix

`src/effect_209a4.c` retains `0x209a4`–`0x20a32`: 142 compiler-generated bytes
that pass the prefix verifier and the original ROM hash checks. Its following
update and draw routines remain compiler context. Splitting the draft draw
routine's vertical-position expression restores the shared pool layout needed
by the setup function. The updater's tail jump remains unsupported by the
prefix verifier, so it is deliberately excluded from this prefix.

### Time-display matching

`src/time_18708.c` covers `0x18708`–`0x188ac`. Passing the colon graphic as
`(struct frame *)0xa7130` rather than the equivalent `d_a7130` extern symbol
removes two redundant temporary-register moves after the colon calls. This
also restores the stack-argument schedule and shared literal-pool positions.
Both functions and the complete 420-byte unit match; the original ROM hashes
pass after linking it as ordinary C.

## Building

Install the pinned parser once in the toolchain environment.

~~~sh
. tools/env.sh
"$PY" -m pip install --no-deps --only-binary=:all: --require-hashes -r tools/sh2cc/requirements.txt
make split check report
~~~

`make check` (on phrixus or nuada; see [docs/WORKSPACE.md](docs/WORKSPACE.md)) rebuilds the whole program ROM from source, then splits the result back into `2b.u21` and `1b.u22` and compares them against the original EPROM dumps by SHA-1. It also prints how much of the code is in C.

`splits.txt` is the map. Each line gives a start address and what builds that stretch of ROM: `asm`, `c` (with its source file) or `bin`, and each segment runs to the next line's address. The vectors (`0x0`–`0x400`) and everything after the code (`0x313fc` onward, starting with what looks like the RAM-copy table) are included as binary. The code in between is disassembled by `tools/build.py split` into `asm/*.s`. Those files are generated, not committed, and hold real instructions with labels for branch targets and literal pools. Any halfword the assembler can't reproduce exactly, mostly data tables inside the code, falls back to a raw `.short`.

To move a function into C, write the source with the usual `/* rom: ... flags: ... */` first-line header and get it to 100% with the probe. Then add a `c` line for its range to `splits.txt` and run `make split check`. An ordinary `c` range must contain the code and pools emitted by its compiler unit. Calls from retained assembly into fixed-address C are fine. A compiler-generated prefix with shared literals beyond its end can instead use the explicitly verified `c-prefix` mode described below. External names follow a convention the build resolves without any table: `f_2b4e8` is the function at ROM `0x2b4e8` (linked at its RAM address), `d_3afb4` is ROM data at `0x3afb4`, and `g_6060022` is whatever lives at `0x06060022`. Anything else goes in `symbols.txt`. The linker script asserts every segment starts at its ROM address, so a C unit that comes out a different size fails loudly rather than shifting everything after it. Breaking a matched file on purpose (a one-byte change in `src/eeprom.c`, or a wrong address in `symbols.txt`) makes the check fail, which is the point.

`make report` writes an `objdiff.json` and a progress report (`build/report.json`) with [objdiff](https://github.com/encounter/objdiff), the format [decomp.dev](https://decomp.dev) reads. Every asm file is a unit with a target only, labelled at each function start `fn.py` finds. Every C file is a unit whose target is rendered from the ROM, with the C object's function names and the literal-pool words written as their `symbols.txt` symbols, so objdiff pairs the functions and compares relocations as well as bytes. The same `objdiff.json` also opens in the objdiff GUI.

CI (`.github/workflows/build.yml`) runs `make check` and `make report` on every push to `main` and uploads the report as the `tgm2p_report` artifact, which is what decomp.dev picks up. The ROM can't live in the repo, so the job runs inside a private container image, `ghcr.io/masonc15/tgm2p-build`, that holds the two program ROM halves plus the toolchain. `tools/ci/Dockerfile` builds it, with every download pinned by hash to the copies used on nuada. Pull requests from forks can't pull that image, so their builds are skipped. decomp.dev has no platform for arcade games yet; [decomp.dev#50](https://github.com/encounter/decomp.dev/pull/50) adds one, and the project can be registered once that's live.

### Changing the game

`make mod` builds a version of the game that can be changed. It compiles every C source as it stands now and links the program by symbol, so a function can grow, and new functions, files and variables can be added; `make mod MOD=mods/example` builds a small example. The result is a MAME ROM set under `build/mod/roms`. This build is separate from the matching one: it reproduces the game's behaviour (`make mod-check` replays recorded input against the original), not its bytes, and nothing in it counts as coverage. [docs/MODDING.md](docs/MODDING.md) is the guide.

### Verified compiler prefixes

A `c-prefix` entry uses the same start/end boundaries as other segments, but compiles a larger contextual C source. `tools/c_prefix.py` links the complete compiler output at its real address, resolves its symbols, and compares the retained prefix byte for byte against the original ROM. It then follows control flow from the retained function entries and verifies the compiler-generated values of literal loads into the discarded tail. Unsupported indirect jumps, table-address generation, PC-relative delay-slot loads, and unverified control-flow exits fail the build rather than guessing.

Only the verified prefix is packaged into the final object. Its bytes come exclusively from SHC output, never from the ROM comparison buffer; no instruction is patched. A generated assembly wrapper exports the retained C function symbols and includes that compiler-generated byte file. Context-only functions are not exported or counted. The assembly segment after the prefix still supplies its original code and shared pool. Every build repeats compilation and verification, then the ordinary whole-ROM hash checks still apply.

The [DAS match](docs/research/2026-12-12-das-match.md) joins rotation, movement and gravity in a single ordinary C unit at `0x2f68`. The compiler tests still check the shared literals at `0x3d14` and `0x3f0c`. The preview selector and piece drawer in the unit at `0x15f10` now match in full. Both [field renderers](docs/research/2026-12-12-field-draw-match.md) in `src/draw_163fc.c` also link as ordinary C. The compiler tests retain the first renderer’s guarded switch proof and check all nine loads from the shared pool. Each retained object has a `build/obj/*.prefix.json` manifest recording its bounds, source/output hashes, exported functions, and literal dependencies. Objdiff labels these units “verified prefix” and measures only their retained spans.

Run `python -m unittest discover -s tools -p 'test_*.py'` for the prefix rejection tests and coverage-filter tests. Set `PREFIX_COMPILE_TESTS=1` to also compile both real prefixes and test rejection of changed C, changed field layouts, and a corrupted compiler-emitted external literal. Prefix extraction is an incremental bridge, not a substitute for finishing the surrounding unit; replace it with an ordinary `c` segment once the whole unit matches. `src/f_51f4.c` now demonstrates that transition: all four row-handling functions and their shared pool match over `0x51f4`–`0x541c` (552 bytes), so the former prefix is an ordinary `c` unit. The local grid pointer in `f_5390` fixes the order of its first two literal loads.

### Verified middle ranges

A `c-range` map entry retains an exact middle span of a genuine contextual C
unit. Its first-line source header must specify `context-rom: 0x...`, the ROM
address where the complete compiler unit begins. The same conservative
boundary, control-flow, byte-comparison, and external-literal checks apply as
for `c-prefix`; unsupported indirect jumps still fail closed. No compiled
instruction is adjusted. Only the retained function symbols and bytes are
packaged into the final object, and only those map spans count as C.

`src/startup_tail.c` retains `0x1c8c`–`0x20be` (1,074 bytes) from genuine
context beginning at `0x1278`. Preceding and following contextual functions
remain unlinked and uncounted. Eleven external literal loads are verified.
Each retained start gets a unique object, report target, and `.prefix.json`
manifest, even when entries use the same source file. Reports label these
spans “verified range”.

`shared-pool: 0xacdc,0xb36e,0xb39a` names a range start, its final function
and the end of that function's code. The verifier checks the entire range
against ROM, then runs the ordinary range proof up to `0xb36e` and the
single-function code proof up to `0xb39a` on the same object. Both must
read the trailing pool. Their 15 reachable loads account for all nine
aligned longs through `0xb3c0`, the next function. The only other bytes
allowed are the `ff` fill needed to reach four-byte alignment. The manifest
records these internal loads under `shared_pool`, not as external dependencies.

The default verifier rejects every indirect JMP. A source can explicitly
request `literal-tail-calls: 1` before its first-line `flags:` field to prove
a narrow static tail transfer: a 32-bit PC-relative load into r1/r2/r3, at most
four known safe epilogue restores, then JMP with a safe, uniquely owned
delay slot. The complete reachable retained CFG must have a unique
predecessor spine after the load; alternate entries, calls, target-register
writes, and unknown instructions fail. The original compiler ELF must
identify the target literal with a single, nonoverlapping, zero-addend
external `R_SH_DIR32` relocation to the exact canonical function symbol.
Its resolved RAM address and compiler-generated literal must equal the
original ROM. Numeric pointers, invented function names, aliases, local
relocations, and other computed jumps remain unsupported.

Tail targets come from `tail_targets.json`, an explicitly reviewed list of
function entries pinned to the original whole-ROM and reviewed body-span
SHA256s. The loader checks exact symbol/address identity, copied-code bounds,
duplicates and review evidence before returning a map. New targets require
independent retained-C export or assembly-body review. Discovery scans and
generated assembly labels do not authorize tail proofs: for example, a pool
halfword at `0x64ae` looks like BSR and falsely seeds data at `0x64b0`.
Function-count reporting still uses the existing discovery heuristic; the
fixed byte denominator remains unchanged.

By default the proof links only `.text`, so a context's `.rodata` (strings
and initialiser templates) lands after it and any retained load of one of
those addresses fails. A source whose unit data lives in the original RAM data
block can declare `genuine-rodata: 0x...` in its first-line header. Every range
compiled from that file then links the context's single `.rodata` at that RAM
address, and the complete section must equal the ROM copy that the boot copy
table at `0x313fc` places there. A different byte, a shifted address, an
address outside the copied data block, or a context without `.rodata` fails.
The data is only compared, never packaged: the data block keeps its existing
split and no data byte counts as C. The manifest records the section's address,
ROM offset, size and hash under `genuine_rodata`, and `tools/shiftable.py`
relocates retained references through that record. The owner approved this
mode on 2026-11-10 for the settings unit (`0x9c0c`-`0xe74f`, `.rodata` at
`0x6032a3c`); `research/2026-11-10-genuine-rodata-control` holds the
real-data controls.

The startup range has exactly three such proofs. Its manifest records each
function, instruction spine, delay ownership, relocation identity, and
canonical target. Every build recompiles and recomputes these proofs;
saved manifests cannot authorize reuse. Negative tests include original
ELF relocation mutations with unchanged compiler-byte comparison fixtures.

The same proof covers the effect tail in `src/effect_209a4.c` when that
source is compiled as a prefix ending at `0x20a9c` (248 bytes), which the
tests still do. Its r1 target is checked under the same
register-write, dominance, delay, and external-relocation restrictions. The
build itself now links that file as a whole `c` unit, since all three of its
functions match.
Two additional exact ordered SHC epilogues are supported: an r3 form with
argument setup, a byte store and seven restores, and an r1 form with indexed
word setup and two restores. Both end with a uniquely owned r14-pop delay
slot. Every instruction has decoded register and memory effects in the
manifest; alternate entries, reordered instructions, unsupported operations
and target-register changes fail. These forms retain the same original ELF
relocation and exact-byte requirements. Default indirect-JMP rejection is
unchanged. `src/field_7004.c` retains 800 bytes using the r3 form, and
`src/field_81cc.c` adds its 232-byte f8430 tail using the r1 form.

Other verified spans use the unchanged range checks:

| Source | Retained range | Bytes | Context origin |
|---|---|---:|---|
| `src/field_81cc.c` | `0x8314`–`0x8518` | 516 | `0x81cc` |
| `src/field_7004.c` | `0x7004`–`0x7324` | 800 | `0x7004` |
| `src/vm_empty_f292.c` | `0xf292`–`0xf29a` | 8 | `0xf200` |
| `src/vm_empty_f292.c` | `0xf4c6`–`0xf5cc` | 262 | `0xf200` |
| `src/item_8164.c` | `0x8164`–`0x81cc` | 104 | `0x7fa0` |
| `src/gfx_2ab56.c` | `0x2ab56`–`0x2ac4c` | 246 | `0x2a0d4` |
| `src/board_setters_2774a.c` | `0x276e8`–`0x27862` | 378 | `0x276e8` |
| `src/savestats_211a2.c` | `0x211a2`–`0x21206` | 100 | `0x21170` |
| `src/hud_ranges_f958.c` | `0x103d0`–`0x1050e` | 318 | `0xf958` |
| `src/hud_ranges_f958.c` | `0x1050e`–`0x105ba` | 172 | `0xf958` |
| `src/hud_ranges_f958.c` | `0x105ba`–`0x1065e` | 164 | `0xf958` |
| `src/hud_ranges_f958.c` | `0x1065e`–`0x10788` | 298 | `0xf958` |
| `src/hud_ranges_f958.c` | `0x10788`–`0x10942` | 442 | `0xf958` |
| `src/hud_ranges_f958.c` | `0x10942`–`0x10b28` | 486 | `0xf958` |
| `src/hud_ranges_f958.c` | `0x10d94`–`0x11254` | 1,216 | `0xf958` |
| `src/medal_tail.c` | `0x21862`–`0x2190c` | 170 | `0x216d0` |
| `src/board_255dc.c` | `0x25f6e`–`0x26264` | 758 | `0x255dc` |
| `src/board_255dc.c` | `0x2631a`–`0x2635c` | 66 | `0x255dc` |
| `src/task_23f08.c` | `0x245da`–`0x248a8` | 718 | `0x23f08` |
| `src/objfile_248a8.c` | `0x2521e`–`0x2528c` | 110 | `0x248a8` |
| `src/palette_29bf8.c` | `0x29bf8`–`0x29f94` | 924 | `0x29bf8` |
| `src/palette_29bf8.c` | `0x2a08c`–`0x2a0d4` | 72 | `0x29bf8` |

The field-copy prefix has three exported functions and verifies eleven
external literal loads. Its direct two-dimensional scratch-array accesses
produce the original compiler register allocation. Repeating the score
product in its two branches completes the third helper. The middle field
range has three exports and all its literals inside the retained span; task/object/palette
middle ranges include all their own literals. Existing task/object/palette
prefixes still retain their original spans. Unmatched intervening routines
and context-only functions remain assembly and uncounted.

The palette control prefix now retains all eleven functions through
`0x29f94`. An equivalent null-allocation condition and an inert local
conditional restore the original SHC scratch-register choices without
emitting extra instructions. Two short r1 tails target the independently
reviewed retained task-cleanup entry `0x247b0`. The gradient remains unlinked
context, and the separate 72-byte final routine remains exact.

The VM range `0xf4c6`–`0xf5cc` contains fifteen actual empty callbacks,
the sprite routine `f_f518`, and two argument-tail handlers. It adds 202 bytes
beyond the 60 callbacks already in C. Its genuine context includes the
reconstructed `f_f3a2` body, replacing an archived empty stub; the existing
eight callback bytes at `0xf292` still match. All literals are inside the
combined range. The separate `leaf-argument-tails: 1` header requires
`literal-tail-calls: 1` and proves each complete straight-line leaf, bounded
to 22 instructions including the delay slot. It checks private stack cells,
callee-saved registers, special-register effects, known target aliases,
original ELF provenance and reviewed target identity. Defaults and the
existing short and ordered-tail proofs remain unchanged. The sprite callee
consumes low16 coordinates/mode and returns a short ignored by the VM handler;
this is the original machine ABI, rather than a portable prototype claim.

The 104-byte item callback at `0x8164` clears field flags, calls the item
routine and conditionally resets a player byte. It passes the default verifier
with genuine selector and flag-callback context. Those preceding routines
remain unlinked; the adjacent 14-byte tail with a store in its delay slot
remains rejected and uncounted.

The 246-byte palette-fade suffix at `0x2ab56` contains four exact functions:
disable selected fades, pause, resume, and queue a blend task. Genuine complete
fade update/setup context determines its compiler layout. Changing bounded
predecessor loop-counter types/lifetimes recovers all four original entries
and their pool without padding. The unmatched update/setup bodies remain
excluded, including the setup body whose compiler entry is still four bytes
after its nominal ROM address. This suffix passes default verification with
no external literal dependencies or tail-proof opt-in.

The [ROM checksum screen](docs/research/2026-12-12-rom-checksum-match.md) now links all 1,216 bytes as one
C object. The 452-byte sound and bank reader at 0x30880 precedes the
490-byte status display and 274-byte hexadecimal renderer. The display
test still verifies its 13 literal dependencies separately.

Four HUD ranges add 2,318 bytes using the complete genuine 25-function context
at `0xf958`. Every original ELF function entry has its nominal ROM address.
The seven retained functions draw state markers, frame layers and status icons,
compute blinking colors, and render the player HUD. All four ranges pass default
verification. The first range checks one outside literal at `0x105f0`; the other
three use only internal literals. Nearby unmatched register/pool bytes remain
assembly. A compile test explicitly rejects the contaminated `0x105ba` pool
range. Context functions are neither exported nor counted.

The [music selection and fades](docs/research/2026-12-13-music-switch.md) at 0x96ac
complete the 5,560-byte VS unit. The last 1,252 bytes now match and
the optional nonmatching list is empty.

The [first board slot read](docs/research/2026-12-13-first-slot.md) at 0x262cc
completes the 182-byte animation initializer. All 15 functions from
0x255dc to 0x2635c now match in one 3,456-byte C object.

The [list shuffle](docs/research/2026-12-13-list-shuffle.md) at 0x21d94
adds 2,162 bytes. The 2,128-byte producer, its 22-byte copy helper and their
34-byte literal pool match in one ordinary C object.

The [board scroll update](docs/research/2026-12-13-board-scroll.md) at 0x2657c
adds 1,844 bytes. All 21 functions from the scroll update through the
cache update now share a 4,932-byte C object.

The [board strip writers](docs/research/2026-12-13-board-strips.md) at 0x26cb0
and 0x26e18 add 692 bytes. Their original 3,088-byte context is preserved
inside the larger scroll unit.

The [board redraw](docs/research/2026-12-13-board-redraw.md) at 0x26ff0
adds 572 bytes. The original redraw unit covered all 18 functions from
0x26f64 through the cache update, including both strip formats and the
callback dispatcher. Tests retain the five individual proofs.

The [board cache update](docs/research/2026-12-13-board-cache.md) at 0x27862 reads
the same VM register twice, stores the two halves and calls the redraw
wrapper with the lock set. The final 94 bytes of its 2,396-byte C context
include the backward call to 0x26f64.

The [board tile writer](docs/research/2026-12-13-board-tile-writer.md) at 0x274c0
adds 478 bytes. The queue and its writer match the first 910 bytes of
the unit. The dispatcher and pool keep their separate 74-byte proof.

The [ranking-code generator](docs/research/2026-12-13-ranking-code-match.md) at 0x238fc
packs player data into a ring of 16 nodes. The generator, the two rows
of text drawn at 0x23e3e and their pool match all 1,548 bytes together.

The [ranking-code splice](docs/research/2026-12-12-rankcode-splice-match.md) at 0x238a8 links all
84 bytes as a separate C object. It writes five links into a table of
16 nodes. Its pool ends exactly at the ranking-code generator.

The [palette blend](docs/research/2026-12-12-palette-blend-match.md) and task setter link together
as an 884-byte C object starting at 0x2ac4c. The original setter-only
case remains a test fixture.

Seven board setters at 0x2774a add 134 bytes with genuine callback,
toggle and cache bodies supplying context. The tests authenticate 14
external literals. The earlier shortened cache context remains a test
fixture. The complete unit now includes the exact cache update.

The EEPROM statistics reset and counter at `0x211a2` add 100 bytes using
complete genuine checksum, writer, reader and status context. Computing each
writer offset into a scoped initialized short local naturally restores shared
pool placement. Integer address subtraction and the actual EEPROM byte-buffer
ABI preserve the original calls. Only reset and counter are exported; all eight
external literals pass default verification. The checksum and shifted status
functions remain excluded.

The menu lookup at `be04` now retains36 exact C bytes from the real menu
context. VS helpers at `881a`–`88fe` and `95b8`–`96ac` retain472 exact bytes
from the complete setup, match and BGM context. Original entry boundaries,
exports and19 field literal loads pass default verification. Independent
review confirms the task argument, palette reads and shared picker branches.
All shifted contextual routines remain excluded. With these changes, verified
coverage is121,582/200,698 bytes (60.58%); the original ROM hashes and127 tests pass.

`f_837a` returns a full 32-bit 16.16 gravity value. Its declaration now uses
`long`: ROM caller `f_667c` examines the high word and passes the full value
onward. A real compiled-caller test shows that a short declaration loses
1G and 20G values. The corrected declaration emits the same verified bytes.

The save checksum `131e8`–`1326c` and dirty setter `13378`–`13380` now add
140 verified C bytes using complete genuine 668-byte writer/reader context.
Independent compiler ELF, ROM CFG, ABI, literal and byte checks pass; the
unmatched writer and reader remain excluded. Canonical coverage is
121,722 / 200,698 bytes (60.65%), with 130 tests passing and original ROM hashes
unchanged. The existing tail registry now has nine independently reviewed
entries, including already-C `f_20250`; that prerequisite adds no C bytes.
Literal 100% remains unfinished.

The field flag/counter helper `907c`–`9098` adds28 verified C bytes from
clean genuine context. Its inline selector consumes the input address for
actual field selection, matching the original signed-short multiplication;
independent exhaustive byte/event checks pass. Unmatched contextual routines
remain excluded. Checkpoint16 coverage was121,750 / 200,698 bytes (60.66%), with131
compiler/permuter tests passing and original ROM hashes unchanged.

At checkpoint 17 the board queue callback `27310`–`2733a` adds42 verified C bytes from a new
genuine four-function reconstruction. Independent semantic traces and a fresh
compiler review confirm the five full32-bit queue arguments and the call to
original helper274c0. The producer, tile writer and dispatch context remain
uncounted at that checkpoint. Coverage was 121,792 / 200,698 bytes (60.68%), with133 tests
passing, no skips, and all original ROM hashes unchanged. No verifier mode
was added; literal100% remains unfinished.
Checkpoint18 aligns the producer descriptor-address formal with the retained
VM caller and adopts the reviewed consumed selector snapshot and postcall
boolean. The unretained producer now differs by34 bytes. All176 finite full
producer traces agree using the actual ROM writer and division runtime;
strict matching is still required. Both clean builds and133 tool tests with native checks enabled
pass. Detailed source/test pins and preserved interim receipts are in
`tools/shc_probe/cases/session_checkpoint18/`; this checkpoint adds zero C bytes.

## Layout and tools

Builds run on phrixus (toolchain in `~/tgm2p`) or nuada (`/drive2/tgm2p`). Each toolchain root holds the SHC compilers, wibo, `rof2elf`, objdiff-cli, the permuter, the Python venv and Ghidra 12.1.4. [docs/WORKSPACE.md](docs/WORKSPACE.md) covers both hosts; `. tools/env.sh` sets up a shell and `make status` prints where things stand.

- `tools/mod.py build|check` is the mod build behind `make mod` and `make mod-check`; `tools/srcunit.py` turns a compiled source into a unit linked by name, and `tools/shiftable.py build --source` links them ([docs/research/2026-11-17-mod-build.md](docs/research/2026-11-17-mod-build.md)).
- `tools/interleave.py` joins the two EPROM halves into `build/prog.bin` and splits a rebuilt image back apart, checking SHA-1s.
- `tools/fn.py` prints annotated listings with function extents and literal pools, and `--scan` classifies every call target.
- `tools/cuts.py` lists the smallest ranges that can move into C on their own: runs between function starts that no pc-relative load, branch or `bsr` crosses. `--opt-only` skips units with unoptimized code, `--c` includes the ones already in C.
- `tools/shc_probe/funcscore.py <case.c>` compiles a case and scores each function against the ROM by itself, with pool loads compared by value, so functions can be matched in the context of the ones before them. `--diff NAME` prints a listing.
- `tools/shc_probe/alignscore.py <case.c> <func> [-r] [-v]` scores one function by aligning its instructions with the ROM's instead of comparing position by position, so one extra instruction doesn't count everything after it as wrong. `-r` ignores register numbers, which separates a register-allocation miss from a structural difference; `-v` prints the differing runs.
- `tools/nprobe.sh [probe.py args]` syncs `tools/` to nuada and runs the probe there, for example `tools/nprobe.sh --cases opt_188ac` or `tools/nprobe.sh --diff v5.0r32 --cases opt_8518` for a side-by-side listing. `--dir` points it at another directory of cases, which is handy for trying a few dozen generated variants of one function at once.
- `tools/shc_probe/shcc.sh` compiles one file with one SHC build under wibo and converts it with `rof2elf`.
- `tools/ghidra/` holds the headless scripts: memory map setup, seeding functions from `tools/seeds.py`, and exporting per-function decompiled C.
- `tools/mame_cov.lua`, `tools/run_cov.sh` and `tools/tracecov.c` capture MAME trace windows for execution coverage, streamed through a FIFO.
- `tools/m2c_fn.py 0x188ac field_clear_flag` turns a ROM function into GNU-as SH-2 assembly and runs [m2c](https://github.com/matt-kempster/m2c)'s `sh2` target on it for a first-draft C. It comments out SHC's MACL save and restore, which m2c doesn't model, and `--asm` prints the assembly alone.
- `tools/perm_setup.py <case> [func] [--cases DIR]` turns a probe case into a [decomp-permuter](https://github.com/simonlindholm/decomp-permuter) directory under the toolchain's `perm/`. The permuter keeps only the function it's permuting, so `compile.sh` splices the case's other functions back in around it. That preserves SHC's shared literal pools and its unoptimized register state. Target functions and relocations are assembled at their original ROM addresses through `objdiff_case.py`, not copied from the nonmatching candidate's layout. `perm_objdump.py` scores only the requested function's symbol span using explicit start/stop addresses: plain `--disassemble=SYMBOL` on SH binutils also prints earlier relocations, which corrupts the permuter's first disassembled row. Keep the full surrounding C context when a function shares pools with later functions. Use a new `--dir` to regenerate an old setup without losing its candidates. The permuter has no SuperH support upstream, so the toolchain's `decomp-permuter` checkout carries `tools/permuter-sh2.patch`. The rotation positive control scores 0 over 323 rows despite its unmatched DAS tail. Run `PERM_SETUP_TESTS=1 python -m unittest discover -s tools -p test_perm_setup.py` for the target-address, relocation, ROM-relink, and isolated-scoring regression checks.
- `tools/scratch.py <src.c> <start> <end> <func> "<flags>"` creates and compiles a scratch on a private decomp.me instance (on nuada, at `/drive2/tgm2p/decomp.me-local`, with `decompme/decomp.me-saturn-shc.patch` applied). The target is rendered from the exact ROM bytes, with pool words that hold a `symbols.txt` address written as that symbol, so a matching source scores 0.
- `refs/` (gitignored) holds reference material: the 1997 Hitachi SH C compiler manual (with a text dump), the SH-1/SH-2 programming manual, the SH7604 hardware manual, the SuperH assembler manual, and MAME's `psikyosh` driver source.
- `decompme/` holds the patch that adds this compiler to decomp.me's Saturn platform, submitted as [decomp.me#2115](https://github.com/decompme/decomp.me/pull/2115), along with the PR text and `decompme/NOTES.md`. `compilers-saturn-shc.patch` is the unused two-PR fallback.
