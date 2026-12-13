# TGM2+ matching decompilation goal

## Full code match · 2026-12-13

**200,698 / 200,698 (100.000000%)** with zero assembly ranges and both original
EPROM hashes. The final gain adds 528 bytes for the forward copy and two shifts,
plus 298 bytes for alignment, short remainder and logical right shift. The
62-byte string comparison beside that interval was already counted. All
1,638 original runtime bytes now pass [independent checks](RUNTIME_EXCEPTIONS.md).
The denominator is unchanged. All 731 functions match and all 165 objdiff
units are complete.

The project uses unmodified SHC plus [sh2cc 1.3.0](docs/SH2CC.md), a pinned
compiler developed here for boot, private calling conventions and the inline
multiply. See the [verification record](docs/research/2026-12-13-runtime-shifts.md)
for coverage boundaries, behavioural checks and reproduction steps. See
[modding](docs/MODDING.md) for building changed code. Entries below are
historical checkpoints.

## Effect sprite f_20a9c matches — 2026-11-20

Coverage increased **158,556 → 158,692 / 200,698 C bytes, 79.0023% →
79.0700%** (+136 bytes). 40,368 non-exempt bytes remain to the
199,060-byte goal. `src/effect_209a4.c` changes from a c-prefix to an
ordinary `c` unit for 0x209a4-0x20b24 and covers f_20a9c. It uses the short
`f_1159c` prototype that fixed f_2090c, and f_20a9c scales its column
parameter (`x *= 8;`) before taking the shake pointer, which gives the ROM's
prologue order. `make split check report` passes both chip hashes, all 377
tool tests pass with `PREFIX_COMPILE_TESTS=1`, `make shiftable` is identical
to the ROM, `make mod-check` plays the replays like the original, and
`make shiftable NONMATCHING=1` with `tools/replay_check.sh --pin-idle` is
identical over attract 12,000 and gameplay 24,000 frames. Details:
[docs/research/2026-11-20-effect-sprite-20a9c-match.md](docs/research/2026-11-20-effect-sprite-20a9c-match.md).

## Cell sprite f_2090c matches — 2026-11-20

Coverage increased **158,404 → 158,556 / 200,698 C bytes, 78.9265% →
79.0023%** (+152 bytes). 40,504 non-exempt bytes remain to the
199,060-byte goal. f_2090c (0x2090c-0x209a4) is now its own `c` unit,
`src/draw_2090c.c`. The fix is the callee prototype: with the HUD units'
`f_1159c(long, short, short, unsigned char, short)` and a `short` row, SHC
passes the row unnarrowed and sums it in r0 as the ROM does. The int prototype
of the neighbouring effect units costs 22 bytes. Its pool sits after its own
`rts`, outside both neighbours' shared pools, so it is a separate unit. The
same change brings f_20a9c in `src/effect_209a4.c` from 26 to 4 differing
bytes (a prologue constant order), not admitted. `make split check report`
passes both chip hashes, all 377 tool tests pass with
`PREFIX_COMPILE_TESTS=1`, `make shiftable` is identical to the ROM,
`make mod-check` plays the replays like the original, and
`make shiftable NONMATCHING=1` with `tools/replay_check.sh --pin-idle` is
identical over attract 12,000 and gameplay 24,000 frames. Details:
[docs/research/2026-11-20-cell-sprite-2090c-match.md](docs/research/2026-11-20-cell-sprite-2090c-match.md).

## Board toggle f_277d0 matches — 2026-11-19

Coverage increased **158,258 → 158,404 / 200,698 C bytes, 78.8538% →
78.9265%** (+146 bytes). 40,656 non-exempt bytes remain to the
199,060-byte goal. f_277d0 (0x277d0-0x27862) joins `src/board_setters_2774a.c`,
whose verified span grows to 0x276e8-0x27862. A `short id` copy of `t->w8`
before indexing and an `!t->w8` empty test give the ROM's r6 scaling and
r3 call address. The non-matching packet shrinks to
`board_setters_27862.c`. `make split check report` passes both chip hashes,
all 377 tool tests pass with `PREFIX_COMPILE_TESTS=1`, `make shiftable` is
identical to the ROM, `make mod-check` plays the replays like the original,
and `make shiftable NONMATCHING=1` with `tools/replay_check.sh --pin-idle`
is identical over attract 12,000 and gameplay 24,000 frames. Details:
[docs/research/2026-11-19-board-toggle-277d0-match.md](docs/research/2026-11-19-board-toggle-277d0-match.md).

## Speed/level f_7658 matches — 2026-11-19

Coverage increased **157,492 → 158,258 / 200,698 C bytes, 78.4721% →
78.8538%** (+766 bytes). 40,802 non-exempt bytes remain to the
199,060-byte goal. f_7658 (0x7658-0x7956) matches, so `src/speed_7956.c`
becomes a whole `c` unit for 0x7658-0x7c08 and `speed_7658.c` leaves the
non-matching track. A labelled dead `if (0) p->w328 = 65535;` ranks the
0xffff constant ahead of the #2 web, and splitting the level test after its
second term with a labelled dead `if (0) f_2e6fc(15);` between the levels
gives the ROM's r3/r2/r1 scratch temporaries. `make split check report`
passes both chip hashes, all 377 tool tests pass with
`PREFIX_COMPILE_TESTS=1`, `make shiftable` is identical to the ROM, `make
mod-check` plays the replays like the original, and `make shiftable
NONMATCHING=1` with `tools/replay_check.sh --pin-idle` is identical over
attract 12,000 and gameplay 24,000 frames. Details:
[docs/research/2026-11-19-speed-level-7658-match.md](docs/research/2026-11-19-speed-level-7658-match.md).

## Rank screen f_14f1c matches — 2026-11-19

Coverage increased **157,004 → 157,492 / 200,698 C bytes, 78.2290% →
78.4721%** (+488 bytes). 41,568 non-exempt bytes remain to the
199,060-byte goal. f_14f1c (0x14f1c-0x15104) joins `src/rank_tail_149b4.c`,
whose two verified spans merge into 0x14bce-0x152d4. A labelled dead
`if (0) done = 160;` before `f_2af5e(160, 16, d_67d90);` ranks the 160
constant's web ahead of `done` and `i`, the ROM's r11/r10/r9 homes.
`rank_14f1c.c` leaves the non-matching track. `make split check report`
passes both chip hashes, all 377 tool tests pass with
`PREFIX_COMPILE_TESTS=1`, `make shiftable` is identical to the ROM, `make
mod-check` plays the replays like the original, and `make shiftable
NONMATCHING=1` (sha1 698b1877) with `tools/replay_check.sh --pin-idle` is identical over
attract 12,000 and gameplay 24,000 frames. Details:
[docs/research/2026-11-19-rank-screen-match.md](docs/research/2026-11-19-rank-screen-match.md).

## Field setup f_12e2 matches — 2026-11-19

Coverage increased **156,910 → 157,004 / 200,698 C bytes, 78.1821% →
78.2290%** (+94 bytes). 42,056 non-exempt bytes remain to the
199,060-byte goal. f_12e2 (0x12e2-0x1340) joins the c-prefix of
`src/startup_setup_1278.c`. Its default branch reads x through an embedded
`(p = &d_36304[id])->x`, and a labelled dead `if (0) f->w314 = g_6064880;`
keeps the flag web live so the shared `&d_36304[id + 2]` temporary takes
p's r5, the ROM's unfilled delay slot. `field_setup_12e2.c` shrinks to
`field_setup_1340.c` (f_1340) on the non-matching track. `make split check
report` passes both chip hashes, all tool tests pass with
`PREFIX_COMPILE_TESTS=1`, `make shiftable` is identical to the ROM, `make
mod-check` plays the replays like the original, and `make shiftable
NONMATCHING=1` (sha1 ac5172da) with `tools/replay_check.sh --pin-idle` is
identical over attract 12,000 and gameplay 24,000 frames. Details:
[docs/research/2026-11-19-field-setup-12e2-match.md](docs/research/2026-11-19-field-setup-12e2-match.md).

## Rank screens f_14d50 and f_15104 match — 2026-11-19

Coverage increased **155,986 → 156,910 / 200,698 C bytes, 77.7218% →
78.1821%** (+924 bytes). 42,150 non-exempt bytes remain to the
199,060-byte goal; the goal is still open.

f_14d50 and f_15104, two of the three near-identical rank result screens in
the 0x149b4 unit, now compile byte-identical at their ROM addresses with no
dead `if (0)` lines. `src/rank_tail_149b4.c` retains them as verified ranges
0x14bce-0x14f1c (f_14bce plus f_14d50) and 0x15104-0x152d4. The old
`if (0) g_6079538 = 10;` ranking hint in the context body is gone. The
forms that matter are a `done` test inside the polling loop (the wait for
`g_6064750`, the ten-frame fade and the return sit inside `if (done)` rather
than after `while (!done)`), `short timer` counting down with
`else done = 1;`, an `int j` fade counter compared as `(short)j < 10`, and
the frame pointer for `f_185f0` held in a `struct frame *fr` local. The
local fixes the last 4-byte swap of the 160 load. f_14f1c, the third
screen, is 8 bytes off: the same source plus `i = i + 1;` in its first loop
leaves only #160 and the `i`/#10 register pair rotated. `rank_14d50.c` and
`rank_15104.c` shrink to `rank_14f1c.c` (0x14f1c-0x15104) and
`rank_152d4.c` (0x152d4-0x15794) on the non-matching track; both pass
difftest over 500 trials. `make split check report` passes both chip
hashes, all 377 tool tests pass with `PREFIX_COMPILE_TESTS=1`, `make
shiftable` is identical to the ROM, `make mod-check` plays the replays like
the original, and `make shiftable NONMATCHING=1` (sha1 2f817e76) with
`tools/replay_check.sh --pin-idle` is identical over attract 12,000 and
gameplay 24,000 frames. Details:
[docs/research/2026-11-19-rank-screen-match.md](docs/research/2026-11-19-rank-screen-match.md).

## Line-clear unit matches — 2026-11-19

Coverage increased **153,868 → 155,986 / 200,698 C bytes, 76.6664% →
77.7218%** (+2,118 bytes). 43,074 non-exempt bytes remain to the
199,060-byte goal; the goal is still open.

`src/field_51f4.c` is the compiler unit 0x51f4-0x61d0, from the row tests
through the line-clear handler f_57d4, the line-collapse step f_5b80 and the
randomizer helpers f_601a, f_608c and f_60e8. Every function compiles
byte-identical at its ROM address, with no dead `if (0)` lines, so one `c` row
replaces the old 0x51f4 `c`, 0x541c `c-prefix` and 0x601a `c-range` rows and
the 0x57d4 asm row. f_57d4's last 13 bytes were pool displacements caused by
f_5b80's size and went away when f_5b80 matched. f_5b80 needed the row copy
written with `(y + 1) * f->width` rather than a `next` local, the owner's
piece kind read into an `unsigned char` inside the `g_6064880 & 4` test, the
position as `union fixed pos[2]`, and the time bonus without a `remain`
local. `make split check report` passes both chip hashes, all 377 tool tests
pass with `PREFIX_COMPILE_TESTS=1` (the settings prefix test, stale since the
settings unit, now passes the options its rows use), `make shiftable` is
identical to the ROM and `make mod-check` plays the replays like the
original. `allclear_57d4.c` and `field_5b80.c` are retired from the
non-matching track, and `make shiftable NONMATCHING=1` (sha1 ddc315d2) with
`tools/replay_check.sh --pin-idle` is identical over attract 12,000 and
gameplay 24,000 frames with no frame missed. Details:
[docs/research/2026-11-19-line-clear-unit-match.md](docs/research/2026-11-19-line-clear-unit-match.md).

Next in this file: f_61d0, f_667c and f_67f4 (0x61d0-0x7004), which call
f_601a and f_60e8 with `bsr` and belong to the same unit.

## Settings unit matches — 2026-11-18

Coverage increased **139,096 → 153,868 / 200,698 C bytes, 69.3061% →
76.6664%** (+14,772 bytes). 45,192 non-exempt bytes remain to the
199,060-byte goal; the goal is still open.

`src/settings_reset_9c0c.c`, the whole test-mode and settings unit
(0x9c0c-0xe74f), compiles every function byte-identical at its ROM address
except f_a608 (31 bytes), and its `.rodata` matches the ROM copy, so it is
linked with `genuine-rodata: 0x603290c`. New retained rows: 0xa226-0xa608, 0xacdc-0xb36e,
0xb3c0-0xbd8a, 0xbe28-0xd28c, 0xd394-0xe3b8 and 0xe3e0-0xe520, and
0xbd8a now comes from the same source. Three full-frame epilogues
ending in a tail call to f_2b4e8 needed new exact long-tail forms D-F in `tools/c_prefix.py`, and
f_a226's exit into the boot ROM reset at 0x686 is proven by form G and a new
SHA-pinned `boot_entries` list in `tail_targets.json` (header flag
`boot-rom-tails: 1`), with tests in `tools/test_long_tail.py` and
`tools/test_tail_targets.py`. `make split check report` passes both
chip hashes, all 377 tool tests pass, `make shiftable` is identical to the
ROM and `make mod-check` plays the replays like the original. Five
non-matching units these ranges replace are retired and `settings_a226.c`
becomes `settings_a608.c` with f_a608 alone; `tools/nonmatching_check.py`
passes it, and `make shiftable NONMATCHING=1` (sha1 06eb895f) with
`tools/replay_check.sh --pin-idle` is identical over attract 12,000 and
gameplay 24,000 frames with no frame missed. Details:
[docs/research/2026-11-18-settings-unit-match.md](docs/research/2026-11-18-settings-unit-match.md).

Still open in this unit: f_a608 (1,748 bytes), whose stack slots and one
register rotation still differ, and the 38-byte pool at 0xb39a.

## Another verified coverage increase — 2026-10-13

Accepted 70 additional bytes at [26f64,26faa). The combined 140-byte retained
interval includes both whole redraw wrappers and their shared pool. Coverage
increased **137402 → 137472 / 200698**, **68.462067% → 68.496946%**
(+0.034878 percentage points). 61588 non-exempt assembly bytes remain.

Consumed register locals, an explicit signed-word product, and the actual bank
column indexed lvalue recover the original offset allocation and word load.
Unchanged strict proof, isolated/canonical ROM checks, 291 native-enabled tests,
two cold whole-ROM replays, independent relink, and live publication pass.
See [accepted helper](docs/research/2026-10-13-redraw-current-match.md) and
`research/2026-10-13-next-gain/cold/receipt.json`.

The 94-byte startup helper remains excluded. Native round6 authenticates the
operand-mask effect linking the five residuals; round7 rules out the proposed
late renaming metadata path. Next investigate a genuine false-address graph
that changes placeholder allocation without changing the true pointer or roots.
Earlier percentages below are historical.

## Verified coverage increase — 2026-10-13

Accepted70 bytes at[26faa,26ff0), including the complete redraw-lock wrapper and
shared pool. Coverage increased137332→137402 /200698,68.42718911000608%→
68.46206738482695% (+0.034878274820875146 percentage points).61658 non-exempt
assembly bytes remain; full matching remains incomplete. Wide incoming arguments
calling a narrow-argument callee recover the genuine12-byte spill frame.

Unchanged strict proof, isolated/canonical ROM checks,289 native-enabled tests,
two independent cold whole-ROM replays and original ROM hashes pass. See
[accepted change](docs/research/2026-10-13-redraw-lock-match.md) and
`research/2026-10-13-wrapper-parameters/cold/receipt.json`.
The94-byte startup helper has a reproducible5-difference research candidate and
an authenticated PEP arithmetic-copy gate; it remains excluded. Earlier zero-gain
entries below are historical, not current coverage.

## Percentage audit requested by user — 2026-10-13

The preceding source-recovery continuation did not advance verified coverage.
This follow-up audited the compiled archive and tested smaller admission targets,
but also admits **0 bytes:137332/200698 =68.42718911000608%, +0 percentage points**.
The requested percentage increase remains unresolved. All231 accepted inputs and
30 compiler inputs are unchanged; fresh `make split check report`, both EPROM
hashes and full program identity pass. No new cold replay/full suite or gain
publication was performed for rejected candidates.

The archive audit found no overlooked exact unresolved function among4016distinct
linked contexts. Startup-pointer, text-loop, wrapper-pool and settings-pool
controls have explicit failing receipts. Future controls must address the actual
compiler pointer/block graph or source/link partition; repeating these source
forms is not justified. See [percentage audit](docs/research/2026-10-13-percentage-audit.md)
for precise failures and the next94-byte startup admission hypothesis. This is
research evidence, not percentage progress or a completion claim.

## Reviewed resumed source-recovery round — 2026-10-13

Fresh canonical `make split check report` passes both original EPROM SHA-1s and
full program SHA-256. Coverage before and after is **137,332 / 200,698 =
68.42718911000608%**: **+0 bytes, +0 percentage points**. The objdiff report stores
68.427185% at its numeric precision. **61,728 non-exempt bytes remain**, plus the
unchanged1,638 approved runtime bytes. The matching objective remains active.

Exactly two isolated GPT-6.1 Sol assignments were reviewed. Spawn/cell context
used2new launches; graphics used5. Conservative24-launch limits were used after
archive discovery. Parent launched no research compilers and alone reviewed
integration eligibility. No candidate passed nominal raw equality, so no
canonical source, split, compiler, proof, or coverage change was integrated.

Recovered a genuine seven-function graphics unit covering the unresolved
3,476-byte owner. Prior apparent drafts used excluded synthetic stubs. Parent
ROM review corrected row-writer stack argument order and widths; real SH2
execution agrees with the ROM and independent ordered-write model for96cases
in each of2compiled contexts. This validates only the sampled helper behavior.
The whole draft remains unmatched. Spawn row-copy controls worsened fixed-address
residuals despite a better diagnostic score and were stopped after2launches.

Parent independently reproduced8GNU links, authenticated22ROM ABI instruction
guards, and reauthenticated all231accepted inputs,30compiler inputs and9host
tools against the last accepted cold receipt. No new full suite or cold replay
was warranted for unintegrated research, and no new dashboard gain was published.
See [round review](docs/research/2026-10-13-resumed-source-recovery.md).

Next: graphics first-body storage/loop lifetimes (28-byte ROM frame versus24-byte
draft), or authenticate67f4 queued-row offset widths before one new source control.
The frontier routes now index these real drafts and prior negatives; canonical
source_candidates alone must not be used to infer an absence of prior research.


## Authorized round 1 (Claude Code primary) — 2026-10-11

On 2026-10-11 the user asked a Claude Code session on the Mac (boreas) to follow
this workflow and continue toward completion. That session is now the primary agent;
it alone integrates. It runs exactly two isolated research agents per round, each
with one falsifiable hypothesis, its own research directory and a hard total of 24
compiler executable launches. No nested agents, no brainstorming.

Fresh baseline before the round (canonical make split check report under the import
lock, 04:20 EDT): both ROM hashes exact; report 137,332 / 200,698 = 68.427185%.
61,728 non-exempt bytes remain.

Targets were chosen from build/frontier.json as the two largest unresolved ranges
with no source candidates and no parked route:

- r1_61d0: [0x0061d0,0x007004), 3,636 bytes; continuation of the predecessor TU;
  research/2026-10-11-r1-61d0/.
- r1_2657c: [0x02657c,0x027310), 3,476 bytes; fresh TU start, file-order drafting;
  research/2026-10-11-r1-2657c/.

Later the same morning the user raised the cap to 100 compiler launches for drafting
assignments (AGENTS.md, docs/DECOMP_WORKFLOW.md); both round-1 agents were told.
Near-miss and parked-route hypotheses keep 24.


## Reviewed conversion-lifetime round — 2026-10-10

Exactly two GPT-6.1 Sol agents completed separate bounded assignments:
DAS24/24 actual SHC executable launches; palette counter22/24. Parent
verifiers pass and independent GNU linking reproduces all four archived contexts.
DAS lifetime maps are identical; final GEN native authentication fails and is
explicitly excluded. Palette narrowing adds EXTS.W and moves the setter+2
without changing pointer allocation. Neither supports an admissible new source
control. Parent indexed215 prior text-helper negatives without compiling.

Coverage remains137292/200698 (68.407258667%): +0bytes, +0percentage points.
All229 accepted build inputs,30 compiler inputs and9 host tools reauthenticate.
Goal ACTIVE;61768 non-exempt bytes remain. No fresh suite/cold replay/dashboard
increase is claimed.

Continue exactly two isolated GPT-6.1 Sol agents per reviewed trial, each with
a concrete hypothesis, prior negatives, frozen identities and24 total executable
launches at most. Parent alone integrates strict matches. Reopen these owners
only with the native stage/pool/consumer evidence recorded in frontier routes;
otherwise choose different unresolved work. No brainstorming.
See [round review](docs/research/2026-10-10-conversion-lifetime-round.md).


## Reviewed controller and setup round — 2026-10-10

Exactly two GPT-6.1 Sol agents completed isolated controller-graph and VS-setup
semantic investigations with zero SHC launches each (24-launch caps). Parent
verifiers pass; independent GNU linking reproduces all six archived contexts.
The controller graph is correctly attributed to the153-difference candidate,
not146. No predicted source change follows from the unchanged drawing graph.
VS setup agrees across480bounded states per candidate; parent tile writer
agrees across240states with real division helpers. No source correction is
supported in those domains.

Coverage remains137292/200698 (68.407258667%): +0bytes, +0percentage points.
All229 accepted build inputs,30 compiler inputs and9 host tools reauthenticate.
Goal ACTIVE;61768non-exempt bytes remain. No new production suite, cold replay
or dashboard coverage entry is claimed.

Next select another unresolved owner. Reopen these targets only with the
specific native definition/discovery or semantic-counterexample evidence in
updated frontier routes. Continue the reviewed two-agent policy and parent-only
integration, preserving the full completion contract.
See [round review](docs/research/2026-10-10-controller-setup-round.md).

## Reviewed lifetime and graph round — 2026-10-10

Exactly two GPT-6.1 Sol agents completed separate bounded assignments: rank
record-pointer lifetime17/24 compiler executable launches; score graph0/24.
Parent independently verified both packets. Direct record reads collapse through
CSE to identical code; score graph controls supply no admissible source prediction.
Parent HUD tracing used15/24 launches; native replay authentication remains
incomplete and is recorded as a limitation, not a match.

Coverage remains137292/200698 (68.407258667%): +0bytes and +0percentage points
this round. The earlier accepted202-byte gain is preserved. All229 accepted
build inputs,30 compiler inputs and9 host tools reauthenticate. Goal ACTIVE;
61768 non-exempt bytes remain. No fresh cold replay or dashboard increase claimed.

Use exactly two isolated GPT-6.1 Sol agents per reviewed trial, each with a
falsifiable hypothesis, prior negatives, frozen identities and a hard24-launch
total. Parent alone integrates strict matches. Move to another unresolved owner
unless new native typed-tree/web evidence reopens these targets. No brainstorming.
See [round review](docs/research/2026-10-10-lifetime-graph-round.md).

## Reviewed predicate and semantic round — 2026-10-10

The two isolated Sol assignments completed: rank address predicate13compiler
executable launches, save reader0, both below24. Parent independently verified
both packets. One ordinary structure-member control changes the measured GEN
predicate and emits explicit address arithmetic, but drawing moves two bytes
late and its202-byte suffix fails exactness. No integration was eligible.

The field control passes276bounded rank cases. Save reader candidates agree
with ROM on376states; parent weighted-item audit agrees on379states(377returns,
two bounded step limits). No additional semantic source defect was found.

Coverage remains137292/200698(68.407259%), +0bytes and +0percentagepoints this
round;61768non-exempt bytes remain. Goal ACTIVE. Next inspect the record-pointer
lifetime/spill in captured MDL before a new producer source control.
See [review and replay evidence](docs/research/2026-10-10-predicate-semantic-round.md).

## Reviewed compiler-mechanism trial — 2026-10-10

Exactly two GPT-6.1 Sol agents completed isolated investigations: f238a8 used
16 compiler executable launches, f238fc used4, both within24. Parent independent
verification passed. No source control was justified by either compiler trace.
GEN forms the rank zero-store indexed address before store-template selection;
node-splice offsets occupy R6 and GEN scratch ranking chooses R2.

Parent controlled execution also found and corrected an erroneous rank fallback
in the excluded producer draft:276 controlled cases pass after removing k=1,
versus110 old-draft failures. The ordinary correction still fails byte admission
and remains research-only. Future producer work must preserve this correction.

Coverage stays137292/200698 (68.407259%): zero new bytes and zero percentage-point
gain this round. The accepted202-byte earlier trial gain remains intact.
All229 accepted frozen build inputs and pinned tools reauthenticate.
Goal ACTIVE;61768 non-exempt bytes remain. No new full suite/cold replay or
dashboard publication for research-only changes.
See [the reviewed evidence and next hypotheses](docs/research/2026-10-10-rank-semantics-gen-trial.md).

## Reviewed follow-up trial — 2026-10-10

Coverage remains **137,292 / 200,698 (68.407259%)**: zero new matching bytes
and zero percentage-point gain this round. Both Sol investigations and the
parent counter controls are verified and stopped at their recorded bounds.
The producer signed-address graph changed as predicted, but its drawing entry
moved; the node-splice address control was byte-identical and was stopped.
Next: investigate producer zero-store instruction selection and, separately,
node-splice base-copy lifetimes. See [docs/research/2026-10-10-rank-followup-trial.md](docs/research/2026-10-10-rank-followup-trial.md).
The goal remains ACTIVE; all 61,768 non-exempt bytes remain in scope.

## Accepted bounded-trial result — 2026-10-10

The two GPT-6.1 Sol investigation streams and parent synthesis produced an accepted
202-byte drawing match at [0x23e3e,0x23f08). Current authenticated coverage is
137,292 / 200,698 = 68.407259%, up from137,090 by0.100649 percentage points.
61,768 non-exempt bytes remain; the1,638 runtime exception is unchanged.
All278 tests passed, both independent cold replays reproduced the pinned ROMs,
and canonical make split check report passed. No producer-context bytes counted.
The goal stays ACTIVE. See [docs/research/2026-10-10-rankcode-drawing-match.md](docs/research/2026-10-10-rankcode-drawing-match.md) and
research/2026-10-10-draw-integration/ACCEPTED.json for evidence.

## Authorized parallel trial — 2026-10-10

The active goal remains matching every non-exempt byte: 199,060 / 200,698
linked C bytes (99.183848%), with only the existing 1,638 runtime assembly
bytes exempt. The verified baseline is 137,090 / 200,698 (68.306610%);
61,970 non-exempt bytes remain. Historical checkpoints below are archival.

The user superseded solo work with a bounded trial of exactly two GPT-6.1 Sol
subagents. No brainstorming or nested delegation. Each agent gets a different
unresolved routine, prior negatives, a falsifiable hypothesis, an isolated
research directory, and a hard total limit of 24 compiler invocations including
baselines and captures. Stop if the mechanism does not change.

- sol_score_lifetimes: f7658 sequential scalar lifetime reuse;
  research/2026-10-10-sol-score-lifetimes/.
- sol_rank_producer: f238fc producer reconstruction and 32-byte-early f23e3e;
  research/2026-10-10-sol-rank-producer/.

Agents may write only their assigned research directories. The primary agent
reviews evidence, controls canonical integration under the existing lock,
requires strict raw-byte proofs, whole-ROM checks and two cold replays, and
publishes the dashboard only after an accepted increase. Measure trial value
by accepted bytes and reproducible actionable discoveries, not compile volume.
Review this trial before any further delegation round. Nuada remains the
canonical compiler/tracing host; the coordinating session runs on Nephele.

## Historical goal log

The Codex goal is to inspect TGM2+ on nuada and reach literal 100% verified
matching decompilation. The current delegation policy is recorded above; older solo directions below
are historical. Do not use the brainstorming skill. Every integrated byte must come from the supported compiler;
the original ROM SHA-1 checks must continue to pass.

Canonical remote project: `/home/colin/workspace/tgm2p-decomp` on `nuada`.
Local working copy: `tgm2p-decomp/` in this workspace.
Toolchain: `/drive2/tgm2p` on nuada.

The existing project documents 1,638 compiler-runtime assembly exception
bytes in `RUNTIME_EXCEPTIONS.md`; they remain assembly and stay incomplete
in the fixed 200,698-byte denominator. Matching every non-exempt byte would
report 99.183848% C. Literal 100% C is not achieved or claimed by those rules.

Baseline: 109,154 / 200,698 bytes, 54.39%, 578 / 863 called functions.
Current verified checkpoint 249: 135,910 / 200,698 bytes, 67.71866%.
Gain from baseline: 26,756 bytes. Latest gain: 316 bytes from the complete
playfield update 191A4–192E0, preserving104 previous bytes in its420-byte unit.
63,150 non-runtime bytes plus all1,638 runtime bytes remain (64,788 total).
The goal is ACTIVE.

Continuation257 completes the archived literal screen:19 original Mac/Nuada
compiles agree in allocated data, roots and relocations.37 selected unmatched
bodies comprise23 nominal roots,10 shifted roots and4 unsupported menu bodies;
3 nominal CFGs have unresolved indirect transfers.9098 matches80 reachable
instructions but still differs in10 shared-pool bytes; both enlarged ranges
fail unchanged strict validation at90c6, while retained28 bytes still pass.
The22 other nominal bodies have instruction differences, so22 same-PC literal
value mismatches do not establish source errors. No new wrong constant/callee
confirmed. This archived selection is not a latest-best inventory: reconcile
current genuine candidates before another targeted experiment, and keep closed
source families parked. See docs/research/2026-10-05-literal-draft-screen.md.
No production changes or full-suite rerun. Production249 remains135910/200698;
64788 remain including1638 runtime. Goal active,solo.

Continuation256 proves the rank14D50 constant10 register choice cannot be
recovered by priority changes alone on the clean graph: its three conflicts
leave R11 first free, whereas ROM uses R8.360 single and640 paired trials fail.
Six original hardware replays, four new normal/debug replays,30 modeled
allocations,57 graph bridges and38 physical bridges agree. The explicitly
excluded old dead assignment expands constant10 conflicts3→12 and its live
range across the main loop; it is not a candidate. Pretest/explicit-break
loops are unchanged; a real backedge worsens to472 bytes/342 differences.
See docs/research/2026-10-05-ranking-live-range-obstruction.md. Close priority
tuning and these loop forms; require genuine new live-range evidence to
revisit this target. No production edits, no full suite rerun. Production249
remains135910/200698;64788 remain including1638 runtime. Goal active,solo.

Continuation254 screens33 still-unmatched bodies and157 per-body distinct
callee names against reachable ROM candidates. Only the known B36E wrong
callee and two actual inline helper forms are flagged; no second wrong
callee confirmed. Eight indirect-transfer bodies remain unresolved, so this
is not a complete call-graph proof. See docs/research/2026-10-05-draft-callee-screen.md.
Continuation255 removes the excluded dead assignment from rank14D50. The clean
body is464 bytes vs460 and71 nominal differences; later roots move4 bytes.
Ten real-operation controls yield eight identical complete outputs, with
ordinary loop increments and an int bound worsening it. Ten Mac/Nuada
objects and six middle replays agree. Counter priorities5→7 do not solve
allocation; the int bound spills.734 predecessor raw bytes remain exact but
four dispatch-table bytes change, so no replacement/admission is made.
See docs/research/2026-10-05-clean-ranking-context.md. Close these source
forms; require new compiler evidence before more rank permutations.
Production249 remains135910/200698;64788 remain including1638 runtime.
No coverage gain, no full suite rerun. Goal active,solo.

Continuation253 pivots to B2F4/B352/B36E and corrects a genuine draft callee
error: ROM B3BC points to3036E eeprom_write_all, not2F36E. All166 helper
instruction bytes match except six literal displacements; corrected loaded
values are exact but slots are20 bytes early. A ROM-only CFG audit proves
nine reads of five predecessor literals occupying those20 bytes. A genuine
AF8C-and-following suffix context shifts helpers74 bytes late and is rejected.
Three original Mac/Nuada objects agree. See
docs/research/2026-10-05-settings-callee-and-shared-pool.md. Next audit real
draft callee literals before allocation experiments; no dummy pool/context.
Production249 remains135910/200698;64788 remain including1638 runtime.
No coverage gain, no broad suite rerun. Goal active, solo.

Continuation252 closes the save-reader consumed-operation follow-up. Three
source controls worsen the 16-byte near-match to156,74,169 differences; two
also invalidate the retained setter. The consumed counter reaches priority5
but does not preserve the other live ranges/instructions. Four Mac/Nuada
objects and eight unchanged middle replays agree. All fail strict admission.
See docs/research/2026-10-05-save-reader-consumption.md. Park the save-reader
family and pivot; no more variants of these tested source families. Production
249 remains135910/200698,64788 bytes remain including1638 runtime. Goal active.

Continuation251 confirms the remaining reader13380 choices are already present
in serialized REG and initial GEN emission.38 positive physical bridges and162
reader emit events agree; six late-remap snapshots append no mappings.800
single-priority trials yield no complete fix;294 paired trials yield four offline
hypotheses.13 source controls fail unchanged admission: pointer typing/reversed
helper first arguments are unchanged; wide offset/helper, short counter, unsigned
helper and consumed offset-derived buffers worsen it. Actual first-buffer
priority8→6 alone is insufficient; wide helper lowers third offset6→4, not7.
Five native comparisons,10 middle replays and four GEN replays pass; cleanup ASA
metadata differences remain explicit. No gain, best remains16 differing bytes.
See docs/research/2026-10-05-save-reader-materialization.md. Close this tested
source family; next require a new consumed operation that realizes the paired
allocation change without extra instructions, or pivot. Production249 remains
135910/200698;64788 bytes remain including1638 runtime. Goal active,solo.

Continuation250 applies consumed loop/offset operations to the current genuine
save reader13380.35 controls reduce34 differing bytes to16, preserving668
context bytes, all four nominal roots, and140 retained bytes with dependencies.
Best assigned_pointer_12.c uses ordinary first-loop increment and consumed
pointer assignments in second/third offset calculations. Five Mac/Nuada objects,
20 original middle-pass replays and126 incoming allocation predictions agree;
five appended category2 records are separately checked. An initial wrong-target
trace (inline-helper index offset) is preserved and explicitly excluded; corrected
reader symbol/address checks pass. All35 strict reader attempts reject. No C gain.
See docs/research/2026-10-05-save-reader-loop-priorities.md. Do not repeat the
completed increment/assignment matrix; next inspect the remaining pointer/offset
roles and GEN materialization of assigned_pointer_12. Production249 stays
135910/200698;64788 remain including1638 runtime. Literal100% goal active,solo.

Continuation249 applies measured compiler priorities to playfield191A4.
Ordinary increments j=j+1 in the two genuine clear loops raise their priorities
11→17 and14→23 with every conflict edge and other priority unchanged. The entire
420-byte unit now matches, including all104 previously retained bytes. Three
Mac objects reproduce independently on Nuada;54 modeled assignments and12
unchanged original compiler replays pass. The normal whole-unit C path retains
every byte with no extraction or verifier changes. Both independent clean build/report runs,
both EPROMs and266 tests per checkout pass with zero skips. Dashboard updated.
See docs/research/2026-10-05-playfield-priority-breakthrough.md. Production
135910/200698;64788 remain including1638 runtime. Literal100% goal active,solo.

Continuation248 tests startup9180 call declarations against retained callees.
Palette uchar/uchar/long-pointer and ushort types, explicit88B4/88FE declarations,
and their combination all emit exactly the unchanged4180-byte context. Four
Mac compiles reproduce on Nuada with identical11 roots and relocations. The
protected907C28-byte default proof still passes;9180 remains903 nominal byte
differences and its following95B8 root is eight bytes late. No gain. See
 docs/research/2026-10-05-startup-abi-controls.md. Do not repeat these declaration
changes as a matching strategy. Production135594/200698;65104 remain including
1638 runtime. Literal100% goal active,solo.

Continuation247 pivots to the genuine84-byte ranking-list initializer238A8.
Two real sentinel-splice helper forms, with narrowed or int parameters, inline
to the unchanged84-byte baseline with41 differences. Passing the real list
object into helpers emits80 bytes and worsens it to81 differences. All four
Mac outputs reproduce on Nuada; only the real function is emitted, and all
fail unchanged admission. No gain. See docs/research/2026-10-05-node-inline-boundaries.md.
Stop helper-boundary probes for this function; no new matching lead from this
bounded experiment. Text-width remains parked. Production135594/200698;
65104 remain including1638 runtime. Literal100% goal active,solo.

Continuation246 identifies PEP's actual delay-slot selection for E39C.
Two unchanged original replays record73 events:14 eligibility decisions,9 marks,
and50 emissions. All four register-mask intersections predict every decision.
The next-character load is rejected; ADD R3,R5 passes and receives flag0x40.
Nospeed never considers that ADD across its intervening loop label. Both replay
outputs equal fresh controls and245 native inputs. Unsigned-short accumulation
is byte-identical to244; real inline addition enlarges the function. No gain.
See docs/research/2026-10-05-text-delay-eligibility.md. Park the text-width target;
pivot to another genuine function. Do not continue spelling/flag/scheduler sweeps.
Production135594/200698;65104 remain including1638 runtime. Goal active,solo.

Continuation245 rules out final scheduler queue ordering for the E39C loop.
Two original SHCASM replays preserve native output and record81 events; all
selected nodes retain input order and every graph edge is respected. Baseline
already has BF/S on entry to the scheduler, with ADD absent from that buffer.
Nospeed separates ADD and BF with a loop label and changes the entry. Five
bounded documented-option controls reproduce on Nuada, all rejected. Noloop
is unchanged; nospeed/size and explicit guarded-loop forms give no match.
See docs/research/2026-10-05-text-branch-scheduler.md. Next inspect earlier delay
slot selection, not final ready-queue ordering or repeated flags/source spelling.
Production135594/200698;65104 remain including1638 runtime. Goal active,solo.

Continuation244 tests four minimal genuine text-width/palette contexts.
Caching the actual palette callee recovers the E39C width literal at E3D4,
leaving six instruction bytes different: ADD/TST/BF versus TST/BF-S/delay ADD.
Two bounded loop followups worsen it to16/22 differences. All four Mac objects
reproduce on Nuada and fail unchanged prefix admission. No production gain.
See docs/research/2026-10-05-text-width-context.md. Stop loop spelling probes;
return only with new scheduler evidence, or pivot to another target. Literal
placement improvement does not prove complete dependency closure or eligibility.
Production135594/200698;65104 bytes remain including1638 runtime. Goal active,solo.

Continuation243 applies the array-argument finding to field function7324.
Five original-compiler controls agree between Mac and Nuada, retaining800 exact
preceding bytes. Naming the coordinate reduces target differences644 to380;
the explicit pointer cast changes its call binding fromR5 toR6 as predicted but
worsens the match. Cached-state followups also worsen it. All five remain rejected.
417 ordinal events obey the independently checked type-classification model;
12 binding events and six unchanged compiler replays confirm the mechanism.
See docs/research/2026-10-05-field-array-binding.md. Park this target and pivot;
do not repeat cached-state or broad register sweeps. Production135594/200698,
65104 bytes remain including1638 runtime. Literal100% goal active,solo.

Continuation242 identifies the operand-planner reset as signed-short d->y atR6+2
loaded intoR0. Two original replays record290 events,122 operand requests and168
last writes matching241. Both unsigned first-sum controls are byte-identical to
their signed controls (384bytes,13/30 differences), reproduced on Mac and Nuada.
An isolated clean Mac split/check build now reproduces the full original1MiB ROM;
all64 production pins,67 tool scripts and20 compiler hashes agree. Host-only
realpath/stdout adapters leave production scripts unchanged. Full suite not rerun.
See docs/research/2026-10-05-effect-operands-local-build.md. Next pivot to another
proven array-binding context or inspect recipe scratch planner20900, not y-load
reset or repeated sum-boundary forms. Production135594/200698;65104 remain
including1638 runtime. Literal100% goal active,solo,no brainstorming.

Continuation241 traces every last-scratch write in two unchanged GEN replays.
All176 events preserve ordinary output;118 selection writes agree with240.
Result planner4234C0 never executes for the effect target; operand planner42260E
resets last before, but not between, baseline product selectionsR3/R2. Two real
inline partial-expression helpers remain strict negatives:388/100 full-context
differences and384/31, with12/0 protected-prefix differences. Both new Mac outputs
match fresh Nuada compiles, extending four prior local calibrations. Native SH
binutils is installed; full local production build is not yet calibrated.
Checkpoint240 sync is repaired and both mirrors verified. See
 docs/research/2026-10-05-effect-last-scratch.md. Next inspect operand-planner inputs,
not result-planner branches or repeated helper/order sweeps. Production135594/200698;
65104 remain including1638 runtime. Checkpoint225's64 pins and two266-test gates
remain authoritative. Literal100% goal active,solo,no brainstorming.

Continuation240 verifies a product-first follow-up under corrected call binding.
The expected intervening R0 selection occurs, but the addition now retainsR3 and
excludes it from the second product. Both orders chooseR2 for different reasons.
The new context has30 target differences versus the13-difference239 reference;
both384-byte contexts retain original roots and248 exact protected bytes. Two
native assembled captures,316 GEN emissions and118 scratch predictions pass two
validation commands. No C gain. See docs/research/2026-10-04-effect-product-planning.md.
Next inspect result planning/last-scratch writes using these fixed controls, or
apply239's array argument classification to another demonstrated affected context.
Production135594/200698;65104 remain including1638 runtime. Checkpoint225's64 pins
and two266-test gates remain authoritative. Literal100% goal active,solo,no brainstorming.

Continuation239 improves the136-byte effect candidate from21 to13 differences
with384-byte context, original roots and248 exact protected bytes. Native4054D0
skips the array-typed first call argument; an explicit pointer cast makes it count,
changing sy's call binding fromR4 toR5 and recovering the R0 arithmetic accumulator.
The element-zero control remains baseline; a long sum boundary is identical to
the13-difference candidate. Remaining second-product R2 selection is caused by
last=R3 penalty, with all scratch caches empty. Three native captures, four exact
middle replays,12 sort/20 binding/38 ordinal/316 emitter events and177 scratch
predictions pass two validation commands. All six contexts remain strict negatives.
See docs/research/2026-10-04-effect-argument-classification.md.
Next trace last-scratch updates between product planning requests; retain the
new frame_pointer_cast.c reference and apply the array classification discovery
only where matching evidence supports it. Production135594/200698;65104 remain
including1638 runtime. Checkpoint225's64 pins/two266-test gates remain authoritative.
Literal100% goal active,solo,no brainstorming.

Continuation238 tests seven new effect callee/inline-return controls against
frozen117's21-difference reference. All eight full contexts remain strict negatives.
The full-helper argument recovers384 bytes and the248-byte exact prefix, but has
29 target differences. Late GEN maps its pointer R14 toR1 over positions3..8;
all other controls have no remapping. Eight native assembled captures,16 exact
middle replays,142 profit checks,1275 GEN emissions and25 remap events pass.
The scoped model now handles observed parameter flag0x40, predicts51 sorted
records and eight final maps/free lists. Two validation commands pass; no C gain.
See docs/research/2026-10-04-effect-callee-lifetimes.md.
Next inspect inline-return/result WEB binding using the two fixed helper controls,
not another callee-position or arithmetic-order sweep. Production135594/200698;
65104 remain including1638 runtime. Checkpoint225's64 pins/two266-test gates
remain authoritative. Literal100% goal active,solo,no brainstorming.

Continuation237 confirms that a real later offset use does not prevent GEN
result reuse: SHC saves the value to a stack byte and grows the frame44 to52.
The752-byte context remains strict-negative with640 differing/missing bytes.
Four unchanged reuse replays/252 events and GEN replays/1203 emissions verify
92 branch decisions, four recipe/operand predictions and one new assembled capture.
Two validation commands pass; no C credit. See
 docs/research/2026-10-04-vm-result-reuse.md.
Next diversify to f_20a9c with a distinct callee-lifetime hypothesis; park simple
VM operand-order and later-offset-use controls. Production135594/200698;65104
remain including1638 runtime. Checkpoint225's64 pins/two266-test gates remain
 authoritative. Literal100% goal active,solo,no brainstorming.

Continuation236 locates offset-first normalization in SHCMDL expression
flattening. Native child-field watchpoints identify the rebuilding constructor;
node-size ranks5 versus1/2 explain the ordering. An independent model verifies
63 tree weights,24 insertions and12 rebuilt lists. Two pre-recorded rank2/rank2
source predictions succeed: both orders survive optimization and GEN input.
GEN selects different recipes but emits identical ADD R2,R4; both744-byte
contexts remain strict negatives (677 differing/missing bytes). Five pipeline,
two watchpoint,four flatten and two GEN replays preserve output; two assembled
captures and two validation commands pass. No C credit. See
 docs/research/2026-10-04-vm-operand-order.md.
Next inspect allocated-child result reuse against a fresh scratch accumulator,
using the equal-rank pair and unnamed baseline. Production135594/200698;65104
remain including1638 runtime. Checkpoint225's64 pins/two266-test gates remain
 authoritative. Literal100% goal active,solo,no brainstorming.

Continuation235 independently predicts both passes of GEN recipe selection
for three row-address controls using original PE tables and captured child states.
Six predicted selections explain the ordinary, allocated-base, and memory-base
recipes. Ten contexts (two calibration/eight new) remain strict negatives.
Addressed/aggregate bases add memory traffic; integer-address additions in both
orders produce identical baseline bytes. Ten output-preserving emitter replays
(2979 events), three selector replays (246 calls), ten assembled captures, ten
operand predictions and two checks pass. No C credit. See
 docs/research/2026-10-04-vm-recipe-selection.md.
Next trace upstream operand-order canonicalization from front-end/middle trees;
GEN selector receives offset-first already. Production135594/200698;65104 remain
including1638 runtime. Checkpoint225's64 pins/two266-test gates remain authoritative.
Literal100% goal active,solo,no brainstorming.

Continuation234 decodes the original GEN operand table and live node metadata.
Descriptors94/169/170 predict both emitted operands in eight row-address additions.
Ordinary sums preserve offset-first order despite pointer casts; compound +=
selects a base destination but retains either a line stack access or allocatedR4.
Consuming the assignment result returns to ordinary-sum generation. Subtracting
a negated offset keeps R1/R3 but retains an extra NEG. All9 contexts(3 calibration,
6 new) remain strict negatives.9 output-preserving GEN replays/2668 emissions,
9 native assembled captures and three checks pass. No C credit. See
 docs/research/2026-10-04-vm-addition-descriptors.md.
Next inspect ordinary-sum recipe selection/coalescing using the three fixed
controls. Production135594/200698;65104 remain including1638 runtime. Checkpoint225's
64 pins and two266-test gates remain authoritative. Literal100% goal active,solo,
no brainstorming.

Continuation233 directly traces the row-address scratch conflict. R3 is
occupied after the line calculation, not penalized by recent use: last=R0,
recent_mask=0, ranks R3=4/R2=2/R1=4/R0=3 selectR2. A named base with += freesR3
and recovers the R3 product/direct SUB R3,R9, but allocates base toR4 and changes
letter homes. Baseline retains the recovered slots. All8 context probes remain
strict negatives.8 allocation/layout/home models,82 home records,24 unchanged
middle replays(4960 events),16 GEN replays(2380 emissions/1253 predicted scratch
selections),8 native assembled captures and six checks pass. No C credit. See
 docs/research/2026-10-04-vm-row-address-cache.md.
Next inspect GEN base-accumulator recipes/classification using baseline and
named_base_accumulate. Production135594/200698;65104 remain including1638 runtime.
Checkpoint225's64 pins and two266-test gates remain authoritative. Literal100%
goal active,solo,no brainstorming.

Continuation232 uses genuine callee/width pointer lifetimes and chained
completion/counter initialization to keep y inR9 and width table inR8, with
separate scratch multiplication and direct subtraction intoR9. A pre-recorded
0,2,3,1 pointer-chain prediction restores every original stack slot and the
unadjusted letter-base literal with the44-byte frame and all seven saved roles.
All19 contexts remain strict negatives; predicted_chain_0231 is744 bytes and
its tail starts18 bytes early.19 allocation/layout/home/priority models,
203 home records,76 unchanged replays/14741 events and19 native assembled
captures pass seven checks. No C credit. See
 docs/research/2026-10-04-vm-callee-lifetimes.md.
Next trace row-address operand generation and scratch selection from
predicted_chain_0231, preserving recovered allocation. Production135594/200698;
65104 remain including1638 runtime. Checkpoint225's64 pins and two266-test gates
remain authoritative. Literal100% goal active,solo,no brainstorming.

Continuation 231 traces native GEN multiplication/subtraction directly.
Thirteen ordinary source controls remain strict negatives. Separating the
product lowers y priority20 to14/16; expanded seeded subtraction reaches18,
but the priority19 drawing-function address wins and y spills. The baseline's
extra R3-to-R9 copy is already emitted by GEN with the same subtraction recipe.
Ten allocation/layout/home models,108 home records,30 unchanged middle replays
(6047 events),12 GEN replays(3566 events),12 independently assembled captures
and six validation checks pass. No new C credit. See
 docs/research/2026-10-04-vm-subtraction-recipes.md.
Next investigate genuine call/lifetime structure and y-versus-callee priority,
preserving whole-context acceptance. Production stays135594/200698;65104 remain
including1638 runtime. Checkpoint225's64 pins and two266-test gates remain
 authoritative. Literal100% goal active,solo,no brainstorming.

Continuation 230 verifies buffer-first and late letter initialization. The
zeros_row_col source restores the late counter move while preserving every
original stack slot, the44-byte frame, and all seven saved-register roles.
All24 compiled contexts remain strict negatives; two native initializer
controls produce diagnostic2130 and no object. Thirteen allocation/structure/
home models,130 home records,39 unchanged replays/7861 events and13 assembled
captures pass seven validation checks. No new C credit. See
 docs/research/2026-10-04-vm-prologue-order.md.
Next trace late multiply/subtraction selection from zeros_row_col and resolve
letter-base/order without losing the recovered allocation. Production stays
135594/200698;65104 remain including1638 runtime. Checkpoint225's64 pins and
two266-test gates remain authoritative. Literal100% goal active,solo,no brainstorming.

Continuation 229 recovers every VM stack slot, the44-byte frame, and all seven
saved-register roles in chain_2031.c. Expanded y=y*29 has one priority22 group;
compound y*=29 has priority20 and swaps y/width R8/R9. A genuine pointer chain
2,0,3,1 gives the original letter-slot order. All33 context probes are strict
negatives; one nested-assignment probe is disqualified on source semantics.
17 positive/negative allocation, structure, home and priority models verify;
68 unchanged hardware replays/13093 events,175 home records and17 independently
assembled captures pass. No C credit. See docs/research/2026-10-04-vm-allocation-ties.md.
Next align real prologue initialization/literal base and trace late multiply
operand selection using chain_2031 and chain_2031_compound. Production stays
135594/200698;65104 remain including1638 runtime. Checkpoint225's64 pins and
two266-test gates remain authoritative. Literal100% goal active,solo,no brainstorming.

Continuation 228 recovers the original 44-byte VM frame and all non-letter
stack offsets together. Addressing col or line removes their shared address
temporary; flat row-buffer storage removes a frequency-2 hoisted cast. Native
frequency models verify 115 records/452 weighted references; seven allocation,
structure and home models explain the remaining letter permutation and y/width
R8/R9 swap. All 21 compiled contexts remain strict negatives; one fresh native
compiler diagnostic rejects integer-first subscripting. 21 output-preserving
replays/4368 events and seven assembled captures verify. No C credit. See
docs/research/2026-10-04-vm-weighted-references.md. Next use flat_rows_address_both
to resolve the y/width priority tie and equal-frequency letter ordering.
Production135594/200698;65104 remain including1638 runtime. Checkpoint225's
64 pins and two266-test gates remain authoritative. Literal100% goal active,
solo, no brainstorming.

Continuation 227 verifies why shared color gotos collapse four letter homes:
hoister callsite 0x41c476 disappears and noninterfering branch values share a slot.
Named pointers restore the 44-byte frame; chained zero initialization restores
the width table in R8, but native stack-frequency sorting still differs from ROM.
Structured control flow recovers col at offset 4 but adds a hoisted slot and a
48-byte frame. All 19 full-context controls remain strict negatives. Eight
allocation/layout models, four pipeline models, four home models/42 records,
24 output-preserving replays/11907 events and eight assembled captures verify.
No new C credit. See docs/research/2026-10-04-vm-letter-lifetimes.md. Next trace
row/line weighted references and the extra hoisted temporary; keep paired and
structured named-chain sources as complementary controls. Production remains
135594/200698; 65104 remain including 1638 runtime bytes. Checkpoint225's 64 pins
and two 266-test gates remain authoritative. Full literal100% goal active,
solo, no brainstorming.

Continuation226 verifies native sprite candidate admission. Addressed scalar
ID assignments set alias flag0x04 and fail SHCMDL415781's0x0e mask; all four
ordinary scalar assignments are admitted.35 native decisions verify. A genuine
pointer shared by the two color fields recovers the original four direct stack
stores/eight loads, but frames remain52/48 bytes versus44. Paired color branches
change letter-address hoisting and shrink frames too far.22 full-context controls
remain strict negatives. Seven allocation models,11 output-preserving replays/
1013 events and seven assembled captures verify. No new C credit. See
docs/research/2026-10-04-vm-storage-admission.md. Next trace the four hoisted letter
addresses and constant63 across shared color blocks from the storage-correct
native_y_base_address_write_color_pointer.c. Production135594/200698;65104
remain including1638 runtime.64 pins and checkpoint225's two266-test gates
remain authoritative. Full literal100% goal active,solo,no brainstorming.

Continuation225 integrates92 new verified C bytes from the complete VM tail
EE9C-EF04. All104 retained bytes and all five function entries match at original
addresses;12 bytes were already C. The preceding656 context bytes remain
unmatched assembly.31 native controls yield2 strict positives and29 negatives.
Five native allocation/web models,735 output-preserving replay events and five
assembled captures explain the boundary recovery through genuine counter
initialization and a completion counter bounded0..3. Both independent clean
builds and266-test suites pass without skips; original ROM hashes and64
production pins verify. See docs/research/2026-10-04-vm-webs-tail.md.
Production135594/200698 (67.561211%);65104 remain, including1638 runtime.
Next investigate original sprite-ID stack homes in EC0C using the captured
four separate definition/use groups. Full literal100% goal active,solo,
no brainstorming.

Continuation224 independently reconstructs native priority contributions:
y=2+3+3+3+3=14 versus repeated constant63=5+5+5+5=20. Meaningful arithmetic
assignments raise y through16/18/20; the20-point form recovers R9 and the original
44-byte local frame, but other homes and boundaries remain wrong. Paired color
stores lower63 to10 but also fail.23 strict negatives include4 authenticated
initializer diagnostics;3 direct array forms preserve the exact104-byte tail
20 bytes early.7 priority models/1336 events plus7 allocation models/977 events,
14 output-preserving replays and7 assembled captures verify. No C gain. Next
trace sprite-ID definition/use-web formation: ROM spills/reloads it, while the
baseline promotes separate branch values. See docs/research/2026-10-04-vm-priority-construction.md.
Production135502/200698;65196 remain including1638 runtime.62 pins and
checkpoint218's263-test gates remain authoritative. Full literal100% goal
active,solo,no brainstorming.

Continuation223 produces the complete104-byte VM tail byte-exact at EE88,
20 bytes before its required EE9C entry; strict gate rejects, no new C credit.
A real buffer pointer restores7 R3 draw-address reloads and the original shared
pool; short y restores2 signed-word multiplies.38 controls remain strict negatives.
The48-byte frame still differs from original44: y priority14/profit4 spills while
constant63 priority20/profit10 takes a register. A register hint raises y priority
to65549 and disrupts allocation; close that route.3 native models,3 output-preserving
replays/421 events and5 assembled captures verify. Next trace priority accumulation
for y/63 and reconstruct EC0C's boundary using named_base_short_y_buffer.c.
See docs/research/2026-10-04-vm-word-multiply-buffer.md. Production135502/200698;
65196 remain including1638 runtime.62 pins and checkpoint218's263-test gates
remain authoritative. Full literal100% goal active,solo,no brainstorming.

Continuation222 verifies34 VM division context negatives. Array-row addressing
restores all6 original function starts; the best tail has21 differing bytes.
All30 nonliteral instruction words and7 loaded literal values agree, but5 load
displacements and the shared pool differ. Native code retains the draw address
in R8 and adds2 row addresses; pool is4 bytes too large.3 allocation models,
3 output-preserving replays/413 events and3 assembled captures verify. No C gain.
Next reconstruct signed-word row multiplies and buffer lifetime in EC0C to
explain the original MACL save,44-byte frame and late draw-address reloads.
See docs/research/2026-10-04-vm-division-context.md. Production stays135502/200698;
65196 remain including1638 runtime.62 production pins and checkpoint218's263-test
gates remain authoritative. Full literal100% goal active,solo,no brainstorming.

Continuation221 closes22 announcement copy/cursor/result controls, all strict negatives.
Best remains24 differences in816 bytes. Four native allocation models explain
why table priority4/profit-11 beats index priority3/profit-12; a wide copy changes
profits to-15/-17 without swapping them. A dispatch copy changes a constant tie
elsewhere but leaves the R3/R2 call scratch tie unchanged. Six output-preserving
replays/630 events,306 selector choices and4 independently assembled captures
verify. No production/proof/compiler changes. Park these exact source families;
next inspect complete72-byte VM division handlerEEBC-EF04 and its shared pool.
See docs/research/2026-10-04-announcer-scratch-closure.md. Production remains
135502/200698;42 incomplete units total65196 bytes,including1638 runtime.
62 pins and checkpoint218's263-test gates remain authoritative. Full literal100%
goal active,solo,no brainstorming.

Continuation220 locates the announcement discrepancy in SHCASM's ready queue.
All three native SHC5.0 revisions10/31/32 retain the same24 differences.
Three output-preserving replays/1468 events verify;345 graph nodes,650 edges,
94 queue transitions and52 eligibility decisions are independently modeled.
The ROM's earlier global load obeys every dependency, but the earlier R9-save
node takes the next memory slot. Only a model-only changed scan order reproduces
that ROM order; no compiler/IR/object/ROM changes or credit. Next inspect ordinary
entry/stream formation at401db0/414990 or the separate call/index scratch choices.
See docs/research/2026-10-04-announcer-scheduler-queue.md. Production stays
135502/200698;65196 remain including1638 runtime.62 pins and checkpoint218's
263-test gates remain authoritative. Full literal100% goal active,solo,no brainstorming.

Continuation219 verifies18 announcement negatives with no C gain.
The816-byte f7C08 remains24 differences. Array/member views are byte-identical;
removing the pointer alias changes priority5/profit0 to address priority4/profit-1
and shifts homes. Explicit writes do not raise that priority. Numeric-address
variants also fail. Five inspected global-load forms stay at7C20(original7C18)
despite different homes. No extra symbolic-memory scratch requests occur, so
218's lookup mechanism does not apply here. Four MDL models,13 output-preserving
replays/1307 events,459 scratch choices,258 parent masks and4 assembly captures
verify. Next trace GEN/PEP prologue initialization/scheduling before more source
controls. See docs/research/2026-10-04-announcer-operand-closure.md. Production
135502/200698,65196 remaining including1638 runtime;62 pins and checkpoint218's
263-test gates. Full literal100% goal active,solo,no brainstorming.

Continuation218 adds10 matching bytes from the complete lookup8B7C–8B86.
Production135502/200698 (67.51537%);65196 remain, including1638 runtime bytes.
A one-element short-array view of the existing index symbol recovers addressR0
and its same-register word load. Native planning changes symbolic memorykind13
into register-based memorykind8/R0 and bypasses the extra address scratch request.
All92 readiness bytes remain exact;combined102 retained,272 context bytes excluded,
15 authenticated literal loads and unchanged reviewed readiness tail proof.
15 source attempts yield14 compiled controls,one documented compiler rejection,
andone strict match.6 output-preserving replays/117 events,98 scratch selections
and2 independent native assembly captures verify. Zero-call trace-harness failure
is preserved and corrected without changing compiler or acceptance proofs.
Both clean builds reproduce the original ROM;all263 tests per checkout pass with
no skips.62 production pins. Following272-byte context has106 differences and
remains excluded. See docs/research/2026-10-04-lookup-array-operand-match.md.
Next apply scalar-versus-array operand evidence to another global-load near-match;
avoid closed lookup locals,casts,andaggregate-scalar views. Full literal100% goal
remains active,solo,no brainstorming.

Continuation217 adds92 matching bytes from the complete readiness function8B20–8B7C.
Production135492/200698 (67.51039%);65206 remain, including1638 runtime bytes.
Splitting the global OR/AND changes native constant-cache age and eviction; the
compound first field clear preserves scratch history and repairs the remaining
register choices. A consumed parameter address replaces the inherited unused
address expression in excluded context. Only92 bytes retained;282 context bytes
excluded,13 ROM-authenticated literal loads,existing reviewed R3/f20250 tail proof.
No compiler or proof changes.32 native controls,3 strict matches,8 output-preserving
replays/1921 events,1588 scratch choices,18 cache decisions and3 independent native
assembly captures verify. Both clean builds reproduce the original ROM and all263
tests per checkout pass without skips.62 production pins. Research helper-copy
failure and integration transfer-path correction are documented with passing reruns.
See docs/research/2026-10-04-ready-sequencing-match.md. Next inspect adjacent8B7C
lookup or apply compound-assignment scratch-history evidence to another near-match.
Full literal100% goal remains active,solo,no brainstorming.

Continuation216 authenticates the 92-byte readiness near-match without a C gain.
39 native controls all fail strict extraction; baseline has8 register differences.
Six MDL models confirm correct pointer/mask homes. Native SHCGEN tracing exposes
an equal-age constant-cache eviction that frees R3 before the first field clear.
A consumed update local changes eviction and repairs two scratch choices, but
moves pointer homes and removes the required R0 reload, shortening the function.
All15 output-preserving replays/2024 events,1587 scratch selections,20 cache
choices and6 independent assembly captures verify. No production/proof changes.
Next test genuine sequencing that changes cache age while retaining R0 result
and reload; avoid closed aliases/guards. Full100% goal active,solo,no brainstorming.
See docs/research/2026-10-04-ready-cache-eviction.md. Production remains135400/200698,
65298 remaining including1638 runtime; checkpoint215 full263-test gates apply.

Continuation215 adds682 matching bytes from the complete board-wave2808A–28334.
Production135400/200698 (67.46455%);65298 remain, including1638 runtime bytes.
The standard register hint on ang, plus late j initialization, lowers k's profit
below the phase and corrects the tail tie. Hinting j is an independent exact control.
Genuine following f28334 establishes the original boundary. The existing local-loop
proof now also authenticates the equivalent R2 load/JMP/NOP family with unchanged
relocation, ownership, reachability, byte equality and delay-slot requirements.
All other register pairs remain rejected. Retained1188 bytes include506 previously
matched bytes;980 context bytes remain excluded. Both clean builds reproduce the
original ROM and all263 tests per checkout pass with no skips.61 production pins.
69 native controls,8 allocator models,16 output-preserving traces/1116 events,
10 independently assembled captures and2 strict loop matches are authenticated.
Initial byte-exact but proof-rejected controls are preserved, not retrospectively
called accepted. See docs/research/2026-10-04-wave-angle-hint-match.md.
Next refresh the remaining near-match inventory and apply hinted-local conflict
cost evidence where relevant; avoid the closed wave alias and phase-pointer forms.
The full literal100% goal remains active, solo, no brainstorming.

Continuation214 matches the complete 248-byte palette gradient 29F94–2A08C.
Production is134718/200698 (67.12473%);65980 bytes remain including1638 runtime.
SHCMDL construction traces prove candidates originate at first reads. Consumed
copies of green, blue and divisor recover component, accumulator and induction
homes together. Entire1244-byte palette context now exact with13 functions,
no outside literal dependencies and unchanged reviewed cleanup tail proofs.
61 native controls include5 strict matches. All12 allocator models and30
output-preserving replays/1242 events pass, with14 independent assembly captures.
Both clean builds reproduce the original ROM;259 native tests per checkout pass
without skips. Production pins increase to58. The full100% goal stays active,
solo, no brainstorming. See docs/research/2026-10-04-gradient-candidate-construction.md.
Next apply first-read construction/coalescing evidence to another remaining
register-allocation near-match; do not repeat closed gradient controls.

Continuation213 authenticates49 strict gradient negatives (48 new sources),
11 allocation graphs,3 IR-origin traces,1 weight trace and11 independent native
assembly captures. All15 output-preserving replays/1188 events verify. A genuine
divisor alias recovers the original ar/ag/db homes but exchanges R8/R9 component
homes: nine raw operand differences, exact roots and protected neighbors. No C
gain. Component priorities are4 from2/0/2 contributions. Statement/declaration
permutations do not change semantic candidate order; origins stay shift24/16/8.
An offline +/-1 component-priority hypothesis predicts desired homes but is not
a C match. The native model/analyzer/object verifier all exit0. Close tested
aliases, assignment timings, ordering and extraction forms. Next trace SHCMDL
candidate construction at415920 to explain the preserved semantic component
order before another source search. See docs/research/2026-10-04-gradient-alias-binding.md.
Production remains134470/200698 (67.00117%),66228 remaining including1638 runtime;
56 pins and both ROMs rechecked. Checkpoint212/256-test gates remain authoritative.
The full100% goal stays active, solo, no brainstorming.

Continuation212 adds the complete 1,186-byte palette updater at 2A0D4–2A576.
Production is now 134470/200698 (67.00117%), with 66,228 bytes remaining,
including all 1,638 runtime assembly bytes. A structured do loop preserves
inner unrolling; a combined OR guard recovers scratch registers; reversed
adjacent shared case labels recover the exact literal pool and skip branch.
All 2,936 bytes through 2AC4C match, with six complete functions and no outside
literal dependencies. Read-only SHCPEP tracing explains the final branch and
pool decision: 464 exceeds the 462-byte word-pool estimate threshold. Research
checks pass for 28 native controls, three output-preserving pool traces (9,452
events), and independent original-object verification. Both clean builds and
256-test suites pass without skips and reproduce the original ROM. The initial
isolated missing-context-header failure is preserved; its complete clean rerun
passes. Canonical deployment hashes were checked before its clean build.
The dashboard publisher and fallback timer are restored. Checkpoint212 retains
56 production pins. See docs/research/2026-10-04-palette-update-match.md.
Next use the now-exact palette context and the compiler branch/pool evidence
against another incomplete function; do not repeat closed 212 controls.
Full literal 100% goal active, solo, no brainstorming.

Continuation211 breaks the initializer plateau with 1,504 newly verified C bytes.
Production is now 133284/200698 (66.41023%), with 67,414 bytes remaining,
including all 1,638 runtime assembly bytes. The exact source repeats real
branch-local object-pointer aliases for positive red/blue stores and green
else stores, with pointer lifetimes starting at colors 0, 6 and 8. All 27
color/mask homes and all 1,504 initializer bytes match the original ROM.
The retained initializer plus four tail functions covers 1,750 bytes; the
1,186-byte predecessor remains excluded. Both independent clean builds and
255-test suites pass without skips. Both ROM hashes match. Research validation
passes for 66 controls (one strict match), 29 unchanged-output traces/3,536
events, 19 origin graphs, 19 assembled captures and 120 checked conditions.
The canonical first attempt exposed a transfer race; verified file hashes and
a complete clean rerun passed. Failed logs are retained. The live dashboard
shows 133,284 bytes and its watcher is active. Next use the exact initializer
as stable context for the preceding palette-update function or another
incomplete unit. See docs/research/2026-10-04-palette-initializer-match.md.
Checkpoint211 has 56 production pins. Full 100% goal active, solo, no brainstorming.

Continuation210 reduces the aligned 1,504-byte initializer from nine differences
to three. Two ordinary-C candidates match all 27 color/mask register homes;
only color 6's reversed branch and two store operands differ. No production gain.
Checked analysis and independent object verification pass: 65 strict negatives
(62 new, three carried), 31 unchanged-output traces, 3,866 events, nine allocator
graphs, 13 origin graphs, nine flow traces and 13 assembled captures. The flow
audit authenticates all 108 conditions. Pointer assignment timing follows
candidate creation blocks; scoped unhinting removes a 65,535 priority bonus.
Position/timing, split-max, branch-local pointer and scoped-hint searches remain
negative. A rejected max variant shifts eight predecessor literal references;
all other controls preserve that context. Next investigate a naturally named
signed delta or real value lifetime while preserving positive branch polarity.
See docs/research/2026-10-04-palette-branch-lifetimes.md and the frozen 210 case.
Production stays 131780/200698; 54 pins and checkpoint192 clean-build/253-test
gates remain authoritative. Full 100% goal active, solo, no brainstorming.

Continuation209 reduces the aligned 1504-byte initializer from95 to9 differing
bytes. SHCMDL coalescing leaves inactive category3 entries in the later sort;
removing the real search-pointer lifetime fixes mask ordering. A source derived
from the allocation model matches all27 native color/mask homes. Only three
reversed branch/store sequences remain (nine exact differing bytes). No match
or C gain.67 strict negatives (64 new/3 carried),36 unchanged-output replays,
4113 events,21 allocator graphs,4 origin graphs,11 binding traces and21 native
assembly captures verify. Both analyze.py and verify.py pass with checked exit
codes. Next investigate branch/block layout against predicted_536,
reuse_o_7_direct_search and neutral_o_5; do not repeat the closed pointer,
goto, complementary-if, switch, ternary or partial-search-pointer controls.
See docs/research/2026-10-04-palette-coalescing.md. Production stays131780/200698;
54 pins and checkpoint192 clean-build/253-test gates remain authoritative.
Full100% goal active, solo, no brainstorming.

Continuation208 advances the aligned initializer119->99 differing bytes with
a reversed red-channel condition; explicit four-iteration C gives95 differences
at actual2A576/1504 bytes. Neither is a match; no C gain.41 strict negatives
(40 new/1 carried),20 unchanged-output traces/2902 events,15 initializer graphs,
4 origin graphs,17 native assembly captures and1 constant collection verify.
Reversing the red branch permutes four f/t candidate pairs while preserving
semantic priorities, conflicts and binding membership. All4096 offline pair
permutations on that fixed graph leave the red/green mask order wrong.
The explicit source changes category3 entries20->23 while retaining49 variable
and7 constant candidates; unchanged mask priority32/profit-41991 then sorts
blue/green/red instead of green/blue/red. All mask homes still fail. Next trace
SHCMDL category3 binding-group construction and how source lifetime structure
changes those entries; use baseline/invert_r/manual_four_red as controls.
Do not repeat closed pair-order, scope/name, loop-mask or manual-pair controls.
See docs/research/2026-10-04-palette-initializer-order.md. Production remains
131780/200698;54 pins and checkpoint192/253-test gates remain authoritative.
Full100% goal active, solo, no brainstorming.

Continuation207 corrects checkpoint206: its final analyze.py assertion failed
because signed-offset hardwareR7/outer-indexR14 are swapped; the manifest check
did not execute that analyzer. See session_gfx_copy207/ERRATUM.md; frozen206
is preserved. The corrected read-only audit passes. Twelve new sources plus
three carried controls give15 strict negatives,22 output-preserving traces/2837
events,12 allocator graphs,7 IR-origin graphs,3 constant collections and15
assembled captures. Union array views remove the cast temporary and raise
stack-address weight20->24. A hinted SPAL destination pointer loaded directly
from o->pal recovers all major homes and68 local bytes. Best union_struct_nopal
places the initializer at the actual2A576 boundary with119 body differences;
its1186-byte predecessor still differs in637 raw bytes. Copy setup/loop54bytes
are exact at target+4, not production credit. No C gain;131780/200698 remains.
Next investigate the aligned initializer119 differences, starting at2A709,
using this genuine context; preserve the recovered predecessor homes and its
correct boundary. Outer do/goto forms lose unrolling and are closed. See
 docs/research/2026-10-04-palette-array-views.md. Checkpoint192/253-test gates
and54 production pins remain authoritative. Goal active, solo, no brainstorming.

Continuation206 authenticates16 strict negatives (15 new/1 carried),29 output-
preserving replays/2923 events,16 allocator graphs,16 assembled captures and13
constant collections. SHCMDL hashes constants by value&127; buffer kind1 uses
IR tag12, not frame offset. Declaration/init/increment permutations are byte-
identical. Stack-address weight20=8+8+4; unsigned/char copy-address forms move
one use outward and reduce it to19. A shared offset retains the address inR9;
a signed offset counter obtains bufferR10 and68 local bytes, but mask homes,
instruction order and boundaries fail. No C gain. Best new predecessor raw
diff663 is still1184 bytes; best initializer119 starts four bytes late.
Next trace copy-loop induction/common-address extraction in baseline,
copy_shared_offset and offset_counter_signed to explain extra saved pointer/
induction temporaries versus ROM destinationR5/shared-offsetR13. Do not repeat
closed declaration/order/address variants. See
 docs/research/2026-10-04-palette-constant-hash.md.54 production pins and
checkpoint192/253-test gates remain authoritative. Goal active, solo,
no brainstorming; use useful authorized tool installations as needed.

Continuation205 authenticates24 strict negatives (22 new/2 carried),27 output-
preserving replays/5038 events,24 allocator graphs,24 assembled captures and41
positive-symbol weights. The hardware base is eligible but initially loses on
score. A standard register-short saved palette index reduces hardware weight
7->3 and recovers iR4/vR5/oR6/kR7/palsR14 with interleaved color operations.
Direct buf subscripts retain those homes and restore68 local stack bytes; the
1176-byte predecessor still differs in709 raw positions and its initializer
fails. No C gain. Its stack-address constant ties at priority20/profit-18930
with green-mask,16,signed-mask,red-mask and remains unallocated. Next inspect
creation/insertion and unstable tie sorting for pal_buffer_direct (symbol53,
REG0), seeking genuine source changes that retain bufferR10/signR9/redR8.
Do not repeat the tested hint/lifetime/row/buffer forms. See
 docs/research/2026-10-04-palette-hardware-base.md.54 production pins and
checkpoint192/253-test gates remain authoritative. Goal active, solo,
no brainstorming; newly authorized useful tooling installs remain allowed.

Continuation204 authenticates13 strict negatives (11 new/2 carried),21 output-
preserving replays/5329 events,13 allocator graphs,13 assembled captures and72
counter/color priorities. Color profit53229 beats counter52425 despite lower
priority. Paired red/green removes one weight6 conflict, lowering color profit
to52405 and recovering iR4/vR5/oR6/kR7. Same weight reduction without removing
the conflict does not work. High homes, buffer spill and instruction order still
fail; no C gain. Close tested packing and do-loop forms. Next investigate high-
register admission for hardware/buffer bases using the interleaved and paired
controls; use reduction only for diagnostics and validate against full source.
User authorized useful tool downloads/installations. Added C-Vise2.10.0 and
GDB15.1; existing Ghidra12.1.4/ReVa/SH2-permuter/diff/p-code tools retained.
Four-minute native differential reduction:2828->1094 bytes,61.3154% smaller,
fresh predicate pass. Reduced source is not gameplay-equivalent or production.
See docs/research/2026-10-04-palette-counter-conflicts.md and
session_gfx_counter204/tooling/.54 production pins and checkpoint192/253-test
gates remain authoritative. Goal active, solo, no brainstorming.

Continuation203 authenticates10 strict negatives (8 new/2 carried),20 output-
preserving replays/21783 events,9 allocator graphs and10 assembled captures.
Buffer writes contain nested signed-to-unsigned conversions; SHCMDL41C427 admits
these for loop hoisting at41C471, creating separate mutually conflicting bases.
Direct unsigned casts reject hoisting but spill later common temporaries. One
actual unsigned base after guards removes three generated candidates (46->43).
Core o/k/i/v hints recover oR6/kR7 but leave vR4 and early iR5; base still spills.
No C gain. Next trace first two i57 versus v59 webs in core_hardware_long/short,
function53 REG0. Close tested buffer forms. See research/2026-10-04-palette-buffer-hoisting.md.
54 production pins and checkpoint192/253-test gates remain authoritative. Goal
active, solo, no brainstorming; previous ROM recheck supplied no new matching lead.

Continuation202 verifies35 strict negatives,12 output-preserving replays/3689
events,10 allocator graphs and12 independently assembled captures. Named masks
recover redR13/greenR11/blueR12 but worsen the initializer119->155 differences;
actual variable priorities17 and changed conflicts are authenticated. A consistent
integer buffer-address form restores the predecessor's68 local stack bytes,
but leaves three mutually conflicting base temporaries inR11/R10/R9 and starts
the initializer six bytes late. No C gain; best201 initializer remains119 body
differences at2A56A. Next trace extraction/hoisting/binding of those buffer bases
in first function symbol53 (REG0), rather than repeat these source forms.
See docs/research/2026-10-04-palette-masks-buffer-bases.md.54 production pins and
checkpoint192/253 tests remain authoritative. Goal active, solo, no brainstorming.

Continuation201 improves the genuine1504-byte palette initializer from227 to119
body differences; first402 body bytes agree, but actual root2A56A is12 bytes early.
No C gain.58 strict negatives,14 output-preserving replays/1728 events,11 graphs
and11 native assembly captures verify. Moving the pointer calculation into the
color loop removes zero's extra conflict with the hinted final index (priority65568).
Zero profit rises-14573->-11574 ahead of base-11576, fixing R12/R11. This was not
a tie.36 archived predecessor combinations and two larger genuine contexts do
not fix the boundary. Existing246-byte suffix strict-passes. Next inspect the
remaining red/green mask tie (priority32/profit-41991) and later f/t homes, while
reconstructing the preceding function's true boundary. Best source is
session_gfx_graph201/phase_pointer_in_loop.c; no object shifting or fake padding.
See docs/research/2026-10-04-palette-initializer-lifetime.md.54 production pins and
checkpoint192/253 tests remain authoritative. Goal active, solo, no brainstorming.

Continuation200 verifies23 strict gradient negatives,9 output-preserving replays/
1026 events,6 full allocator graphs and6 independently assembled native captures.
Comma sequencing adds a loop-weighted counted use2 while preserving native bytes;
entry initialization stays charged in block kind2 and adds c1/c2 conflicts.
Chained zeros, subtraction updates and OR orders also fail. No C gain;54 pins,
checkpoint192 and its253-test gates remain authoritative. Close these source
families. Next reproduce canonical and archived phase_01 palette initializer
contexts, verify roots/suffix, then trace its base/zero allocation and scheduling.
Historical phase_01 is1504 bytes at2A56A (-12),227 body differences, not a match.
See docs/research/2026-10-04-gradient-sequencing.md. Goal active, solo, no brainstorming.

Continuation199 freshly reproduces the248-byte gradient's six-byte mismatch.
7 strict controls (6 new/1 carried),8 output-preserving replays/820 events,6 full
allocator graphs and6 assembled captures are authenticated. ar/ag/db tie at
priority65538/profit41390; sorting assigns R5/R12/R11 instead of R11/R12/R5.
Expanded additions alter first-use order but add a loop-weighted assignment cost2;
red totals65540 rather than65538. Shared-zero forms also fail. Offline ar priority
-1/-2 would fix only the desired homes, but no actual source does so. All65535
nonempty register-hint toggle combinations fail on the fixed model; this is not
native matching credit. Frontend status5 was verified as the native warning status,
correcting a harness assumption. No C gain; checkpoint192/54 pins remain current.
Next test genuine expression/lifetime changes preserving compound-update cost;
check actual graphs before retention. See docs/research/2026-10-04-gradient-allocation-tie.md.
Goal active, solo, without brainstorming; denominator and verifier unchanged.

Continuation198 verifies8 strict controls (6 new/2 carried),5 output-preserving
replays/553 events,5 full allocator graphs and5 native assembly captures. Staged
start coalesces with half in R12 and retains the16-byte mismatch; separate phase
is also byte-identical. Staged mirror takes R4, k R5, phase R6 and changes protected
context. Three mirror-hint/initialization controls also fail. No C gain;54 pins
and checkpoint192 remain authoritative. Fresh report:44 incomplete units/68918
bytes. Park these wave forms. Next reproduce248-byte gradient29F94's prior six-byte
home swap and capture its full allocator graph before a source experiment; do not
repeat continuation42's helpers/initialization/permuter families. See
docs/research/2026-10-04-wave-staged-lifetimes.md. Goal active, solo, no brainstorming.

Continuation197 verifies5 strict controls (2 new source forms/3 carried),
5 output-preserving replays/2812 events,864 scheduler nodes/1984 edges and two
complete37-candidate allocator graphs. The final scheduler is SHCASM. Baseline
j-store->phase-store dependency contradicts ROM order; j after phase conversion
corrects it but removes j's priority9 conflict with the phase value. Phase profit
falls -29132->-32772 around k's unchanged -30251, reversing R4/R5 already in
SHCMDL. This is not a SHCGEN scratch issue. Two new phase forms both differ61
bytes. No C gain; checkpoint192 and54 production pins remain authoritative.
Next preserve phase-store before j-store and address the genuine phase/k conflict
cost ordering, then the separate tail tie. See docs/research/2026-10-04-wave-stack-store-order.md.
Goal active, solo, without brainstorming; denominator and matching rules unchanged.

Continuation196 verifies6 strict negatives and6 output-preserving SHCMDL
replays/3531 events. Four array lookup decisions agree with independent hardware
write watches: the chained stores share before either clears the expression list;
split stores clear it at419CDD->4203D0 between address uses. The next board load
gets a new tag, preventing array sharing. Const pointers are byte-identical to
non-const controls. Two setup reorders worsen10 differences to17/55. No C gain.
Close these split-store/const-pointer avenues. Next inspect SHCGEN scheduling of
the final attribute OR versus the j stack spill while preserving chained stores.
See docs/research/2026-10-04-wave-store-invalidation.md. Production checkpoint192,
54 pins, independent clean builds and253-test gates remain authoritative. Goal
active, solo, without brainstorming.

Continuation195 verifies17 strict negatives and18 output-preserving SHCMDL
replays/7972 events. Five graph and constructor models,79 variable priorities and
230 contributions authenticate the row local's cost: (shared count1 +definition1)
*loop factor2 =4. One later generated-candidate adjustment2->8 is recorded.
Extraction creates7 baseline versus6 nested-store temporaries: shared array-base
extraction is lost, while one packed OR and the row local remain. Extra code
rebuilds the address, not the packed value; the preliminary narrative is corrected.
Explicit row bases restore length but still differ30/48 bytes. Const/helpers/casts
remain negative; no C gain.54 pins and checkpoint192 gates remain authoritative.
Next trace the array-expression sharing/invalidation rule across stores. See
research/2026-10-04-wave-row-sharing.md. Goal active, solo.

Continuation194 verifies14 valid strict negatives and10 output-preserving
replays/3138 events, with5 constructor/postorder/sort models and5 complete
allocator graphs. Moving half's first use from4th to1st fixes the predicted
speed/direction R5/R6 tie, producing an exact114-byte tail but115 other differences.
Naming the real packed-row value independently fixes the tail with31 differences;
its added local takesR4 and perturbs27 loop bytes. Const/scope/signedness do not
remove that home. Three generator mistakes are excluded and corrected, including
a clarification of the frozen193 duplicate-j control. No production changes or C
gain;54 pins and checkpoint192 gates remain authoritative. Next inspect definition/
use handling of row versus common-expression temporaries, preserving setup and
scratchR3. See docs/research/2026-10-04-wave-first-use-order.md. Goal active, solo.

Continuation193 verifies6 strict wave controls,4 output-preserving compiler
replays/241 events and2 complete37-candidate allocator graphs. Genuine preceding
scroll context preserves1338 matched bytes but leaves10 target differences.
The direction address and speed temporary tie at priority3/profit-1; SHCMDL's
sort already assigns the wrong R5/R6 order. Full normalized graphs are identical
with/without scroll context. Setup reorder and speed type controls are negative.
No production changes or C gain. The trilogy ROM copy was reverified against
MacBook/local/Nuada at13:52 UTC: all23 files and52 payloads agree. Next trace
construction/order of the tied wave candidates. See the193 research note.
Goal active, solo; checkpoint192 production/build/test gates remain current.

Continuation192 integrates the exact800-byte board-scroll function. Separate
hinted raw_hi and unsigned-short attr_mid lifetimes, pre-shift masking, original
ABC loop order, scalar short globals, countdown and last-position decrement
produce all original bytes.15 controls (12 new/3 carried),10 fresh SHCMDL
replays/5513 events,7 full26-candidate graphs and the extraction gate analysis
are authenticated. The final scheduling fix preserves the full allocator graph.
Both independent clean builds reproduce original ROM/EPROM hashes; both full
suites pass253 tests with zero skips.54 production pins verified. Initial
missing context-rom metadata failure is retained and corrected. Next inspect
existing2808A near-match evidence before choosing a fresh source change.
See docs/research/2026-10-04-board-scroll-matched.md. Goal active, solo.

Continuation191 authenticates5 strict negatives (3 new/2 carried),12 fresh
SHCMDL replays/9489 events and3 full27/26/26-candidate allocator graphs.40DF30
folds the long limit store conversion; a short limit instead folds4 promotions.
The all-constant gate40E3BF, substitution40E3DA and folded return40E41F are
observed directly. Both types retain duplicate variable/literal candidates.
Late flag and packing controls spill flag;768 offline flag-hint sets predict no
11-home match.52 pins/ROM/report unchanged;0 gain. Next observe40E580 shared
expression extraction for raw/packed hi before another source change. See
docs/research/2026-10-04-board-scroll-conversion-folding.md. Goal active, solo.

Continuation190 verifies5 strict negatives (2 new/3 carried),11 fresh SHCMDL
replays/1061 events,84 literal gates,21 constant totals/129 weighted contributions,
and66 tracked references. BCA/CBA admit the same representatives: three length-3
shared chains explain3F00 priority48->72. WideAND helper returns0 for3FF; no cheap
immediate exemption. Named flag retainsa6 in wrong home; named masks leave a
priority33 variable plus priority17 duplicate3F00 literal and spill lowmask.
Two26/27-candidate graphs verify.52 pins/ROM/report unchanged;0 gain. Next trace
named-limit conversion/short-store duplication before testing its real local type.
See docs/research/2026-10-04-board-scroll-literal-use-counts.md. Goal active, solo.

Continuation189 verifies7 strict negatives (4 new/3 carried),9 fresh SHCMDL
replays/3457 events,5 postorder/append/sort models and4 new full graphs. Native
BCA/CBA loop orderings achieve all8 main ROM variable registers. BCA preserves
identical priorities/conflicts/profits, confirming a pure tie-order effect; CBA
changes3F00 priority48 to72. Early high-word controls spill hi but swap attr/counter
and retain3FF instead ofa6.52 pins/ROM/report unchanged;0 gain. Next trace literal
collection eligibility with BCA/CBA as controls, targeting3FF versus a6 retention.
See docs/research/2026-10-04-board-scroll-candidate-order.md. Goal active, solo.

Continuation188 verifies9 strict negatives (5 new/4 carried),7 output-preserving
SHCMDL graph replays/658 events and7 complete graphs. Compound assignments merge
hi and drop cached state addresses but retain hi incorrectly.768 offline hint
subsets predict no full layout on3 fixed graphs;2 native controls confirm all
predicted positive/unallocated variable and constant homes. Genuine clear context
leaves the798-byte scalar scroll body identical and preserves656 matched bytes.
52 pins/ROM/report unchanged;0 gain. Next trace tied pointer candidate construction
before4074E0 sorting, then test only a real source change with a causal prediction.
See docs/research/2026-10-04-board-scroll-lifetime-model.md. Goal active, solo.

Continuation187 authenticates18 strict negatives (15 new/3 carried) and9
output-preserving SHCMDL replays/819 events.18 constant totals and56 tracked
literal rewrites reproduce; the early conditional mask is not among promoted
members. Three full25/25/26-candidate graphs explain hint priority increments and
constant conflict averages. Packing/compound controls remain negative.52 pins and
ROM/report unchanged;0 gain. Next compare existing high-mask control graphs to
locate changed hi webs/conflicts before choosing another genuine source edit.
See docs/research/2026-10-04-board-scroll-literal-promotion.md. Goal active, solo.

Continuation186 authenticates the40613F parameter-home write and both eligibility
models in6 output-preserving replays/199 events. The consumed input already frees
R4 after range1-2 and its working copy occupiesR12, not ROMR10: preassignment is
not itself the blocker. Full24/25-candidate graphs reproduce. Seven new controls
plus2 carried controls all reject;65536 boundary inputs verify.52 pins/ROM/report
unchanged;0 gain. Next trace individual3F00/3FF literal membership and promotion,
comparing baseline/consumed/named limit; do not repeat input aliases or bounds.
See docs/research/2026-10-04-board-scroll-input-assignment.md. Goal active, solo.

Continuation185 authenticates16 strict negative board-scroll controls and8
output-preserving SHCMDL traces/2352 events. Four complete allocation models and
75 variable totals/495 weighted contributions reproduce. Named masks and loop
updates change priorities without matching. Input alone is preassignedR4 before
normal allocation, unlike ROM copying it toR10. Next watch that assignment after
405ED1 and before414D48, comparing baseline/consumed input.52 production pins and
ROM/report unchanged;0 C gain. Two overwritten consolidated trace receipts were
reconstructed from preserved, verified native/control/event artifacts and labeled.
See docs/research/2026-10-04-board-scroll-allocation.md. Goal remains active, solo.

Continuation184 authenticates8 strict negative genuine-context controls and3
output-preserving SHCGEN traces/55 events/15 selector predictions. Incoming score
mask changes0 to6, but later selector inputs and complete bodies stay identical;
best remains13 differences. Matched316-byte effect predecessor also leaves the
following536 bytes unchanged.52 production pins and ROM/report unchanged;0 gain.
Next trace board-scroll27B50 SHCMDL priorities/interference for spilled base,
attributes and counter versus cached addresses; do not repeat old source sweeps.
See docs/research/2026-10-04-genuine-context-controls.md. Goal remains active.

Continuation183 integrates656 bytes of complete board clear278C0–27B50.
The preceding genuine function leaves recent mask0xC across function entry;
with empty caches this changes first scratch selectionR3 to requiredR1.
A consumed idx*=4 in real cache-update context restores the target boundary.
All472 prior context bytes (207 different) remain excluded;27862 is still shifted
and uncredited.15 native sources yield2 strict positives/13 negatives;8 fresh
output-preserving traces/230 events and6 selector predictions authenticate.
Both independent clean builds reproduce original ROM hashes;251 enabled tests
pass with zero skips.52 production pins. Next apply genuine preceding-context
analysis to score7658 without repeating source sweeps or forcing compiler state.
See docs/research/2026-10-04-board-clear-context-match.md. Goal remains active.

Continuation182 authenticates26 strict negative controller controls and4
output-preserving SHCMDL traces/408 events. Models reproduce33/33/28/29 candidate
profits, sorting and positive assignments. Short coordinate locals spill;
left-only frame symbols remove4 candidates but leave full output unchanged.
Signedness, flag/control flow and two-side loops do not match. Prior best35
remains; all13 roots/1236 protected rank bytes exact.50 pins/ROM/report unchanged.
Park these controller families. Next freshly compile/authenticate complete
board-clear278C0–27B50, historically22 differences, then trace setup operands.
See docs/research/2026-10-04-controller-constant-allocation.md and NEXT_TARGET.json.
No C gain; literal100% goal remains active. Work stays solo.

Continuation181 authenticates16 strict negative controller controls and6
output-preserving compiler traces. A consumed short initializer matches the
opening36 bytes and desired input-pointer homes, but tied frame/134 allocation
changes produce146 differing bytes overall; prior best35 remains. Complete
32/33-candidate allocation models reproduce.50 pins and ROM/report unchanged.
Next inspect genuine drawing expressions and tied constant partition inputs,
preserving both candidates; do not repeat seed types or assignment orders.
See docs/research/2026-10-04-controller-zero-selection.md. No C gain; goal active.

Continuation180 reduces the unretained f12fa8 controller from513 to35 differing
bytes with genuine chained initialization and the observed zero-valued call.
All20 controls reject; all13 roots and1236 protected rank bytes remain exact.
A fresh output-preserving home trace verifies tied pointer frequencies5/5 and
done frequency2. The636-byte medal-loader context independently matches ROM;
its incoming argument registers are ignored, but original C arity is unknown.
Next trace initial-zero result selection (R8 versus targetR4), then tied input
address creation order.50 pins and current ROM/report unchanged; no C gain.
See docs/research/2026-10-04-rank-controller-initialization.md. Goal active.

Continuation179 integrates the full1236-byte f12ad4 using the unchanged strict
range verifier. Four priority replays authenticate84 variable totals from428
contributions; assignment opcode5f adds a loop-weighted use. Explicit three-call
source with required mixed pointer updates produces real priorities17/15 and
all32 expected allocations. Controls32/57/24/0 differ; all13 roots nominal.
Both clean builds reproduce original ROM hashes;249 enabled tests pass with
zero skips.50 production pins. Preceding/following context is excluded.
See docs/research/2026-10-04-rank-priority-match.md and checkpoint179_rank/RESULTS.
Next inspect another unmatched function, preserving the now-matched renderer.
The literal100% goal remains active; no register forcing or denominator changes.

Continuation178 records 28 strict negative rank-display controls and three
output-preserving SHCMDL traces. All 32 candidates and allocations reproduce.
Pointer priorities are 13 for loop postincrements, 7 when consumed in calls,
and 19 for explicit assignments. Equal-profit sorting couples disjoint loops;
no real source form fixes both regions. Baseline remains32 differing bytes.
All48 production pins and ROM/report unchanged; no C gain. Next trace priority
accumulation before profit sorting. Do not repeat the recorded source families.
See docs/research/2026-10-04-rank-pointer-allocation.md. Goal remains active.

Continuation177 integrates the full690-byte f7956 using the unchanged default
range verifier. Three output-preserving SHCMDL traces reproduce complete graph
allocation: offsets at priority2 spill; real split shifts raise priority to3.
The consumed quotient assignment inside the first multiply completes the match.
All12 native controls independently resolved. Original roots, pool, return and
RNG sequence are exact; preceding f7658 remains19 bytes different and excluded.
Corrected isolated clean build and247 enabled tests pass with zero skips;
canonical independent clean build and original ROM hashes also pass.48 pins.
The first isolated gates used an unintended nested copy; old-layout logs are
excluded. See docs/research/2026-10-04-speed-allocation-match.md and
session_checkpoint177_speed/RESULTS.json. Literal100% goal remains active.
Next return to an unmatched source target using this proven consumed-expression
mechanism; do not sweep the now-complete f7956 or count its preceding context.

Continuation176 authenticates the7956 RNG/effect ABI and three whole callees.
All three RNG calls are required.15 native controls reject; best stays125/690.
Genuine staged coordinates reproduce the quotient copy but spill both offsets.
Two hardware traces preserve native REG/ILB; each offset has frequency1 and
receives a stack home.131072 arithmetic pairs verify the coordinate rewrites.
46 pins/62 prior freezes unchanged; no C gain. Next inspect allocation priority
and interference before home sorting, rather than repeat equivalent expressions.
See docs/research/2026-10-04-speed-coordinate-homes.md. Work remains solo.

Continuation175 verifies3 output-preserving parent-planning replays/63 events.
Both child results are allocated before any load emission; child links stay
stable through recipe selection. Later scheduling moves a load but does not
change the selected registers. Eight equivalent native comparison forms reject;
best stays13 differences.46 pins/61 prior freezes unchanged. No C gain.
The23-file trilogy transfer and448 shared shape bytes remain verified. Park
these score forms; next audit the genuine f7956/f17834 caller ABI and RNG order,
without dropping any RNG calls. See docs/research/2026-10-04-score-child-order.md.

Continuation174 verifies15 preference/inherited writes,209 result-slot marker
transitions and229 requests in8 output-preserving replays. Threshold preference
comes from zero recipe/parent fields. The former use_count byte is a role marker,
not source-use count. Reversed comparison inheritsR1 from its first level load
but changes load order/CMP.13 new native controls reject; assignments inside
the condition equal joint15, separate assignments and narrowing casts regress.
46 pins/60 prior freezes unchanged. No C credit; best remains13 differences.
Next inspect comparison child planning before41c984 and instruction scheduling,
using reversed control to distinguish allocation order from target load order.
See `docs/research/2026-10-04-score-register-preferences.md`.

Continuation173 verifies1606 recent-mask writes and363 complete node masks
across3 output-preserving replays. The immediate global AND contributesR2
through metadata34 andR0 through output68, producing mask5; positive labels
produce mask3. No intervening write precedes threshold allocation.16 native
controls reject; conditional/cast variants equal the15-difference context,
and named locals allocateR4/R5.46 pins/59 prior freezes unchanged. No C gain.
Next trace threshold metadata12 preference writers and result use count,
seeking a genuine source relationship that favorsR2 or keepsR1 unavailable.
See `docs/research/2026-10-04-score-recent-register-mask.md`.

Continuation172 proves conditional eligibility:335 candidate inputs/242 fit
gates and5 stable-node watches connect depth459634 to clear41A18A/self-link
419DB1. Seventeen native controls reject; new joint early exit has15 differences,
with only thresholdR1/levelR2 reversed in the guard. Best remains13. Twelve
unchanged replays/115 result selections verify. Both threshold caches empty;
recent mask5 versus3 alone changes ranking.46 pins/58 prior freezes unchanged.
Next trace recent-use mask460534 through the immediate global test and the
threshold, retaining both candidates. No C credit.
See `docs/research/2026-10-04-score-conditional-eligibility.md`.

Continuation171 explains the new candidate's global test across SHCMDL/SHCGEN:
33 AND-family flag inputs/20 literal writes and18 constant priorities verify.
The guard adds one real constant1 use (priority6->7); original407402/4074D0
rewrites it to converted symbol-9, logical4/R12. Seven replays preserve output.
13 native controls reject; six entire contexts equal the13-difference best.
46 pins/57 prior freezes unchanged; no C credit. Next trace literal membership
at414E10/414E90/4155C0 before4159E0, not backend flag manipulation.
See `docs/research/2026-10-04-score-literal-promotion.md`.

Continuation170 obtains a new best score candidate:13 target-byte differences
instead of19, with nominal roots and unchanged1456-byte context. Positive labels
recover the entire7788-77A6 threshold/level/cap sequence; four global-test bytes
and nine earlier constant-allocation bytes remain. Fresh native capture verifies.
42 original+19 labeled temporary selections,53 direct transitions,5 address
selections and5 unchanged replays verify.16 native controls remain rejected.
46 pins/56 prior freezes unchanged; no C credit. Next trace node metadata bit20
writers/recipe use: baseline global-test byte7=21, labeled candidate=01.
See `docs/research/2026-10-04-score-temporary-history.md`.

Continuation169 verifies121 result-register preferences, inherited masks,
selector choices and actual result-slot writes across3 unchanged replays.
Baseline thresholdR1 wins a free-register tie; occupiedR2/R3 lose. The int-mask
control picks thresholdR2 but levelR0, so its partial pair is still rejected.
Two consumed level locals add4 bytes and regress to667 differences. Baseline
SHC5.0r10/r26 target bytes equalr32; r10 differs in the following function.
46 pins/55 prior freezes unchanged; no C gain. Next trace the temporary
register-history requests at4239f9 around the immediate global bit test.
See `docs/research/2026-10-04-score-result-allocation.md`.

Continuation168 verifies1376 operand dependencies,185 parent masks and12
scratch selections across8 unchanged codegen replays. The immediate bit-test
recipe reservesR0; the threshold word-load recipe does not. All12 requests link
to their parent masks; the int-mask control uses the same threshold recipe.
Fixed-offset player reads contributeR14 only. Six native address/accessor
controls reject, best19 differences.46 pins/54 prior freezes remain exact.
No C gain. Next trace threshold/level result allocation and child-node live
registers before421980, rather than repeating field-address spellings.
See `docs/research/2026-10-04-score-operand-reservations.md`.

Continuation167 verifies150 release calls/600 GPR snapshots:115 cached slots
survive cleanup, with zero observed changes. Genuine local int masks move4096 to
R4 and obtain the target thresholdR3/R2 pair, but regress to43 mismatches; ushort
and unchanged-source SHC5.0r28/r31 reproduce the19-difference baseline exactly.
Four codegen replays/native capture verify;46 pins/53 prior freezes unchanged.
A model-only selector test obtainsR3 by reservingR0 without cache edits. Original
caller4227D3 ORs42C190 operand dependencies into the exclusion mask; kinds9/12
includeR0. Next trace that operand and pre-OR mask for the threshold request.
No C gain. See `docs/research/2026-10-04-score-release-and-reservation.md`.

Continuation166 rules out cache-suppression in the observed score guard. Three
read-only codegen replays preserve original output;158 lookup predictions and
270 flag writes verify. Both full contexts hit only constant3 earlier; all15 guard
lookups across three cases miss with suppression0. A144-byte authentic guard
reduction independently reproduces occupiedR2/R3 and threshold-addressR0, without
the earlier constant2/FFFF tie. Its fresh native capture matches outside comments.
46 production pins/52 prior freezes remain exact; no C gain. Next inspect operand
lifetime marking in the reduced integer-test recipe, preserving word reads/TST.
See `docs/research/2026-10-04-score-cache-lookup.md`.

Continuation165 closes the tested bit-field route: native two-byte layout places
mode at1000hex, but the generated access is a byte read versus the ROM word read.
Eight score controls reject, best19 differences; assigned mode values inside the
condition reproduce the full baseline. Separate locals and equal/shift predicates
regress. Native verifier passes;46 production pins/51 prior freezes remain exact.
Next dynamically trace the cache-suppression flag460A78 and lookup42B2B0; static
inspection shows successful lookup sets it and installation checks it. No new C
bytes. See `docs/research/2026-10-04-score-bitfield-layout.md`.

Continuation164 recovers the two-entry scratch-cache eviction policy. Search
orderR3-R0 preserves the highest-register tie; all80 decisions and1161 flag
writes verify. R3 mask4096 andR2 global address tie atage36; eviction ofR3 occurs
after threshold scratch selection, too late to fix itsR0 choice. Flag80 clears
preserve occupied40. Ten native controls reject, best19 differences. Four native
capture comparisons/eight middle/four codegen replays verify. Helper non-expansion
warning5 is matched to the original driver; its20-byte prefix remains rejected.
46 production pins/50 prior freezes and checkpoint161 coverage are unchanged.
Next test SHC's genuine bit-field layout/recipe for bit12 in a small probe; only
use it in game source if exact storage and read equivalence are established.
See `docs/research/2026-10-04-score-cache-eviction.md`. No new C bytes.

Continuation163 traces score7658 bonus-guard scratch selection. At guard entry,
all R0-R3 cache slots are empty;7770-7788 already matches. Planning caches the
4096 mask inR3 and a symbolic address inR2, forcing threshold addressR0 where
the ROM usesR3. Clearing only the mask cache in a diagnostic selector snapshot
predictsR3; this is not a compiler run or full solution.24 native controls reject,
best19 differences. Eight captures,16 middle/16 codegen replays,2080 scratch
predictions and2664 target emissions verify.46 production pins/49 prior freezes
and checkpoint161 coverage remain unchanged. Next use hardware write watchpoints
onR2/R3 cache flags to identify guard installation/invalidation callers and nodes.
See `docs/research/2026-10-04-score-guard-cache.md`. No new C bytes.

Continuation162 explains the score7658 constant tie with stock compiler traces.
Constant2 and65535 both have priority2/profit-7; constant2's two terms are
line-count comparisons66/78, not score multiplications. Twelve source controls
reject; the19-byte baseline persists. Six graphs verify126 candidates/310 gates,
12 middle replays,34 constant and92 variable priorities preserve original output.
One bonus-threshold control adds a separately verified stack record. Both
checkouts retain46 production pins,48 prior freezes and checkpoint161 coverage.
No new C bytes. Next trace backend scratch selection at7788-77A4 to determine
whether the bonus-guard differences follow the earlier constant-register tie.
See `docs/research/2026-10-04-score-constant-priority.md`.

Continuation161 accepts the complete82-byte object-list gap251CC–2521E.
A consumed symbolic hardware-pointer assignment and the separate second slot
address restore hw priority5 without the redundant numeric-pointer copy.
Four merge traces observe no merges; actual weight lists5/7/6/5 explain the
initializer changes. Eight native controls/16 middle replays/68 scores,
42 allocations/122 gates,74 variable contributions/20 priorities verify.
All2532 context bytes/nine roots and both previous retained ranges remain exact.
Production adds one c-range, with default verification of five outside loads.
Isolated clean build and245 enabled tests pass; independent canonical clean
build passes after confirmed transfer. The first transfer-overlap run failed
and is excluded.46 production pins, reports/native objects and original
ROM/EPROM hashes agree. No denominator/runtime/proof/compiler changes.
See `docs/research/2026-10-03-object-list-compiler-breakthrough.md`.

Continuation160 closes the mixed named/direct destination in F200. The
actual two stores form a self-bound priority2 pointer group. The normal gate
returns0 but binding excludesR4-R7; priority2 also excludes saved registers,
so the pointer spills. Fifteen allocations/31 gates and native/capture/two
middle replays verify. Body152,33 nominal differences, all strict ranges fail.
44 production pins/45 previous freezes persist. No C credit. Next investigate
initializer merging for the object251CC hardware pointer, comparing the same
physical address as a number and symbol; evidence in session_obj_address161.
See `docs/research/2026-10-03-vm-mixed-destination.md`.

Continuation159 freshly reproduces F200's five-byte mismatch. Eleven native
controls/22 middle replays/145 score checks reject. Scalar result widths leave
the allocation graph unchanged; widening removes2 bytes. A consumed unsigned-
short return record followed by a signed index removes spr's v0/v3 conflicts,
keeps all preceding instructions and23 roots exact, but changes zero/address
R4/R6 instead of desiredR6/R4 (ten differing bytes). Explicit pointer and chained
stores also fail. Three traces verify41 allocations/89 gates;512 fixed-new-graph
register-hint trials find no full target.44 pins/44 prior freezes persist.
Next use split_ushort for one mixed named/direct field-address experiment;
inspect CSE/interference and stop if it collapses to an existing graph. No C
credit. See `docs/research/2026-10-03-vm-result-lifetime.md`.

Continuation158 directly traces copy merging in four typed-address controls.
Byte views merge twice, a single integer view once, distinct signed/unsigned
integer views zero times. The latter removes spills and restores six loop roles,
but b0/b1/dst0/dst1 form a four-way interference clique; the original three-
register assignment is impossible for that graph. Stop priority tuning it.
All controls remain frame108/home36/A604 and strict rejects.111 homes/564 terms,
356 candidates/1212 gates,2322 emissions/963 recipes, five actual merge calls
verify with unchanged compiler outputs.44 pins and43 prior freezes persist.
No C credit. Next freshly compile the historical five-byte F200 mismatch and
investigate consumed call-result conversions/lifetimes, preserving retained
context. See `docs/research/2026-10-03-animation-cast-merges.md`.

Continuation157 tests ordinary field expressions and preloaded destinations.
Separate stores and comma expression have exactly equal native sections: two
spr1 loads/six scale shifts, frame104, home12/frequency9. Preloading two pointers
creates a real common address and one load/three shifts, but merges three copy
records into a self-bound priority8 group barred fromR4-R7. It spills at home0,
displacing leading locals; frame108 alone does not match. Three graph traces
verify261 candidates/898 gates; generator traces1735 emissions/715 recipes;
80 homes/399 frequency terms. Both checkouts retain44 pins and42 prior freezes.
No C credit. Inferred merge code is saved as guidance, not executed-path proof.
Next test a consumed alternative address type with a surviving cast, and observe
whether copy merging changes while common-address formation remains. No compiler
or numeric allocation edits. See `docs/research/2026-10-03-animation-common-address.md`.

Continuation156 removes brightness helper copies via three consumed direct
scopes. All remain1744 bytes/frame104, spr1frequency7/home32, four reads, A604.
Explicit sprite pointers stay priority6/profit-3 inR4. Direct stores use scratch
R2/R1; byte copies useR5/R6, both unlike originalR5/R4 throughR6. Three graph
traces reproduce258 candidates/894 gates; three generator replays preserve outputs
with1716 emissions/708 recipes.78 home records/381 terms verify. Added ID copy
has the same brightness instructions but swaps wait/lastpos homes, changing10
text bytes; the initial whole-section identity assertion failure is preserved.
Both checkouts retain44 pins and41 prior freezes. No C credit. Next replace the
explicit pointer with ordinary field expressions, inspecting compiler common
address formation without a separate ID argument. A real priority4 common address
could cross the constants' profit threshold; numeric edits remain forbidden.
See `docs/research/2026-10-03-animation-direct-brightness.md`.

Continuation155 tests consumed addresses of the real brightness locals. Four
native/capture controls, eight middle replays and four home traces pass;104 home
records and508 frequency terms verify. Addressed brightness kind2/frequency5
moves homes to44/48, unlike original96/100; all frames shrink108->104 and spr1
moves36->32. Helper value registers remain wrong. A same-process graph verifies
86 candidates/294 gates and five appended memory records. Removing two ordinary
priority5 brightness candidates changes constants' mean clash priority8->9,
profits8->7: total winsR8 and loses its stack slot. Symbolic multisets preserve
separate ranges; initial unique-symbol assumption failure is recorded. Forty
single and150 paired model trials find no full target. Both checkouts retain
44 pins and40 prior freezes. No C credit. Close brightness-address forms; next
put the consumed pointer/two stores directly in the function to remove helper
argument copies while keeping brightness ordinary and spr1 addressed. See
`docs/research/2026-10-03-animation-brightness-storage.md`.

Continuation154 simplifies the consumed brightness address chain. Four native
controls and captures, eight middle replays, four home traces and one graph trace
pass. Pointer/array initializers remove the offset yet have allocated sections
exactly equal152 id_int; scaled-offset initialization differs45 text bytes and
swaps constants. Passing the pointer changes frame108->104 and regresses roles.
The smaller graph reproduces88 candidates/302 gates;40 single model trials fail,
and150 paired trials yield only the brightness priorities4->10 solution. No
source achieves it and no model mutation is production credit.107 home records
and538 frequency terms verify. Both checkouts retain44 pins and39 prior freezes.
Next test consumed address expressions for existing brightness locals to inspect
storage classification; stop offset-removal spelling trials. Home36 versus16 and
A604 boundary remain. See `docs/research/2026-10-03-animation-address-chain.md`.

Continuation153 reconstructs sort/allocation/eligibility in one compiler process
per graph, with no cross-run heap-pointer joins. Two unchanged middle replays
and the model verify177 original candidates,608 gate events and6 appended
addressed-memory records. id_int allows ID/offset/address to share a register;
array_int has a four-way clique including ID and common address, so that graph
cannot put both inR6.90 single helper-priority trials produce no full target;
250 offline paired trials for id_int produce two solutions: both offset/address
priorities6->2 or both brightness priorities4->10. These are Python-only model
changes, not source matches or authorized compiler edits. Both checkouts retain
44 pins and38 previous freezes. No C credit. Keep id_int's viable graph; retire
priority-only array_int tuning. Next inspect a genuine consumed address expression
that removes the two high-priority temporaries while preserving noninterference.
Home36 versus16 and the A604 boundary remain unresolved. See
`docs/research/2026-10-03-animation-interference.md`.

Continuation152 separates inline evaluation order from final register binding.
Seven controls keep frame108, spr1frequency7/home36 and four static reads.
An int ID removes one extra EXTS.W and reduces the local-pointer body1752->1750.
Reversing helper arguments changes evaluation order but keeps bri1/bri0/ID in
R6/R5/R4. Equal-size int controls differ in exact native text. Direct array
access moves ID toR6 but usesR4 for its common address and moves bri1 toR7.
Wide brightness parameters add two EXTU.B instructions without rebinding.
A same-run tree-to-register-table join records all argument temporaries at
priority4/profit-5, versus explicit offset/address priority6/profit-3. Seven
native captures/CFG audits,14 middle replays and7 home traces pass; models
verify189 records/959 contributions. Both checkouts retain44 pins and37 prior
freezes. All remain strict rejects atA604; no C credit. Preserve id_int and
array_int. Next inspect anonymous argument/address interference and binding
relations instead of another argument-order sweep. See
`docs/research/2026-10-03-animation-inline-bindings.md`.

Continuation151 rules out the immediate late-cache invalidation hypothesis.
Four generator traces record2321 emissions/962 recipes. Four cache traces/model
reproduce737 lookup results and133 insertion attempts. The brightness spr1
lookups miss; no spr1 insertion occurs there, and all emission snapshots lack
that reusable leaf. The only spr1 insertion is the initial assignment. Two loads
and six scale shifts are already emitted for150 direct_address before peephole.
Four genuine void one-ID/two-brightness helper controls produce four static spr1
reads and frame108. Two consumed local-sprite-pointer forms also retain all six
register roles and a shared address for both brightness stores, body1752. Value
and pointer forms without that local pointer are1750 but change loop allocation.
All put spr1 at36/frequency7, beginA604 and remain strict rejects. Four native
controls/captures,8 middle replays,4 CFG audits and12 hardware replays pass;
home models verify108 records/548 contributions. Both checkouts retain44 pins
and36 prior frozen cases. No C credit. Preserve brightness_value_sprite and
brightness_pointer_sprite; next inspect their inline argument binding/live
ranges (brightness/ID R6/R5/R4 versus originalR4/R5/R6) and spill groups. See
`docs/research/2026-10-03-animation-load-reuse.md`.

Continuation150 distinguishes alias binding, common expressions and loop hoisting.
All three const controls are allocated-section-identical to149. Shared explicit
multiplication merges both load and scale but drops spr1 frequency9->7 and
moves its home16->36. A void inline pair preserves frequency9 but retains two
loads and shifts spr1 to20. Direct *(&spr1) simplifies to an ordinary ID in the
middle tree while retaining addressed kind2: home16/frame108 and six target
register roles persist, body1758 versus149's1762, still five reads versus four.
Preloading both direct-address expressions merges the scale but gives frame104
and home32. An otherwise identical ordinary-variable control hoists that scale
outside the loop, gives ordinary kind1/frequency5/home44/frame108. Ten native
controls/captures,20 middle replays,10 CFG audits and10 read-only home traces
pass; models verify273 records and1380 contributions. Both checkouts retain44
pins and35 prior frozen cases. No C credit; all beginA604 rather thanA608.
Preserve direct_address beside148/149 controls. Next inspect late generator
load reuse and invalidation across the first brightness byte store, before
another source rewrite. See
`docs/research/2026-10-03-animation-alias-and-hoisting.md`.

Continuation149 recovers spr1 home16 with the first five homes0/4/8/12/16,
frame108, all six target register roles, R10/R2 zero test and three R9 home0
stores. Two consumed brightness references raise spr1 frequency4->9. Moving
both loads before writes does not merge them; one shared reference drops the
frequency to7, and ordinary forms give4/5. The split form initially exchanges
constants; the allocator predicts npriority+1, and the real n=n-1 statement
raises it5->6 and restores the target pair. Candidate split_refs_decrement
has1762 bytes versus1748; CFG audit finds five static spr1 reads versus four
in the original, including one extra brightness load. Other homes and A604
boundary remain wrong. Nine native controls/captures,18 middle replays,9 CFG
audits and13 hardware replays pass; models reproduce178 allocation candidates,
242 home records and1210 contributions. Both checkouts retain44 pins and34
prior frozen cases. No C credit. Preserve this home candidate beside148's
c2_mask_explicit; inspect why addressed brightness loads do not share the
original calculation before another source rewrite. See
`docs/research/2026-10-03-animation-sprite-home.md`.

Continuation148 separates the traversal scratch conflict from constant sorting.
Reversing explicit-add operands is native-identical; naming the consumed step
changes allocation but does not restore the zero test. Read-only traces/model
explain6298 scratch decisions, including708 in fA608: compound traversal leaves
last-scratchR3 and selectsR2 for the zero test; explicit traversal leavesR1 and
selectsR3. Explicitly assigning either existing c0/c2 mask adds the predicted
priority2 without changing traversal. Both recover all six target roles, the
R10/R2 zero test, frame108, first homes0/4/8/12, three R9 home0 stores and native
length1748. c2_mask_explicit also retains original xhome20. Several homes and
the A604 rather thanA608 boundary still differ; no C credit. Five native
controls/captures,10 middle replays,5 CFG audits and8 hardware replays pass.
The c2 models reproduce88 allocator candidates,50 variable priorities/220 terms
and27 homes/135 terms. Both checkouts retain44 pins and33 prior frozen cases.
Next inspect actual spr1/cnt/lastpos home uses using c2_mask_explicit, preserving
the recovered zero-test and loop-register constraints. See
`docs/research/2026-10-03-animation-traversal-scratch.md`.

Continuation147 makes the setup/loop registers coexist with a zero test from
R10. Standalone --n, n-- and n-=1 compile identically and lower header priority
6->5; constants remain exchanged. The allocator model predicts lastpos+2 as a
solution, and replacing its real += accumulation with explicit assignment
raises priority7->9 and restores all six target roles. Frame108, first homes
0/4/8/12 and three R9 stores to home0 persist. The zero test now uses scratchR3
rather than originalR2; body1740 versus1748 and several homes still differ.
Four controls/two native texts,4 captures,8 middle replays and4 CFG audits pass.
Eight hardware replays preserve stock outputs; models verify176 allocation
candidates,54 homes,270 home terms,100 variable priorities and440 weighted terms.
Both checkouts retain44 pins and32 prior frozen cases. No C credit. Preserve
lastpos_explicit and inspect initial traversal scheduling/scratch choice and
remaining home uses before further source changes. See
`docs/research/2026-10-03-animation-decrement-and-traversal.md`.

Continuation146 recovers the original header-count R10/setup R9 pair and
three word stores from R9 to home0 using a consumed standalone count decrement.
Widening the saved count to int or long also retains holdR10/mask15R9/const2R8
and total on stack, frame108 and first homes0/4/8/12. Its zero test instead
reads cached count from home44; logical-not restores EXTS.W R10 but exchanges
the loop constants again. Eleven native controls give eight distinct texts;
all remain strict rejects, with fA608 still starting atA604. Seventeen hardware
replays preserve captured output. Models reproduce356 allocation candidates,
54 home records,271 home contributions and153 initial variable priorities
from662 weighted terms. An initially failing phase comparison is explained by
two observed variable merges, including saved-count priority2+4-2=4. Both
checkouts retain44 production pins and31 prior frozen cases. No C credit.
Next test standalone pre/post decrement forms with the logical-not zero test.
See `docs/research/2026-10-03-animation-register-pair.md`.

Continuation145 initializes the real sprite home before reading the setup
value. combined_late preserves the return-store to home0 and reload after the
first call, followed by three copies back to home0; temporaryR10/countR9 still
oppose the original. It retains frame108, original main-loop roles and first
homes0/4/8/12. The early/late variants differ15/11 text bytes from143, despite
equal lengths/mismatch counts; an initial identity assertion was corrected.
A consumed spr1 brightness reference raises home frequency4->7 and moves it
44->32, but loses other constraints. Five compiles/captures,10 middle replays,
5 hardware traces and5 CFG audits pass;132 home records and644 contributions
reproduce. All44 production pins and30 prior freezes pass both checkouts.
No C credit. Retain combined_late and investigate setup/count interference
before new source controls. See `docs/research/2026-10-03-animation-home-first.md`.

Continuation144 rules out handoff order and a numeric sprite base as solutions.
Reverse handoff is identical in all allocated sections; direct handoff changes
10 text bytes and exchanges mask/constant roles. The numeric base competes for
R9 instead of causing automatic short writebacks. Four stock SHCGEN traces map
139's three R9 stores to explicit consumed copies; numeric-base copies emit R0
stores to the same destination. Five native compiles/captures,10 middle replays,
19 hardware replays and5 CFG audits pass; models reproduce442 candidates,134
home records and646 frequency terms. All44 production pins and29 prior freezes
pass both checkouts. No C credit. Retain143/137/139 as distinct controls for the
unresolved original home0/R9 materialization. See
`docs/research/2026-10-03-animation-handoff-and-base.md`.

Continuation143 combines142's loop-preserving homes with the common brightness
reset: frame108, original loop registers and homes0/4/8/12 now coexist. Header
count/setup sprite registers remain exchanged, R9 stores absent and other homes
wrong. Renaming the count to hold and naming the loop bound are verified native
no-ops; explicit decrement forms raise hold priority21 to23/25 and move it toR11.
Eight compiles (six distinct texts),8 captures,16 middle replays,24 hardware
replays and8 CFG audits pass; models reproduce706 allocation candidates,211 home
records and1034 frequency contributions. All44 production pins and28 prior
freezes pass both checkouts. No C credit. Preserve common_brightness; inspect
real count-to-hold value flow and setup global allocation versus the original
block cache. See `docs/research/2026-10-03-animation-count-constraints.md`.

Continuation142 explains the returning-helper conflict: inline-return gotos
remove the main and inner loops from SHC's loop table, lowering home frequencies
and making mask15's live ranges cross zero calls instead of15. This permitsR4;
void helpers retain six loops and rejectR4-R7. All1023 frequency contributions,
216 home records and531 allocation candidates reproduce observed compiler data.
A consumed sprite-ID initialization-call argument now recovers homes0/4/8 while
retaining six loops; frame104, loop roles and setup stores still differ. Five
native compiles/captures,10 middle replays,22 hardware replays and5 CFG audits
pass. Both checkouts retain44 production pins and27 prior freezes. No C credit.
Next inspect the real count/setup live ranges using void_call_id as the new
loop-preserving home control. See
`docs/research/2026-10-03-animation-loop-lifetimes.md`.

Continuation141 reproduces194 home-allocation records across seven graphs.
The compiler groups existing negative IDs, sums use frequencies, stably sorts
and renumbers them. A visibility-only inline lookup recovers three R9 stores
at home0 with frame108 and sel/tbl homes4/8, while main-loop roles and spr1's
home remain wrong. Three native compiles/captures,6 middle replays,7 hardware
traces and3 CFG audits verify; no new C credit. All44 production pins and26
prior freezes pass both checkouts. The23 MacBook ROM files still match on all
three hosts. Next inspect helper-return loop graphs and frequency contributions
while preserving this setup control. See
`docs/research/2026-10-03-animation-home-frequencies.md`.

Continuation140 verifies624 observed allocation candidates across seven graphs,
including an anonymous long prebinding and symbol-based trace labels. A genuine
common brightness reset restores holdR10/mask15R9/constant2R8/total-stack together
with139's three R9 stores, but frame112/home36 remain wrong. Single-home forms
restore frame108 and loop roles but allocate the setup value toR10, with home12.
Five compiles/captures,10 exact middle replays,19 hardware replays and5 CFG audits
pass. All44 pins and25 prior freezes verify both checkouts. No C credit. Next
inspect negative-ID home allocation/coalescing while preserving all recovered
constraints; keep139's original brightness structure as a separate control. See
`docs/research/2026-10-03-animation-graph-and-homes.md`.

Continuation139 proves inline-return goto/label boundaries split138's setup
cache. Direct consumed pointer operations join the setup into one five-use block
and recover all three R9 short stores plus the legacy call conversion. A shared
short with scoped pointers puts all three stores at home32 in a108-byte frame;
original home0, loop register roles and exact bytes remain wrong. Nine native
compiles/captures,18 exact middle replays,12 hardware replays and9 CFG audits pass.
All44 pins and24 prior freezes verify both checkouts. No C credit. Next compare
this source's global interference and short-home ordering against137, retaining
134/137 as controls. See `docs/research/2026-10-03-animation-inline-boundaries.md`.

Continuation138 traces SHCGEN before peephole optimization: neither the baseline
nor137's cached pair emits R9 home stores, and none uses stack-temporary allocation.
Addressed by-value helper arguments prevent inlining; scoped copies inline but
split spr2 into four block candidates with use counts2,1,2,1 and no cache. Ten
compiles/captures (eight distinct sources),20 exact middle replays,8 hardware
replays and10 CFG stack audits verify. All44 pins and23 prior freezes pass both
checkouts. No C gain. Retain134/137; next inspect scoped-copy alias boundaries
against137's three-use chain before another source experiment. See
`docs/research/2026-10-03-animation-codegen-materialization.md`.

Continuation137 makes the block-cache prediction concrete. Mixed signed-offset
and array-index field expressions raise spr2 setup uses2->3 and allocate R9;
using one expression kind for all four fields restores count2 and no cache.
The signed-three pair preserves holdR10/mask15R9/constant2R8/total-stack and
frame108. Default argument promotion restores original EXTS.W R9,R4 atA75E,
but spr2 homes44/40 and missing R9 writebacks remain wrong. Nine compiles/captures,
18 exact middle replays,10 hardware replays and9 CFG stack audits pass. All44
production pins and22 prior freezes verify in both checkouts. No C gain. Next
trace cached-short materialization in SHCGEN with the signed-three pair and134
control. See `docs/research/2026-10-03-animation-cse-cache.md`.

Continuation136 closes the address-taken spr2 block-cache hypothesis. Eight
native compiles/captures,16 exact middle replays,23 hardware replays and8 CFG
stack audits pass. Address flag4 bypasses ordinary WEB construction and rejects
candidate-list insertion at SHCMDL415781; all tested symbols have storage5 and
pass memory grouping, ruling out the storage-class hypothesis. The ordinary
baseline inserts two candidates but their use counts2/1 fail the minimum3.
Old-style by-value helpers do not match; the pointer-returning one is native-
identical to its prototyped control. All44 production pins and21 prior freezes
pass both checkouts. No C gain. Retain continuation134; next trace its setup
expression chain and common-subexpression sharing without taking spr2's address.
See `docs/research/2026-10-03-animation-address-cache.md`.

Continuation135 tests15 sprite-ID conversion/alias/helper controls. Three cast
controls are native-identical. An inline-reference helper used in setup and loop
recovers1748 bytes, frame108, spr2 slot0 and selection slot4, but loses total/mask
register roles and lacks original R9 writebacks. It remains only a diagnostic
contrast; continuation134 remains the register-correct candidate. Twelve captures,
24 exact middle replays and15 CFG stack audits pass. The verifier now resolves
inline diagnostic records by function name while still requiring36 emitted
functions; the initial indexing failure is retained. All44 production pins and
twenty prior freezes pass both checkouts. No C gain. Next trace address-taken
scalar caching. See `docs/research/2026-10-03-animation-sprite-conversions.md`.

Continuation134 realizes the allocation model's prediction through separate
initial brightness assignments. Constant 63 priority rises 9->10, recovering
hold R10, mask15 R9, constant2 R8, total on stack, and the 108-byte frame.
The routine remains unmatched: 1716 vs 1748 bytes at A604 vs A608, with different
stack slots. Four native compiles/captures, eight exact middle replays, twelve
hardware replays and five CFG stack audits pass; 344 candidate predictions match.
All 44 production pins and nineteen prior freezes pass both checkouts. No C gain.
Next explain original sprite-ID R9-to-slot0 stores/reloads during setup. See
`docs/research/2026-10-03-animation-allocation-tie.md`.

Continuation133 joins hold's two live ranges through genuine increment/mask
source statements, recovering original holdR10 and mask15R9. Total still takesR8
and constant2 receives no register; frame104 remains wrong. Twelve new native compiles/captures,
24 exact middle replays,26 hardware replays and13 stack audits pass. The model
verifies1121 candidate predictions. Initialization, while-loop and flag-equality
controls do not solve the remaining tie. All44 production pins and eighteen prior
freezes pass both checkouts. No C gain. Next inspect actual total/constant2
interference and tie ordering. See
`docs/research/2026-10-03-animation-hold-live-ranges.md`.

Continuation132 audits original and five native candidate stack lifetimes.
Consumed staged sprite offsets remove two persistent pointer caches and end
spr2/c1 slot reuse, reducing the frame112->108 to match the original size.
The routine remains unmatched:1694 vs1748 bytes, A604 vsA608, total stillR8
and hold spilled. Five compiles, three new captures and six exact middle replays
pass; all44 production pins and seventeen prior freezes pass both checkouts.
No C gain. Next remeasure allocation on this changed graph before applying any
priority prediction. See `docs/research/2026-10-03-animation-stack-lifetimes.md`.

Continuation131 traces total priority to ten real contributions totaling15.
Initial/reset assignment chains and their combination all preserve those weights
and the unwanted R8 allocation. Four native compiles, eight exact middle replays
and four hardware priority replays verify200 completed priority groups and40
source-correlated total contributions. All cases remain1676 bytes/frame112 at
A604, versus original1748/frame108 atA608. No C gain. All44 production pins and
sixteen prior freezes pass both checkouts. The hypothetical priority12 remains
unrealized; next audit original total slot12 accesses and actual lifetimes,
accounting for temporary argument pushes. See
`docs/research/2026-10-03-animation-total-priority.md`.

Continuation130 verifies611 candidate sort/profit/allocation predictions across
seven real source forms. Signed wide step types are native-identical; short step
types do not fix allocation. A conditional expression for only the final step5
choice removes constant5 while preserving constant2 priority and all six native
division calls. Still unmatched. On that observed graph, lowering total priority
15->12 predicts original holdR10/mask15R9/constant2R8 and total spilled. Next trace
actual total-use contributions. Nine compiles, fourteen middle replays and
fourteen hardware replays pass. All44 production pins and fifteen prior freezes
pass both checkouts. No C gain. See
`docs/research/2026-10-03-animation-step-allocation.md`.

Continuation129 isolates count promotion: short cnt merges with n in the native
register table and restores a register zero test. With chained brightness it
emits original EXTS.W R10,R2, but the routine remains displaced and unmatched:
1676 bytes / frame112 versus original1748 /108. Nine compiles, six independent
captures and twelve exact middle replays pass. All44 production pins and fourteen
prior freezes pass both checkouts. No C gain. Next inspect step arithmetic and
constant2/5/15 live ranges: original2 occupiesR8, but draft total occupiesR8.
See `docs/research/2026-10-03-animation-count-promotion.md`.

Continuation128 closes the animation-call interface hypothesis: all three real
prototype/address-conversion controls reproduce the full native baseline. Traces
show five call variables remain unbound before general allocation and then spill.
Chaining the three real brightness pairs reduces constant63 priority18->9 and
moves spr2 intoR8, but grows the frame112->116 versus original108. Equal1748-byte
length is not a match: roots remain four bytes early and1540 bytes differ.
Five compiles, three captures, six exact middle replays and five hardware replays
pass. All44 production pins and thirteen prior freezes pass both checkouts.
No C gain. Next investigate cnt/n promotion reuse: ROM retests n fromR10 while
the draft reloads an anonymous long from stack48. See
`docs/research/2026-10-03-animation-binding-and-brightness.md`.

Continuation127 recovers ACDC's palette/value registers through actual argument
conversions. Hardware observations around SHCMDL405220 show the draft binding
scalar locals toR4/R5 before general allocation; pointer/int conversion nodes
leave them unbound, producing originalR11/R13 without changing allocation scores.
Three captures, six exact middle replays and three binding traces pass27 target
profit checks. Real count/sequence member expressions recover64 instruction
identities; six operations still reorder, the root remains72 bytes early, and
pools differ. All seven emitted controls fail strict matching; one commuted
subscript is compiler-rejected. No C gain. All44 production pins and twelve prior
freezes pass both checkouts. Next apply the interface evidence to A608's f253bc
pointer-versus-long declaration and its three actual address arguments.
See `docs/research/2026-10-03-palette-argument-binding.md`.

Continuation126 closes three legacy callback-interface controls and an explicit
guarded busy loop: all four reproduce the full native baseline exactly. A real
named busy pointer spills and grows the local frame12->16, still below original44.
Three native captures, six exact middle replays and two hardware traces validate
129 A226 profit records and136 contributions to62 constant priorities. Literal512
scores9 and winsR8; the busy address scores7 and loses. Guarded-loop spelling does
not change these totals. No C credit; all44 production pins and eleven prior
freezes pass both checkouts. Next investigate ACDC's consumed palette locals and
count/sequence member expressions rather than repeating these A226 hypotheses.
See `docs/research/2026-10-03-menu-call-and-loop-allocation.md`.

Continuation125 compiles36 real menu/renderer bodies in ordinary contiguous
source, applying124's known-callee gate without fake stubs or padding. A226 is
four bytes short; A608 andACDC contribute another72 missing bytes beforeAD80.
AD80/AF8C/B2F4/B352 have original lengths but shifted roots and no C credit.
Four changed prefix bytes are authenticated internal function-pointer relocations,
not production regressions: the diagnostic stays unintegrated. First302 data
bytes match; full data does not. All44 production pins and ten prior freezes pass
on both nuada checkouts. Both23-file trilogy ROM copies still match the recorded
source manifest; fresh MacBook SSH timed out. Next trace the earliest A226
frame/allocation difference in this real context. See
`docs/research/2026-10-03-genuine-menu-context.md`.

Continuation124 identifies SHC's function-address candidate gate. Clean settings
source still fails four shared-pool displacement bytes; genuine preceding input
context places following roots74 bytes early. Reconstructed real renderer
controls change symbol kind2 to1, so SHCMDL415C20 excludes their addresses before
priority scoring. Four exact native captures, eight middle replays, four hardware
gate replays and374 profit checks confirm this. The separate-section three-callee
diagnostic reduces root displacement to22 bytes early but remains unsupported
and unverified, with zero C credit. Next investigate genuine compilation-unit
ownership through the text callees; do not restore old fake stubs/padding or
repeat local seed-variable controls. See
`docs/research/2026-10-03-shc-callee-candidates.md` and
`tools/shc_probe/cases/session_settings_context124/ANALYSIS.json`.

Continuation123 closes twelve dirty-bit seed/helper source controls with no new
C credit. Three native captures, six exact middle replays and six GEN hardware
replays verify248 scratch predictions and219 register-profit records. The named
seed and mask are distinct noninterfering WEBs sharingR4; the inline helper gets
seedR5 but adds an index copy and moves the result toR10. Four seed widths and
using the seed for the real loop increment reproduce the named-seed bytes.
These equivalent source forms are closed. See
`docs/research/2026-10-03-save-seed-allocation.md` and
`tools/shc_probe/cases/session_save_dirty123/ANALYSIS.json`.

Continuation122 corrects the EEPROM block calling convention using genuine
identifier-list definitions and no-prototype declarations across all five save
caller contexts. All2728 EEPROM bytes and880 retained save bytes remain exact.
Six sign-extension instructions in excluded save context are recovered, but the
writer/reader still fail full matching. Twenty-four source controls and four
exact middle replays explain the remaining allocation gap. The original int
prototype exclusion was an inference, not a uniquely proven source signature.
Two independent clean builds and243 enabled tests pass;44 pins agree. No new
C bytes are claimed. See `docs/research/2026-10-03-save-legacy-call-interface.md`
and `tools/shc_probe/cases/session_checkpoint122_save_abi/RESULTS.json`.

Continuations119–121 added reference evidence, with no additional C credit.
119 verified startup negative controls and traced the HUD load-order constraint
through GEN, PEP and assembler scheduling. 120 copied and verified the supplied
arcade/console inputs and established two authentic TGM2/TGM2+ save compiler
profiles. 121 copied all 23 files from macbook's TGM_trilogy/Roms directory to
both this machine and nuada, identified 40 duplicate TGM2/Plus payloads, and
verified 448 shared shape bytes across all 28 rotations in TGM1. The remaining
new payloads are TGM1 and board firmware. Details and limitations:
`docs/research/2026-10-03-hud-scheduling-history.md`,
`docs/research/2026-10-03-paired-rom-compiler-reference.md`, and
`docs/research/2026-10-03-trilogy-rom-reference.md`.

Validation: independent clean `make split check report` builds pass both
original EPROM SHA-1s and combined SHA-1
`c84cf538962ddbb377290301d76d75d8b542e5a2`. The tool suite passes 243 enabled
tests in the isolated checkout, zero skips. Canonical and isolated builds have
identical 44 production pins, report, linked native code and retained bytes.
The original compiler objects differ only in compiler comment metadata.

Continuation75 investigates the unchanged SHC compiler directly. Eight source
controls establish the medal literal-pool ordering mechanism; shcasm.exe's
append/index/emission routines corroborate it. Declaration-swap predictions pass
with identical linked bytes. No additional production bytes are claimed.
Evidence: `docs/research/2026-10-02-shc-literal-pools.md` and
`tools/shc_probe/cases/session_compiler_stages75/ANALYSIS.json`.
Continuation76 recovers allocation diagnostics from unchanged shcmdl.exe.
Eight private normal/debug replays reproduce .reg/.ilb exactly; the priority
minus average conflicting priority formula passes all 59 logical-register
records. Two genuine address-hoisting candidates are rejected, without credit.
See `docs/research/2026-10-02-shc-register-allocation.md` and frozen case76.
Continuation77 isolates the 2E4C mismatch to shcgen temporary selection.
Read-only hardware breakpoint traces and a recovered model agree on all 63
observed register choices. At the disputed extension, last-used R3 is penalized
and descending order picks R2 over R1. The original .sua stream is reproduced;
traced/control .sua/.asa agree. Captured .asa replay offsets differ and are
explicitly retained as a limitation. No production bytes added.
See docs/research/2026-10-02-shc-scratch-registers.md and frozen case77.
Continuation78 tests nine genuine division/comparison source forms. All fail
unchanged verification. Three traced representatives validate 94 more scratch
choices and 35 logical-register score records. Explicit comparison casts retain
the complete baseline scratch trace; ordinary assignment splits count into two
logical values and produces 27 differing bytes, independently of added casts.
See docs/research/2026-10-02-shc-source-forms.md and frozen case78.
Continuation79 observes that recipe builder directly. The baseline short-to-int
conversion requests an unrestricted scratch register (preferred mask zero);
the promoted control has an existing R4 destination. All63 prior scratch states
are unchanged under the extra hardware observation. Two short-variable forms
are rejected, one reproducing baseline and one shifting roots. No coverage gain.
See docs/research/2026-10-02-shc-conversion-recipe.md and frozen case79.
Continuation80 resolves that medal-loop conflict. Hardware priority traces
show postincrement scores7, ordinary assignment19, compound assignment13, and
register storage adds65535. The predicted ordinary assignment recovers the
original R14 allocation and exact572-byte context. New src/medal_draw_216d0.c
retains210 bytes; existing skill/tail sources remain unchanged. Two independent
clean builds pass original hashes;230 enabled tests pass with zero skips.
See docs/research/2026-10-03-medal-compiler-breakthrough.md and checkpoint80.
Continuation81 resolves the board-update allocation conflict. The register-old
control reduces eight differences to four; a chained copy produces an exact
1,412-byte function. Genuine eight-function context excludes the later legacy
dead-code hint. Ten shared literal loads pass default verification. Independent
clean builds reproduce original ROM hashes; 232 enabled tests pass. Three scoped
hardware replays reconstruct 420 priority totals and preserve .reg/.ilb exactly.
See docs/research/2026-10-03-board-compiler-breakthrough.md and checkpoint81.
Continuation82 diagnoses the discarded board-word read in182-byte f26264.
Sixteen genuine read/storage/address controls fail default matching. Live SHCMDL
traces show418E10 drops its unused assignment, then4140D0 deletes the ordinary
read; a narrow volatile read survives but still mismatches scheduling. Four
normal/debug and five hardware replays preserve.reg/.ilb;14 tree snapshots and
the original ROM establish the mechanism. No production bytes or rules changed.
See docs/research/2026-10-03-shc-dead-read.md and frozen session_board_read82.
Continuation83 proves the observed volatile read creates an all-register barrier
in SHCASM. Fourteen buffers,182 nodes and414 dependency edges respect the live
selected order. Six assembler replays preserve native sections. Fresh stage-entry
capture fixes stale-input replay; its limits and initial failed trace are saved.
Four r10/r31 controls reproduce the r32 target bytes and fail default matching.
No production bytes added.31 pins, original hashes and reports remain current.
See docs/research/2026-10-03-shc-read-scheduling.md and session_read_schedule83.
Continuation84 applies allocation evidence to the board queue producer2733A.
Register k changes priority3 to65538, reducing34 differences to9. Naming the
real record pointer gives it priority2/R4 and removes the final9. All390 bytes
pass unchanged verification;590 genuine context-only bytes remain excluded.
Three native captures,6 exact middle replays,34 producer profit checks and33
independently resolved relocations corroborate the mechanism.234 enabled tests
pass with zero skips; checkpoint84 records two independent clean builds and33
production pins. See docs/research/2026-10-03-board-queue-compiler-breakthrough.md.
Continuation85 tests10 genuine tile-writer controls; all retain432 protected
preceding bytes but fail complete-function matching. Register row/record hints
expand the frame to48. Moving the consumed clip assignment into the first guard
lowers priority12→8, spills clip, restores yy/R7 and the original32-byte frame.
It remains4 bytes too long and raw-negative.8 captures/16 exact middle replays
and221 WEB profit checks pass. Symbol-alias joins avoid unstable logical IDs;
one compound-control alias remains explicitly unjoined. No new coverage.
See docs/research/2026-10-03-tile-compiler-allocation.md and session_tile_priority85.
Continuation86 measures the row priority directly:10→16 for two compound steps,
13 for the final compound step. Ordinary counter increments give xx19/yy14 and
restore R6/R7/R14 ordering. A genuine record byte-address update gives priority9
and originalR11, with tileR10 and iteratorR5. The remaining36-byte frame and
swapped zero/divisor registers still fail matching;416 raw differences remain.
11 controls/22 exact middle replays/3 hardware replays validate308 WEB scores
and132 completed priority totals. Incomplete wrapper observations are excluded.
No production change or coverage gain. See docs/research/2026-10-03-tile-row-priorities.md.
Continuation87 recovers SHCMDL's actual profit sort. The model exactly predicts
102 captured candidate positions; all102 live score calculations, including
constants, agree. Zero/divisor tie at1 and sort into the reversed ROM allocation.
Three named-value controls preserve432 preceding bytes but fail full matching;
three native captures and six middle replays are exact. Stack reflection confirms
nine groups instead of eight, with y inR8 and py spilled. Next combine y's
existing decode/division while preserving the signed-word conversion, then test
whether py receivesR8. No production gain; checkpoint84 and all33 pins unchanged.
See docs/research/2026-10-03-shc-profit-sort.md and frozen session_tile_sort87.
Continuation88 tests eight bounded decode/address controls. Separating the two
signed-word decoded values lowers quotient priorities and restores py/R8,
divisor/R13 and zero/R12 alongside seven expected variable roles. The following
entry is2769E and target differences fall416→330, but the frame remains36 rather
than32. Original227 reachable instructions/four calls also occur in this failed
candidate. A cached row offset atSP+16 already exists as synthetic symbol−3 in
the pre-allocation tree. Next observe earlier optimization stages for its first
creation; the physical allocator consumes this existing temporary. Eight native
captures,16 exact middle replays and230 WEB score checks pass. No production
change; all33 checkpoint84 pins and ROM/report checks remain exact. See
 docs/research/2026-10-03-tile-decode-lifetimes.md and frozen session_tile_decode88.
Continuation89 identifies the row-cache creator: second41C100 call at40FA16,
its41C180 expression walker,40AC50 temporary allocation and41C580 insertion.
Five unchanged hardware replays authenticate24 snapshots/7689 node observations
and two complete constructors/insertions. Four multiplication controls exactly
reproduce prior native contexts. A genuine staged row offset suppresses the
cache and shrinks the frame36→28, but changes allocations and fails442 target
bytes. Five native captures/ten middle replays/146 WEB scores pass. No production
gain; all33 checkpoint84 pins and original ROM/report checks remain exact.
Next bound a staged address/lifetime test preserving row priority; do not repeat
closed arithmetic spellings or trace the already-established creator. See
 docs/research/2026-10-03-shc-invariant-hoisting.md and frozen session_tile_hoist89.
Continuation90 closes three genuine tile-address staging forms: frames28/36/24,
following entries27690/276A2/27688, all default-rejected. Three captures/six exact
middle replays/89 WEB checks pass. Fresh rank f12AD4 context removes eleven
historical constant-false statements; the actual1236-byte body starts four bytes
early at12AD0 and has32 aligned diagnostic differences, without coverage credit.
Its p/q priorities tie at13 with swapped R10/R12 allocations. Ordinary pointer
assignment raises p to19/R13 and worsens diagnostic differences32→57. Two native
captures/four exact middle replays/42 WEB checks pass. Next trace tied allocation
ordering and repair genuine preceding layout; do not repeat rejected controls.
No production gain; both checkouts retain33 checkpoint84 pins and ROM/report
checks. See docs/research/2026-10-03-shc-rank-allocation.md and frozen cases90.
Continuation91 observes all32 rank allocation candidates before/after the actual
profit sort and physical allocator. Seven unchanged hardware replays validate224
sort positions,224 score calculations and exact.reg/.ilb. Declaration/increment
swaps preserve p/q ordering; compound increment exactly reproduces baseline.
Consumed call increments lower priority13→7 but worsen matching to48/67 aligned
differences. Five fresh captures/ten middle replays are exact. Two genuine named
x+2 prefix controls yield1084/1100-byte f12608, not required1104; seven fresh
controls all fail default proof. Original keeps x+2/R8 while clean spills it and
retains110/R10. Next map those competing prefix WEBs and choose a measured source
control. No new coverage; both33-pin production checks and original ROM/report
remain exact. See docs/research/2026-10-03-shc-rank-sort.md and frozen case91.
Continuation92 restores genuine rank context boundaries. Naming the consumed
short x+2 value gives priority10, compound staging11, ordinary staging12/R8.
Naming the eleven actual color40 arguments gives priority12/R9, displaces110,
and restores f12608's1104 bytes plus nominal12A58/12AD4/12FA8 roots. The target
now has32 positioned differences; its preceding context remains50 bytes different
and unretained. A start-pointer control lengthens rank by4; a counter-assignment
control changes its intermediate graph and shrinks it by72, invalidating the
fixed-table sensitivity prediction. Seven regenerated controls (five new native
compiles), seven fresh captures/fourteen middle replays/five hardware replays
verify162 sort positions and scores. No coverage gain; both33-pin production
checks and original ROM/report remain exact. Next use best_context.c at nominal
addresses to repair remaining rank windows while preserving loop shape. See
 docs/research/2026-10-03-shc-rank-context.md and frozen session_rank_prefix92.
Continuation93 closes five shared-value rank controls. Both char-flag forms
exactly reproduce the nominal32-difference baseline; named-delay forms match
each other but fail212 bytes; register delay fails1167 and shifts the next root.
Direct4159E0 hardware observation explains literal90 priority72 as six4*3
contributions, versus variable37=1+6*6; register storage adds65535. Six unchanged
hardware replays reconstruct31 constant and65 variable totals from140/335
contributions. Five native captures/ten middle replays pass; all source controls
remain default-rejected. No new coverage;33 production pins and original ROM/
reports pass in both checkouts. Next inspect the independent coordinate/rank
recurrence window using92's genuine aligned best_context.c; preserve loop shape
and literal category. See docs/research/2026-10-03-shc-constant-priority.md and
frozen session_rank_flags93. Continue solo without brainstorming.
Continuation94 locates rank recurrence creation inside4015D0 and4022D0.
Three unchanged hardware replays show mode3 identifiers−1/−2/−3 followed by
mode1 pointer−4, coordinate−5, rank−6;22 constructor snapshots include reuse−1
and five creations. Addition reversals compile identically to nominal32-diff
baseline. Equivalent if chain and three explicit-counter forms fail boundaries.
Explicit rank has priority19 but suppresses all three mode1 recurrences already
inside4015D0, explaining why allocation-only predictions fail. Seven native
captures/fourteen middle replays/223 profit checks pass;30 hardware snapshots
contain11887 node observations. No new coverage;both33-pin production/ROM/report
checks pass. Next trace baseline versus explicit-rank candidate eligibility and
traversal, including4022D0's inferred three-candidate limit. See
 docs/research/2026-10-03-shc-rank-recurrence.md and frozen session_rank_recurrence94.
Continue solo without brainstorming; goal active with no external blocker.
Continuation95 proves why explicit counters suppressed recurrence creation:
401830 rejects top-level comma opcode0x6C without descending to i++; separate
statements restore recognition. Both variants pass the broader4015D0 loop gate.
Original40233D directly enforces a three-recurrence cap: baseline skips wait as
fourth candidate; explicit rank makes wait third, creates−6 for it, and spills i.
Nine new source controls remain default-rejected, including separate updates,
three wait forms, and named per-iteration expressions. Nine native captures,
eighteen middle replays,300 profit checks and nine hardware replays pass.
No matching-byte gain;both33-pin production/ROM/report checks pass. Next inspect
candidate ordering/reuse and copy elimination in rank_expression and
coordinate_expression before related source changes. Keep92's nominal32-diff
baseline. See docs/research/2026-10-03-shc-induction-gate.md and frozen
session_rank_gate95. Previous94 and this turn yielded evidence that changes the
next action; no external blocker exists. Continue solo without brainstorming.
Continuation96 observes candidate ordering for named rank/coordinate controls.
Staging wait first restores the selected pointer/rank/coordinate set, but named
copies survive and change interference. Direct41CC30 observation replicates
call nodes7→20 and each named identifier's references2→6. Moving declarations
outside the loop is byte-identical; widening retains priority4 copies and spills
them; sequenced comma-body forms also fail. Ten new controls all default-reject,
with no improvement over92's nominal32 differences. Ten native comparisons,
twenty middle replays,395 profit checks and ten hardware replays/124 snapshots/
55016 nodes pass. Both33-pin production/ROM/report checks pass;new coverage0.
Park staged aliases and counter rewrites. Next inspect the independent mode0
pointer tie using existing external-declaration ordering and original graph;
do not repeat91's local declaration/increment controls. See
 docs/research/2026-10-03-shc-expression-order.md and frozen session_rank_expression96.
Previous95 and this turn provided actionable compiler evidence. Goal remains
active;no external blocker. Continue solo without brainstorming.
Continuation97 closes eleven rank controls. Three external declaration orders,
three named bounds, factored multiplication and three scoped-counter forms all
reproduce the full baseline context exactly; multiply/shift worsens32→61.
All retain nominal roots and p/q priorities13/profits−10 with wrong R10/R12.
Three unchanged hardware replays show literal3 priority24=6*(4*1), even for the
extra textual multiplication3;150 products reconstruct33 constant priorities.
Eleven native comparisons/twenty-two middle replays/352 profit checks pass.
No coverage gain;both33-pin production/ROM/report checks pass. Fresh inventory
records73422 remaining bytes in47 units. Park the rank source family and refresh
VM F200–F292 next: stillASM, genuine best_current.c hash e55a6b158e63… has an
archived five-byte R5/R6 result/zero mismatch requiring fresh compilation.
Trace F270–F286 with the newer compiler models; preserve both existing VM ranges.
See docs/research/2026-10-03-shc-symbol-controls.md and frozen session_rank_symbols97.
Previous96 and this turn yielded evidence that changes the next action. Full
goal active;no external blocker. Continue solo without brainstorming.
Continuation98: F200 allocator diagnosis, no new matching bytes. Fresh genuine
23-function baseline preserves every root, rejects F200 with five bytes, and
passes retained F292/F4C6 ranges.11 native comparisons,22 exact middle replays,
143 score checks,5 hardware sort replays (65 positions),148 scratch predictions.
The result/zero swap originates in SHCMDL: register spr fixes it but unstable
sorting reverses equal-score x/y, causing36 earlier differing bytes. Shared long
zero is whole-context identical; other shared-zero/destination controls regress.
Declaration/load order cannot reorder the initial candidate list. A fixed-graph
model reproduces26 observed assignments; no exact solution among256 local-hint
combinations. Model-only x/y list swap works but has no source realization.
Next trace415920 candidate append through414E90 (call41512F) and405EA0 list copy;
do not repeat the closed declaration permutations. Both production checkouts
retain33 pins and ROM/report metrics. See docs/research/2026-10-03-shc-vm-result-allocation.md
and frozen session_vm_result98. Full100% goal ACTIVE, solo, no brainstorming.

Continuation99 observes F200 candidate construction: eight unchanged hardware
replays authenticate104 appends, in exact list/sort-input order. Candidates are
created from eligible uses, explaining why declarations/initialization swaps do
not reverse y/x. Genuine advance-x lookup reverses their creation order while
preserving the interference graph and producing all13 target allocations, but
changes arithmetic scheduling and fails57 bytes. Nested/combined operand swaps
normalize identically; row20*y+y raises y priority2 to3 but changes arithmetic
and next root; factored21 forms reproduce the failed register-result control.
Nine native comparisons,18 exact middle replays,156 score checks pass; all raw
F200 proofs fail. No new coverage. Park these F200 forms. Next freshly compile
current src/objfile_248a8.c and trace the independent82-byte251CC three-register
cycle, protecting both retained ranges; do not repeat453 archived permutations.
See docs/research/2026-10-03-shc-web-creation.md and frozen session_vm_web99.
Full100% goal active; no external blocker. Continue solo without brainstorming.

Continuation100 refreshes the82-byte251CC object gap: baseline19 differing
bytes, nine nominal roots, both retained ranges exact. The eight-candidate
allocator and16-position sort observations agree with the model. Real explicit
updates raise k5→11 and i5→7; consuming the real hardware store as the next-list
index lowers s16→13; explicit final decrement raises k11→13. This actual source
produces the desired allocation and exact first60 bytes, but its final in-place
decrement emits80 instead of82 bytes and moves2521E→2521C. Consuming that final
assignment restores82 bytes but drops k priority to11 and loses allocation.
Named final indices, expanded store, initial counter stores and row-scoped index
all fail; row_k remains distinct.17 native comparisons,34 exact middle replays,
140 scores,18 hardware priority replays (99/149 contributions,36/37 totals), two
sort replays pass. Production still33 pins and original ROM/report in both
checkouts; no new C bytes. Next trace consumed_store_final versus
final_assignment_index trees and final-decrement lowering, not more closed
source permutations. See docs/research/2026-10-03-shc-object-allocation.md and
frozen session_obj_allocator100. Full100% active; solo; no brainstorming.

Continuation101 reduces the nominal251CC gap19→11→9 bytes, preserving82-byte
length, all nine roots and both retained ranges. Six unchanged hardware tree
replays (29 snapshots/2365 nodes) locate consumed final-assignment removal in
418D50:418E10 accepts it at418EB4 and4193B5 replaces it with its add RHS; separate
statement remains. Outer load consumed as condition plus actual store consumed
as next-index gives k11/s11/i7 and correct primary registers. A named next-table
pointer changes category/live range (priority4, score-2), reducing11→9. Its R14
pointer versus ROM R1 shifts bound/save choices; the exact backend pass remains
untraced. Const-pointee/address casts reproduce9-byte context; early/const
initialization reproduces12-byte failed following range. Eight native comparisons,
16 exact middle replays,64 scores and one8-position sort replay pass. All576
category-preserving fixed-graph orders fail, so stop declaration-order guesses.
New best is session_obj_decrement101/best_context.c (same as named_next.c).
Next trace its emitted R1/R13/R14 handling against condition_outer and100 baseline.
No new credited bytes; both checkouts retain33 production pins and ROM/report.
See docs/research/2026-10-03-shc-decrement-elimination.md and frozen case101.
Full100% goal active; solo; no brainstorming.

Continuation102 locates persistent R1 substitution in SHCGEN41A850/41AC70:
merge live ranges, order by total inclusive length, fit into free scratch ranges.
Baseline addressR14 wins an8-position tie; named_next boundR13 length7 beats
pointerR14 length9. Read-only hardware traces/model reproduce24 table positions,
3 mappings and all final free ranges. Reconstructing front/middle inputs yields
9 exact original.SUA replays; 3 SHCPEP replays reproduce original.SUB/.ASB,
corroborating114 target instructions. Seven genuine bound/initialization controls
all reproduce the same9-byte near-match;14 exact middle replays/56 scores pass.
No new credited bytes. Next jointly constrain middle allocation and late range
ordering, seeking a genuine anonymous-address store/index form; do not repeat
closed initialization controls. See docs/research/2026-10-03-shc-live-range-remapping.md
and frozen session_obj_backend102. All33 production pins and ROM/report remain.

Continuation103 applies the middle allocation and late remapping models jointly.
Fifteen genuine source controls all reject. Named hardware pointer reaches the
predicted priority5 and all required loop registers; unchanged SHCGEN mapsR14→R1
as predicted. A distinct address constant adds a setup move, making84 versus82
bytes; the34-byte shifted loop is diagnostic only, with no matching-byte credit.
Consumed updates lower k/s11→8; explicit backedges lower multiple loop weights.
Terminal aliases, hardware initialization and genuine inline helpers do not fix
it.15 native comparisons,30 exact middle replays,128 scores,12 priority hardware
replays and one4-snapshot remapping replay validate the findings. Best nominal
candidate remains named_next101 with9 differences. Park these closed forms.
Next inspect scratch/emission selection for canonical genuine checksum21170
in src/savestatus_213da.c; avoid continuation68's closed helpers and older inert
branch drafts. See docs/research/2026-10-03-shc-joint-allocation.md and frozen
session_obj_joint103. Both remote checkouts retain33 pins and original ROM/report.

Continuation104 resolves the50-byte checksum21170–211A2. A one-line change
from long to unsigned-short accumulator recovers the originalR3/R1 alternating
word temporaries. Wide accumulation splits each word addition into two recipes;
the second clears recent-register history. Narrow accumulation combines them,
preserving the mask needed by418900. Read-only hardware traces and recovered
models reconstruct all492 scratch selections and60 recipe masks across four
controls.16 exact stage replays,97 target emitter instructions and105 peephole
instructions corroborate it.10 native source controls include two exact narrow
variants; only unsigned-short is integrated. New src/savechecksum_21170.c retains
50 verified bytes and two original literal dependencies;690 genuine context
bytes remain excluded. Two independent clean builds reproduce original ROM and
EPROM hashes;236 enabled tests pass, zero skips.35 production pins, reports,
linked context and retained bytes agree. Checkpoint104 is authoritative.
See docs/research/2026-10-03-shc-checksum-width.md and frozen
session_checksum_codegen104 plus session_checkpoint104_checksum.
Next apply recipe-history tracing to parked startup2E4C narrow-conversion
near-match, using new evidence rather than repeating closed source forms.
Full100% active; no external blocker. Solo; no brainstorming.

Continuation105 applies recipe-history tracing to the parked2E4C conversion.
The division recipe leaves mask9/lastR3; a constant4 move clears the mask,
so conversion selection24 picksR2 instead of ROMR1. Fixed-state model mask4
would selectR1, but no genuine tested source produces that state. Nine native
controls all reject; short divisors change the runtime pointer and break the
retained pool without correctingR2. Other forms reproduce baseline or older
negative controls.16 exact hardware replays,128 scratch choices,161 recipe-mask
predictions,281 target emitter and305 PEP instructions validate the mechanism.
No C gain; both checkouts retain35 checkpoint104 pins and original ROM/report.
Next trace the first allocation conflict in genuine checksum30880/30A44 context,
protecting274-byte30C2E; do not repeat its582-case source sweeps. See
2026-10-03-shc-conversion-history.md and frozen session_conversion_history105.
Full100% active; no external blocker. Solo; no brainstorming.

Continuation106 maps allocation for genuine ROM-checksum30880/30A44 context.
Baseline first/second differences125/54 and the274-byte suffix are reverified.
Both sums have priority9/profit2 but occupy opposite ROM registers. Ordinary
updates raise9→15 and disrupt allocation; consumed input lowers9→6; final high
narrowing splits8/2. Eleven native controls all reject. Commuting the final sum
improves the first function to123 differences while preserving original roots
and suffix; best_context.c retains the genuine sum_and_stores control.
22 exact middle replays,826 score records and10 hardware priority replays
validate244 constant and277 variable contributions, with146 matching totals.
No new credited bytes.35 checkpoint104 pins and ROM/report remain unchanged.
Next trace first candidate append and unstable sort ordering of the tied sums,
preserving inputR6/inner-counterR5; avoid the closed large-priority controls.
See docs/research/2026-10-03-shc-rom-checksum-allocation.md and frozen case106.
Full100% active; no external blocker. Solo; no brainstorming.

Continuation107 realizes the predicted accumulator swap with a genuine nested
expression: lo += (hi += v >> 16, v). Creation/sort/eligibility traces prove the
same graph, scores and eligibility, with only lowR13→R7/highR7→R13 changed.
87 observed positions/allocations verify; fixed-graph searches find17 exact swaps
and33 moves.13 source controls all fail full proofs. Correct-register context
preserves original roots and274-byte suffix with122 differences; another control
has118 raw differences but retains wrong sum registers.26 exact middle replays,
979 score records and9 hardware replays pass. No new credited bytes;35 production
pins and original ROM/report remain checkpoint104. Retain correct_register_context.c
for bank-count codegen/scheduling investigation, not another accumulator sweep.
See docs/research/2026-10-03-shc-checksum-tie-order.md and frozen case107.
Full100% active; no external blocker. Solo; no brainstorming.

Continuation108 traces bank-count setup from middle-stage allocation through
GEN, PEP and native assembly. Original ROM copiesR1→R4 between left/right shifts;
the candidate copy is absent already atGEN. Split assignments raise count
priority4→5/6 and keep it inR9/R10 instead of the required stack slot.13 native
controls,26 exact middle replays,977 scores and17 hardware replays pass evidence
checks:192 constant/227 variable contributions,116 totals,592 scratch predictions,
553 target emitter and532 target PEP events. All target proofs reject; no new
credited bytes. Baseline122 differences remains the correct-register context.
35 checkpoint104 pins and original ROM/report remain127326/200698. Next examine
priority4/profit-3 constant creation/sort competition: base0x24060000 versus masks
0x100/0x300, before another source change. See research bank-setup document and
session_checksum_setup108. Literal100% active; no external blocker. Solo.

Continuation109 explains tied bank constants using verified collection/sort/
allocation traces. With the graph fixed, ordering0x300,0x100,0x24060000 gives the
ROM's registers and preserves every other allocation. Discovery uses value&127
buckets; a second abstract solution crossing buckets is excluded. Moving actual
pointer initialization keeps both masks but in reversed registers.10 native
controls all reject;20 middle replays,751 scores and20 hardware replays validate
146 allocations and498 collection calls. No new matching bytes; all35 checkpoint104
pins and original ROM/report remain127326/200698. Park these30880 ordering forms.
Next independently trace30A44 initialization/call allocation:54 differences,
zeroR6 versusR3 and table addresses swappedR4/R5. Keep genuine preceding context
and274-byte suffix. See research constant-order document and frozen109 evidence.
Literal100% active and incomplete; no external blocker. Solo; no brainstorming.

Continuation110 improves30A44 from54 to23 differences with genuine initialization
grouping and three q->w6 logical-NOT tests. The400-byte interior30A76–30C06 is
exact, but the full490-byte proof still rejects and earns no credit. `.reg` is
identical across51→23 controls; `.ilb` shrinks24 bytes. Hardware traces show three
word-test recipes avoiding one scratch selection each, changing last/recent
history so following zero arguments use requiredR3 instead ofR2.17 native controls,
34 exact middle replays,1276 scores and16 hardware replays verify100 allocations,
96 eligibility entries,793 scratch choices and832 target emitter events.
35 checkpoint104 production pins and original ROM/report remain127326/200698.
Keep session_checksum_display110/best_context.c. Next trace initialization zeroR6
versusR3, swapped tableR4/R5, and final counterR3 versusR0. Protect the400-byte
interior and274-byte suffix; no verifier changes. See Boolean-tests research doc.
Literal100% active and incomplete; no external blocker. Solo; no brainstorming.

Continuation111 reduces30A44 from23 to17 differences with a genuine outer early
return. Hardware traces show R3's occupied address cache clearing, fixing both
counter selections R0→R3; two fixed-other-state predictions agree. Three standalone
reductions reproduce the cache behavior. All440 bytes30A76–30C2E and the274-byte
suffix match, but the full490-byte proof rejects and earns no credit.13 native
controls,26 exact middle replays,978 scores and15 hardware replays validate50
allocations,48 eligibility entries,415 scratch choices and466 emitter events.
The baseline late-remap trace has no maps; setup R4/R5 and zeroR6 remain wrong.
A fixed-graph model finds27 address-only swaps, no variable-only moves; it is not
a source solution and leaves zero unallocated.35 checkpoint104 pins and original
ROM/report remain127326/200698. Next explain setup zero eligibility and constant
collection together, starting with session_checksum_finish111/best_context.c.
See docs/research/2026-10-03-shc-checksum-tail-cache.md. Literal100% active; no
external blocker. Solo, no brainstorming. No full tests rerun for research only.

Continuation112 completes30A44–30C2E and integrates490 C bytes. A consumed short
initializer isolates a call-free lifetime; placing y before n adds its13-priority
conflict, moving initial profit-5→-6 and zero toR6. Fixed-graph priority modeling
then predicts n5→7 will swap only the table addresses. Genuine n=n+1 realizes
that change with identical graph/creation order and all26 allocations predicted.
22 native controls,44 middle replays,1667 scores and15 hardware replays verify103
allocations,99 eligibility entries,26 births,586 scratch choices and627 emitter
events. The full490-byte proof and13 external literal reads pass;726 genuine
context-only bytes are excluded. Independent clean builds preserve original ROM
and EPROM hashes;238 enabled tests pass with zero skips.37 production pins and
reports/native code agree. Checkpoint112 now127816/200698 (63.68574%),597/784
functions,159/205 units;72882 bytes remain including all1638 runtime bytes.
Next model real variable-priority changes for the452-byte f_30880 bank setup and
constant competition, using the successful current context (122 differences).
See docs/research/2026-10-03-shc-checksum-initialization.md and checkpoint112.
Literal100% active and incomplete; no external blocker. Solo; no brainstorming.

Continuation113 identifies a real source boundary that creates the missing
bank R4 copy in GEN. Splitting between divisions and separating sum updates
restores the sum registers; a fixed-graph prediction then lowers k priority5→3
using do/while(--k). All30 desired register assignments are observed, with all
other priorities and source-role conflicts unchanged. The function still fails:
baseline122 differences remains best, allocation-correct control223 and context
four bytes longer.22 native controls,44 exact middle replays,1693 score checks,
22 hardware replays,209 allocation/eligibility checks,781 scratch choices and
745 target emitter events pass. No C credit or production edits. Both checkouts
retain37 checkpoint112 pins and original ROM/report at127816/200698. Previous
frozen evidence is unchanged. Next explain the bank setup GEN scratch history
(R2 rather than R1) using k_do_pre while retaining the baseline; do not repeat
closed arithmetic or decrement controls. See
 docs/research/2026-10-03-shc-checksum-priority.md and session_checksum_priority113.
Literal100% active, incomplete, no external blocker. Solo; no brainstorming.

Continuation114 explains the bank scratch mismatch. Before the word load,
R3 is cached and last-used; the selector ranks R3=5, R2/R1/R0=2 and picksR2.
An equivalent audio early return clears that cache, leaves R2 last-used and
selectsR3, as predicted. Early index initialization preserves the original
scratch state. Nine genuine controls all fail matching; the best batch result
is222 differences versus the unchanged production baseline122. Nine native
captures,18 exact middle replays,695 score checks and6 hardware replays verify
586 scratch selections and567 target emitter events. No production edits or
C credit;37 checkpoint112 pins and original ROM/report remain unchanged on both
remotes. Park these checksum forms. A fresh current task context confirms the
172-byte2452E–245DA gap still has6 differences, with1574 preceding/718 following
bytes exact. Next inspect its optimized pointer-assignment tree/coalescing for
p/R6 versus t/R7 using the recovered compiler tools; historical case57 helper,
type and permutation families remain closed. Evidence:
 docs/research/2026-10-03-shc-bank-scratch.md and session_checksum_scratch114.
Literal100% active, incomplete, no external blocker. Solo; no brainstorming.

Continuation115 completes the172-byte task allocator2452E–245DA. The optimized
tree preserves t-first pointer loading, but changes t/p priorities and swaps
R6/R7. A fixed-graph model respecting the parent R4 prebinding predicts p17→21
will restore all registers. Separating one real compound clear-pointer step
achieves that exact priority and native match; ordinary assignment raises p25
and correctly predicts a different rejected register pair. All20 predicted
allocations across the positive/negative controls agree; all other priorities
and role conflicts are unchanged. Six native captures,12 exact middle replays,
1026 scores and8 hardware replays verify40 allocations/36 eligibility entries.
The complete2464-byte context matches;172 new bytes retained,2292 previously
retained neighbors excluded from new credit,5 external literals verified.
Two independent clean builds preserve original ROM/EPROM hashes.240 enabled
tests pass with zero skips;39 production pins, native code and reports agree.
Checkpoint115 is127988/200698 (63.77144%),598/784 functions,160/205 units;
72710 bytes remain including1638 runtime bytes. Prior114 and112 evidence remains
immutable. The previous task source and checkpoint112 split hash are superseded.
Keep checksum source families parked; apply measured assignment-tree/prebinding
and priority diagnostics to the next independent near-match. Evidence:
 docs/research/2026-10-03-task-allocator-compiler-breakthrough.md,
 session_task_coalesce115 and session_checkpoint115_task_allocator.
Literal100% active and incomplete, no external blocker. Solo; no brainstorming.

Continuation116 traces the effect-coordinate GEN recipes directly. Commuting a
combined expression produces the original R0 sum, but evaluates dy too early,
forcing a longer height address; naming height restores indexed access while
allocating height and sy to R4. Full argument inlining instead preserves pointers
in R14/R13 and spills height. The VM's optional R0 operand-swap flag is zero in
all eight observed additions; source operand order, not that branch, explains
the destination change. Eight controls all fail unchanged verification; baseline
26 differences remains best.16 exact middle replays,135 score checks,16 hardware
replays,470 scratch predictions and335 target emits verify the result. No new C
bytes or production edits. Both checkouts retain39 checkpoint115 pins, original
ROM hashes and127988/200698. Prior115 research and integration evidence remain
immutable. Park these arithmetic forms; any follow-up must test a distinct
height/argument lifetime or coalescing mechanism before further combinations.
See docs/research/2026-10-03-shc-effect-recipes.md and session_effect_recipe116.
Literal100% active and incomplete, no external blocker. Solo; no brainstorming.

Continuation117 reduces the effect-coordinate candidate from26 to21 differing
bytes by reusing an int x parameter for height. Hardware snapshots show both
incoming and height WEBs bound to R5 before general allocation; short x instead
creates an extra promoted R4 value. Reusing x for the final result creates a
third WEB which spills. Eight controls fail unchanged verification; the new
21-difference source keeps all248 protected bytes and nominal roots but remains
unlinked.16 exact middle replays,138 scores,22 hardware replays,481 scratch
predictions,338 target emits and38 allocations pass. No new C bytes;39 production
pins and original ROM/report remain127988/200698 in both checkouts. A fresh328-byte
field81CC context has28 differences in two address recipes and516 following
bytes exact. Next trace those GEN operand/scratch decisions; historical field
source sweeps stay closed. See docs/research/2026-10-03-shc-effect-binding.md and
session_effect_binding117. Literal100% active, incomplete; solo, no brainstorming.

Continuation118 resolves the328-byte field81CC scan. A logical-NOT current-cell
condition and offset-first next-cell address jointly reproduce all844 context
bytes. Either change alone fails. Identical preceding native checks leave
last-register3 versus255, selectingR2 versusR3 for the next expression. Six
controls,8 exact middle replays,12 hardware replays,616 scratch choices and308
history masks establish the mechanism. Two clean builds,243 enabled tests and41
production pins verify128316/200698 bytes (63.93487%);599/784 functions. Only328
new bytes count, with516 already retained context bytes excluded. Original ROM
and EPROM hashes remain exact. See docs/research/2026-10-03-field-compiler-breakthrough.md
and session_checkpoint118_field_recipe. Literal100% remains active/incomplete.

Retain85's32-byte-frame control for comparison. Closed source forms stay parked.


Plan and source notes: `tgm2p-decomp/docs/superpowers/plans/2026-10-01-decomp-completion.md`.
Keep worker cases isolated; only the coordinator edits linked `src/` and
`splits.txt` or runs canonical shared builds. Avoid `nmake.sh`/`nprobe.sh`
during concurrent work because they sync entire source/tool trees.

Historical notes follow; old worker assignments and approval gates are superseded
by the current solo-work instruction above.

The tenth checkpoint adds 2,318 bytes across four HUD ranges compiled with complete
genuine 25-function context at f958 and default verification. Fresh independent
original ELF, retained exports, raw-ROM bytes and relocation checks pass.
A negative compile test rejects the nearby two-byte literal-pool mismatch.
Both exact ordered long-tail forms were reviewed
and tested with CFG, delay-slot, relocation and byte-equality negatives.
Function-entry discovery remains heuristic. The build verifier now authenticates
tail targets using an independently reviewed nine-entry registry pinned to
the original ROM and body-span SHA256s. Canonical and isolated builds/tests
pass with unchanged progress and original hashes.

The palette prefix now keeps 924 bytes and all its control functions.
The VM context now includes the genuine f3a2 body; its older empty stub
was removed while preserving the existing 8-byte callback range. The new
262-byte VM range replaces 60 already-C bytes and adds 202. A separate explicit
whole-leaf proof covers two argument tails, tracking complete CFG, private stack,
callee-saved values and known/derived target aliases. A missing duplicate-literal
alias check was caught before canonical integration and fixed with independent
matching-oracle regression tests. Defaults and existing short/A/B proofs remain
unchanged. The item and palette-fade middle ranges pass default verification.
A corrected 32-bit gravity return declaration preserves every emitted ROM byte and
passes a compiled-caller ABI test using actual 1G/20G table values.

Three local workers now continue isolated wave27e90, later-board helpers and
EEPROM statistics21170. Rank14d50/rank14f1c and ranking-code drawing23e3e
are parked with improved but still-negative raw evidence. Remaining HUD104-case and task593-case sweeps preserved
exact neighboring ranges but did not improve their raw register mismatches.

Next frozen candidate:190-byte rank dispatcher14b10–14bce is raw-exact after
genuine following-body countdown/type/control fixes recover all9 nominal
original ELF function starts. Existing348-byte prefix and386-byte tail stay
exact; no padding/fake context/ABI changes. Parent independent fresh compiler
run confirms raw190, all9roots, original13-word table with no overlapping
relocations. Default verifier rejects original MOVA14b44/BRAF14b48, so these
190bytes remain uncounted. Read-only independent switch review recommends
separate default-off fixed13/R0/R1/NOP capability with complete CFG dominance,
late-edge/ownership/overlap checks and atomicproof publication. Explicit design
approval is pending under the brainstorming skill; no new verifier behavior
or canonical source/split change has been implemented. Evidence:
tgm2p-decomp/tools/shc_probe/cases/session_rank_gap_followup/STATUS.md
tgm2p-decomp/tools/shc_probe/cases/session_rank_parent/audit.log
tgm2p-decomp/tools/shc_probe/cases/session_switch_review/REVIEW.md

Object457-case and VMec0c initializer/layout audits also remain uncounted.
Root HUD f10788 real-ROM permuter773iterations leaves score30/baseline;
f1050e scorer baseline0 is a false indication of byte equality: two separate
fresh declaration-split compiles retain all10 raw context differences.
Eight actual-ABI prototype combinations and16 genuine global renaming forms
also yield no matching gain. All original ELF/binary/source evidence is frozen.
Original ROM/EPROM hashes remain exact; literal100% remains unfinished.

Latest root gradient pass:136 bounded genuine source variants and945 real-ROM
permuter iterations leave six raw differences. Evidence is frozen in
session_gradient_parent; no canonical implementation or coverage change.

Eleventh checkpoint adds 232 bytes: palette task setter2af5e–2afc0 (98),
and seven board setters2774a–277d0 (134). Both pass existing default proof
with genuine full context. Independent original ELF/export/raw checks,
isolated and canonical original ROM hashes, and all123 tests pass.
No new indirect-transfer capability is implemented.

Twelfth checkpoint adds 100 bytes: EEPROM statistics reset and counter
211a2–21206, with eight authenticated outside literals and genuine full
732-byte context. Isolated and canonical full-ROM/report checks and all
124 tests pass. Current report has 178 units; ten real functions were added
across this turn's three retained ranges, totaling 332 bytes. Three workers
continue save-checksum, task21d94 and menu-helper matching.

Thirteenth checkpoint adds508 bytes: menu lookup36, VS setup/flags228 and
BGM threshold helpers244. All default verifier checks, independent original
ELF/semantic reviews, isolated and canonical builds and127 tests pass.
Original ROM/EPROM hashes remain exact. Workers continue fresh genuine
setup/helper gaps; switch verifier design approval is still pending.
Evidence: tgm2p-decomp/tools/shc_probe/cases/session_checkpoint13/

Fourteenth checkpoint independently authenticates already-C f20250 as the ninth
existing-proof target, with128 tests and zero additional coverage. Fifteenth
checkpoint adds140 checksum and dirty-setter bytes from real668-byte save context.
Both full builds retain original hashes and130 tests pass without skips. Writer
and reader remain excluded. Root announcement evidence is frozen at24 raw
differences after891 terminal permuter iterations; no credit. Three workers
continue save-reader, video initialization and weighted-item selection.
Literal100% remains active and incomplete.

Root lookup8b7c follow-up removes the unused following-body address-taking hint and tests eight genuine index/address forms. All original retained roots remain nominal, but shared-pool displacements also change; four or seven raw differences remain. The terminal original-ELF evidence is frozen in session_lookup8b7c_parent, with zero credit.

Current continuation revalidates checkpoint15 pins/report at121722 bytes. Writer11 inline-helper variants shift roots/pools and are frozen negative. Item20, cleaned rank12fa8 baseline and medal11 typed cases add no credit. An independent untouched-root audit excludes nine smallest halfword-scanner false positives, with three pools authenticated by original canonical ELF relocations. Larger-root audit identifies genuinely undrafted61d0; its real startup call is authenticated, while a long R3 tail at6664 is explicitly unsupported by existing proofs. Private C drafting starts without changing provider, metric or runtime policy. Field907c has a new28-byte raw/default-positive diagnostic with inherited inert context; cleanup and independent review are in progress, so no integration or C credit yet.

Sixteenth checkpoint integrates28 bytes at907c–9098 from clean genuine context,
removing inherited inert statements and using an actual consumed-id inline helper.
Independent compiler/ABI/literal/event checks and both full builds pass;131 tests
pass with no skips. Coverage is121750/200698 (60.66%). The new61d0 body is drafted
but raw-negative and uncredited; its long R3 tail remains unsupported. Three
workers continue real matching and independent review. Literal100% remains active.


Current continuation preserves checkpoint16 production pins, report and original ROM.
Root's four final genuine descriptive medal-table name cases emit byte-identical
572-byte context with four raw differences and nominal roots; the already-C
170-byte tail stays exact. Original relocations authenticate the names and tables.
Six physical compiler invocations include the corrected private alias-map input
error; production tooling is unchanged. Evidence: session_medal_names_parent/.
The mask split in the new88fe field reset corresponds to two actual ROM ANDs
without an intermediate memory store. Independent exhaustive width/store-order
review passes, but residual raw differences keep it uncredited. New61d0 consumed
position-helper cases recover the actual frame and pointer spill, yet raw/root
checks still fail. These are matching investigations, not additional coverage.
Literal100% remains active at121750/200698; runtime1638 remains incomplete.


Resolved medal compiler-release authentication now preserves original objects for
r26/r28/r31/r32, identical flags and full572 context. All four resolve to the
same5f7d26e3 context, nominal roots, same four raw pool-order differences and
same default rejection. This authenticates the prior historical positional
version test; no new release hypothesis or production compiler change is claimed.
Evidence: session_medal_versions_parent/. Root raw disassembly also identifies
a concrete88fe lifetime discrepancy: ROM forms the consumed w10 selection base
before the second global flag OR/mask; the candidate forms it afterwards.
That live pointer competes with the fdff/31 masks in R1/R2. Workers investigate
that real consumed pointer lifetime, while canonical coverage remains unchanged.


Independent review of r26 original ELF authenticates the three nominal roots,
all nine relocations (including unique zero-addend icon/frame references), raw
four-byte differences and accepted170-byte tail. Full source bodies agree with
the archived baseline; historical source identity remains separately qualified.
Evidence: session_medal_symbol_review/VERSION_REVIEW.md and CROSS_RELEASE26.json.
The61d0 early ID/cap batch freezes four valid cases (1114–1128 raw differences),
all with displaced following roots and default rejection. One generation-error
case is explicitly excluded. Next genuine investigation is the ROM ID-R9/retry-R8
pair versus the compiler's reversed allocation, using consumed helper factoring.
No canonical change or additional credit. Evidence: session_field61d0_cap_next/.


The six bounded consumed w10-pointer cases are also negative: selection-only
before/between flag updates leaves249 raw differences; snapshots+selection moves
8b20 to8b1c with336 differences; the after-flags form moves8b20 to8b28 with446
and fails protected228. Best genuine zero002 stays47/546 raw differences, with
all31 reachable literal slots exact. All original case hashes are frozen in
session_field88fe_next/SAVED_FREEZE.json. No broadening, no credit; this pointer
factoring does not reproduce the ROM scheduling. Canonical checkpoint16 remains
unchanged and the literal100% goal stays active.


The current continuation revalidates checkpoint16 production pins/report and
original program hash at121750/200698. It finishes bounded genuine investigations:
(1) Five-body7004–7c08 context is new by independent source inventory; both cases
keep accepted800 and10 field dependencies exact but move7658/7956+4. Aligned
diagnostics retain19/146 differences, so genuine neighbor context does not fix
allocation. Independent review is session_field_score_context_review/.
(2) Four computed byte/integer gs+10 base cases all261 raw differences versus
fresh47 baseline, nominal roots and protected228 unchanged. Independent complete
146-relocation/32-bit/alignment/event review passes; all remain negative.
Evidence: session_field88fe_byteaddr_parent/ and session_field88fe_byteaddr_review/.
(3) Authentic f11254 argument4 char/argument7 long/argument8 unsigned-char
correction removes4 excess speed-context bytes and reduces7956 raw267→146;
ternary actual mask lowers125 with protected pools/preceding19 preserved.
Quotient multiplication is defined over all signed16 values; consumed helpers
change spills/pools and remain negative. Actual correction-only RTS is2 bytes
early; correct overall1456 context length alone is not evidence of body completion.
Specific17834 used-short coordinates and unsigned-long RNG return are reviewed
but negative; all3 RNG draws/ignored fourth argument effects remain intact.
16 valid cases plus1 invalid generation case are explicitly frozen in
session_speed7956_next/, with independent session_speed7956_review/.
(4) Four full-word addition helpers preserve actual modulo16 store semantics,
but remove the original cachedFFFF load, shift following roots and regress
677–704 raw differences. Evidence: session_score7658_wordadd_next/.
No canonical implementation/map/proof/metric change and no additional coverage.
Current direction is a read-only retained-callee ABI census against current
clean unfinished sources, using actual ROM caller/callee evidence before any
new source-width correction. Literal100% remains active and incomplete.


Final bounded threshold-view follow-up compiles four original7658 contexts:
scalar19, one-word array24, member19 (binary-identical scalar), consumedpointer61.
All nominal roots/full1456/pools797a–799c are preserved and excluded7956 stays146.
Actual array threshold/level scratch order changes toR1/R3/R0 rather than the
ROMR3/R2/R1, so it is a genuine negative, not a phase fix. Evidence:
session_score7658_threshold_parent/. No further view sweep is justified.

Retained ABI census now freezes546 f_hex definitions from129 source files,
all546 original ELF roots nominal and92 context-only definitions excluded.
113 of132 units resolve with the conservative read-only DIR32 audit and reproduce
retained ROM bytes;19 other-relocation units explicitly keep per-unit rawnull,
with canonical full-ROM validation separate. Seven keyfullunits are byte-exact.
This census records source-signature leads, not proof that machine code uniquely
determines types; actual caller/callee widths and ignored effects still require
ROM dataflow. Evidence: session_canonical_abi_inventory/.
Graphics inventory finds15fae a new specific byte-argument/unsigned RNG lead;
four original ABI cases all emit identical1248-byte context,907 mismatches
including12 missing bytes, RTS12early. Existing158/13dependencies remain exact.
No credit. Evidence: session_graphics_abi_inventory/ and session_draw15fae_abi_next/.
General draft census selects27 clean current contexts and correlates these
retained-callee contracts; no automatic prototype changes or effect removal.
Canonical checkpoint16 remains121750/200698 (60.66%) and original hashes/pins
remain intact. Literal100% goal remains active and incomplete.


Caller-census follow-up freezes27 clean contexts/55 current ASM target bodies,
300 direct calls (271 external),2 argument-count,38 width/signedness and17
spelling-only discrepancies. These are hypotheses, not accepted C bytes.
New bounded caller-contract investigations remain negative:
-57d4 returns:5262-int removes authentic ROM EXTU.B and worsens782→818;
 11e98-int is byte-identical. All preserve existing952/11 dependencies.
-57d4 draw coordinates:21068-short restores both real byte promotions,
 but worsens782→790; retained952/11 dependencies remain exact. Original
 179b8 caller sets fourth argumentR7=0 on both branches; no arity edit.
-Medal1159c byte palette is byte-identical at4 pool/displacement mismatches;
 widened coordinates move217a2/21862−2/−4 and fail accepted170 preservation.
-Checksum2c3d0/2c3d8 byte-argument quartet is identical1216-byte text,
 nominal three roots,179 mismatches, existing274+4 literals preserved.
-88fe29cc6 contract already occurs in9 genuine archives, so no repeated
 compile. Bestzero002 remains47/546; preceding228 exact but later244
 alreadyshifted+8, requiring separate genuine canonical context protection.
Independent original-object/raw/default reviews of returns/medals/checksums
are frozen in session_return_medal_abi_review/ and session_checksum_abi_review/.

Root standalone realE490 renderer has130 instruction/delay bytes and three
shared outside pointers; baseline/full-coordinate/byte-color cases emit
identical144 bytes,2 code and8 pool mismatches, existing boundary rejection.
Genuine three-body context movesE412/E490+2 because E39c is external, while
five-body movesE3e0/E412/E490−16 because original mid-group pool is absent.
One malformed first extraction is excluded (compiler rejection/no object);
corrected source is compiled separately. Evidence session_text_e490_parent/.
Archive2587 renderer definitions include actualcallee contract already; no
claim that widths or five-body baseline are wholly novel. Larger genuine
archive outputs are inspected read-only before more context experiments.
The generated report's tiny interior/pool labels are not new function bodies;
fixed denominator and production map stay unchanged.

Fresh canonical preflight confirms all9 checkpoint16 production pins,
program SHA256d194be16dc778cdc21fe3507b3e6253f69696a08e7d4d9bf031bbe69b45896c7,
report189units/574matchedfunctions/785reportedfunctions/140completeunits,
121750/200698 (60.663284%). No production implementation/proof/map changes
and no new C credit. Last unchanged production validation remains131 tests
and complete original-ROM comparisons. Literal100% stays active/incomplete;
runtime1638 stays in the denominator and unapproved proof modes stay pending.


Independent larger-text archive scan completes214 linked ELFs/132 genuinely
emitted E490 bodies,10 nominal entries,zero raw-exact E490–E520 candidates.
Best nominal archived typed_020 family still17 differing bytes; shifted-relative
results remain uncredited. prior_002 has2 genuine leading linker alignment bytes
uniformly shifting original FUNC offsets; this is recorded instead of assuming
linked root or original-offset arithmetic alone establishes a nominal entry.
No compiler or production changes. Larger archival context is now a closed
negative lead; a new consumed-source mechanism needs separate novelty evidence.


Final independent E490 review authenticatesall5originals/linkedpayloads and
all214archives without compiling. Fullstandalone144 has12 differences:
2code+8pointerpool+2 sharedconstantE512FFFFvs0140. Separate earlier130-code
diagnostics intentionallyexcludedthat sharedslot and never passed boundaries.
FULL_RANGE_COUNTS.json now recordsfull144explicitly. Root/reloc/event checks
are frozen in session_text_e490_review/; no production or coverage change.
Next is a read-only novelty audit of real consumed table-address source forms,
with sharedconstant and existing boundary restrictions explicit; no compile,
poolforcing, dead first-use, artificialconstant or proof relaxation authorized.


Final read-only consumed-base novelty audit is frozen in
session_e490_base_novelty/HANDOFF.md (SHA256
c697428ec39793a1dca56afc33750d2142ca18b39a1f139160d216c05ab692cf).
2593 lexicaldefinitions =2587historical+5validfresh+1invalid-generation,
with14 normalized actualbodies;18 occurrences across3 bodies represent both
pre-loop and glyph-branch consumed font bases. Font/font2 have historical
submission provenance but missing completed receipts; they are not asserted
provennegative. No materially new base family, compile, proof change or C credit.
All current agents/commands terminal, evidence locally/remotely hash-verified.
Literal100% goal staysactive; checkpoint16 remains121750/200698 (60.66%).


Fresh address-taken board source gap
----------------------------------
The callback at ROM27310 is authenticated by producer2733a's literal274bc
(06026b90) and the already matching queue consumer25806. The consumer passes
five complete32-bit payloads in24-byte entries; the earlier259ea consumer
label was incorrect. All444 archived27310/2733a/274c0 definitions are dummy
placeholders, so the new complete four-function C draft is a genuine source
reconstruction. Its fourth body2769e supplies actual shared context literals.
No placeholder body, invented padding, register binding, opcode patch or new
verifier capability was used.

Independent session_board274c0_semantic_review/REVIEW.md
SHA256997206b6d48706dc3de9d055c875180883501126e3245acecb8b2fe1cd1903f7
checks227 reachable halfwords,120 actual-ROM execution traces with2008 stores,
and65536 signed10-bit descriptor decodes. All four signed divisions use
constant16: MOV#16,R13 at27502 overwrites the preceding selector arithmetic.
The earlier selector-divisor speculation is discarded; no zero guard is valid.
Unrestricted signed32 subtraction overflow is documented as a source-domain
limit relative to SH2 wrapping arithmetic. Actual callback, array strides,
tile advancement, clipping, palette-read order and fivefull32 queue ABI agree.

Three initial valid original compiler receipts are frozen in
session_board27310_next/. Baseline/noregalloc emit identical980-byte context;
the wrapper omits genuine EXTS.W and has13 nominal differences. cur_transport
restores all42 wrapper instruction bytes except the BSR low byte2732f:
its real callee is274c4, four bytes late, so existing default proof rejects.
This is not matching credit. Read-only instruction comparison identifies two
redundant queue conversions absent in ROM. A single bounded genuine packing
correction is being compiled privately; only nominal byte-exact/default-pass
output can be considered for integration.

Frozen acceptance census session_clean_context_acceptance/HANDOFF.md
SHA2563ef5a985ea3f795597f5fd8eb2620b12f51ddf4d54f5ce752e3f147fbb110622
authenticates20 of27 selected clean contexts and123 original STT_FUNC bodies.
54 physical raw-exact intervals comprise51 alreadyC,2 shifted and1 nominal
ASM8156–8164; there is no existing-default positive.8156's indirect tail
stores a long through R4 in its delay slot, outside the approved proof
capabilities; a target-registry entry alone cannot admit it. Seven contexts
lack sufficient linked receipts and are not inferred negative from absence.
Graphics suffix inventory separately proves reported2a34a/2a3a6/2a3d6 and
16f2e are interior labels, not new complete helpers;16938 has an unsupported
switch and2090c's prior ordinary source families remain exhausted.

Checkpoint16 preflight remains121750/200698 (60.663284%), all9 production
pins intact and original program SHA256d194be16dc778cdc21fe3507b3e6253f69696a08e7d4d9bf031bbe69b45896c7.
Literal100% remains active/incomplete, runtime1638 remains counted, and
unapproved switch/indirect/boundary modes remain pending. Address-taken
callback source-gap discovery continues independently; no new C credit yet.


Checkpoint17: verified board callback integration
------------------------------------------------
The single genuine packing correction removes two redundant casts absent
from ROM. pack_clean.c SHA256e9442a8b24f1f3292e99f3fcb973d38ea1277b218b797885af0e1213d85e57ea
now emits actual roots27310/2733a/274c0/2769c and980 text bytes. The retained
42-byte wrapper exactly matches ROM27310–2733a, including EXTS.W2732c and
BSR2732e wordb0c7 to nominal274c0. Unchanged default proof passes with no
outside literal dependencies, no tail proofs, only_f27310 export and zero
extracted relocations. All remaining938 emitted context bytes are discarded;
producer251, tile352 and dispatch64 nominal byte differences earn no credit.

Independent fresh compiler review is frozen in
session_board274c0_semantic_review/PACK_REVIEW.md
SHA2560bcbb0efda5c8c9887c65fd13fdcd9cf17f2f5bb7f7c6efec82f2f1a905f73d2.
Packing equivalence covers131072 selector/boolean pairs and65536 k values.
Original ELF text-only layout, all11 DIR32 records including legitimate
local.text callback relocation, actual linked roots and exact kept bytes
are authenticated. Worker handoff session_board27310_next/PACK_HANDOFF.md
SHA2567e2ed0d18f787f80242cb692b864bbe8e5135c38393d5bf884689e661b4dc5b3
preserves the prior three negatives and fresh positive; no further sweep.

Root integrated src/board_tile_callback_27310.c and the single42-byte
c-range map interval, preserving all preceding/following accepted ranges.
Production source SHA2564c82e706d7d4fa92f9213a21b9395cf0c1de82b1f7fae6b76f30a01cd9838033.
A real compiler regression first fails for missing source, then passes42
exact bytes and rejects both the previous shifted BSR target and attempted
widening into the unmatched producer. Complete isolated and canonical clean
make split check report pass all original EPROM/combined SHA-1 checks.
132 tests pass with both compiler/permuter flags enabled and zero skips:
isolated29.997s, canonical28.038s.

Canonical verified checkpoint17 is121792/200698 (60.68421%),
657/863 heuristic called functions,191 objdiff units,575/785 matched
functions,141 complete units. Gain is42 this checkpoint and12638 from the
initial109154.77268 non-exempt plus1638 runtime bytes remain incomplete.
Program/rebuilt SHA256 staysd194be16dc778cdc21fe3507b3e6253f69696a08e7d4d9bf031bbe69b45896c7.
session_checkpoint17/EXPECTED.json and VERIFICATION.json freeze all10
production pins, report, original-ROM hashes, exact new range and test logs.
No verifier implementation, target registry, proof capability or fixed
denominator changed. Literal100% goal remains active and incomplete.


Post-integration bounded callback audit
--------------------------------------
session_callback_gap_audit/HANDOFF.md
SHA256d8a9352279f23fdfea0c67de002ac939bc2d76315a2ef17b2d68ee4958984a17
freezes five authenticated table families and two named ASM callback stores.
Fourteen ASM callback targets all have genuine archived source witnesses;
other table targets are already C. This bounded audit finds no further
missing-source lead and does not assert exhaustive whole-ROM coverage.

Initialized-data copy descriptor ROM31410 is source3141c, destination
RAM6030c7c, size4ee5. Data mapping is RAM minus6030c7c plus3141c, distinct
from the code delta. g6033440 maps33be0, g6035570 maps35d10,
g60356d0 maps35e70, g603595c maps360fc. VM table has120 words; reachability
of every index is not inferred. Seven fresh consumer original-object hashes
changed after the canonical rebuild while source pins stayed unchanged;
these are explicitly distinguished from earlier frozen census receipts.
No compile, new link, proof/map change or credit arose from this audit.


Next board matching mechanism
----------------------------
Read-only session_board274c0_align/REVIEW.md
SHA2567e0f75f1283e4a1bb3fb3edc698141275181d64abba1eded84ab11d62029f72f
and ALIGNMENT.json SHA2566cd7b0b96429db3a5bb7cdce79aff65232e85b86159029bf927e1e0b7f6fcb0e
freeze the genuine negative tile writer. Its root274c0 is nominal; body476
versus478 is two additional instruction bytes and four fewer pool bytes,
not a single missing instruction. Earliest structural difference is SP−36
versus original SP−32 at274da, with pointer spill/row-offset lifetime changes.
352 nominal differences and shifted following2769c remain uncredited.

The specific next consumed-source mechanism is descriptor-word snapshots.
ROM reads each x/y signed word once before its sign10-bit branch; current
compiled member expressions reread x in both arms and y in the sign-set arm.
A real consumed short raw-word local could represent the original snapshot.
This has not been compiled or claimed exact. Any bounded private experiment
must preserve all42 accepted wrapper bytes, actual nominal helper root and
existing proof, and authenticate fresh original-object/ROM/semantic results.
No width matrix, fake lifetime hint or padding follows from this diagnosis.
All subagents and root commands are terminal at this checkpoint; evidence is
frozen locally and on nuada. Literal100% goal remains active/incomplete.


### Board dataflow experiments after checkpoint 17

The following seven private, bounded original-compiler experiments add **zero verified C bytes**. Each consumes genuine reconstructed game values; original-object roots/relocations, linked ROM comparisons, and existing verifier outcomes are frozen. No production source/map/proof capability changed. Each case used exactly one original compile.

| Mechanism | Actual helper bytes | Nominal raw differences | Result |
|---|---:|---:|---|
| Descriptor word snapshot | 464 | 383 | Single x/y reads; frame 32; callback 14 bytes early |
| Destination byte offsets | 478 | 292 | Original function roots restored; frame 36 remains |
| Snapshot plus byte offsets | 470 | 388 | Backward branch crosses signed displacement limit; callback 8 bytes early |
| Conditional expression with common short conversion | 482 | 341 | Original full `0x0000fc00` pool and common x/y stores restored |
| Signed 32-bit raw snapshot | 480 | 407 | Two redundant sign extensions removed; pool placement differs |
| Separate input count and descriptor iterator | 486 | 454 | Genuine R5 pointer/R7 count lifetime restored; frame 36 remains |

The combined case's short backward displacement changes from -128 to -129; the compiler emits a longer conditional-plus-BRA sequence. This explains a specific interaction instead of treating total byte count as a matching score. Conditional-result narrowing restores the ROM's full mask and common short stores; preserving the MOV.W sign-extended value as `long raw` removes two promotion extensions but changes pool alignment. The iterator's actual count read precedes R7-to-R5 capture, whereas ROM capture precedes count read; all subsequent descriptor reads and the final 12-byte iterator increment use R5.

Independent reviews authenticate both ternary/rawlong original ELFs and all 11 DIR32 records, protected 42-byte extraction, and negative helper verifier results. 131,072 actual descriptor branch windows cover all x/y words in both cases through the first JSR argument load. The iterator separately passes 65,536 descriptor branch windows. These scopes do not establish complete helper execution or matching.

The separate producer selector-lifetime experiment restores a 12-byte frame and original direct-call position, but moves the tile helper four bytes early. Its wrapper BSR byte at ROM 2732f changes from c7 to c5, so even protected 42-byte extraction fails and nothing is retained. Original queue storage genuinely narrows incoming i with EXTS.W; widening that formal parameter is not justified. A second selector read and postcall selector reread remain distinct required effects.

Frozen case status pins:
- `session_board274c0_snapshot_next/STATUS.md`: SHA256 `136f833495f9c0c755199bede46c54a8d1e266b171f339e2374fae8144ddf5ff`.
- `session_board274c0_destination_next/STATUS.md`: SHA256 `6934eb014375e076a6a5dfdcc0d64f62cad2a59386b737c9a0d5be27d90325c2`.
- `session_board274c0_combined_next/STATUS.md`: SHA256 `7eb7fa1daaee6aa8614b0f4d2b60620ba1dbae7b853cb4e19437b1cf91dc4855`.
- `session_board274c0_ternary_next/STATUS.md`: SHA256 `119dc42474b4461bf3949968048b1a2f4976b428580f945ae424ff9cc84a9ef7`.
- `session_board274c0_rawlong_next/STATUS.md`: SHA256 `d12690725aabdd7a215b8b86c4db4709e1e5e54573aa96721de70addef331b32`.
- `session_board274c0_iterator_next/STATUS.md`: SHA256 `a50594e69e7e8f0816bc32c18655837aad5f9140eb36e0adfc756f9beb45f55f`.
- `session_board2733a_cur_next/STATUS.md`: SHA256 `629306ebf7bdc640866a2b4b39d2d7bba2ae2572f78bda1cf131d595b3a8c95d`.

Independent phase review: `session_board274c0_phase_review/REVIEW.md`, SHA256 `3939c40e3c5f2c72dcd0050d84d7ab1e5682d9d5a99e0c6f353c316a71314c2d`. Producer-cur review: `session_board2733a_cur_review/REVIEW.md`, SHA256 `6102196f891e5c14ea1839f658c836d12393e853823574e2706ae4f479845f12`. Root-owned ternary/rawlong receipts each have 23 verified local and remote pins; worker case receipts are separately frozen locally and on nuada.

Checkpoint 17 remains **121,792 / 200,698 (60.68%)**, with **78,906 bytes incomplete**, including all 1,638 runtime bytes. Its 132-test, zero-skip full-build verification remains applicable because production is unchanged. Actual-code checks reject two preliminary next hypotheses: rawlong already sums scalar row/column offsets before adding dest (2764c/2764e), and ROM computes k==0 after the helper call (273a2/273a6/273aa), not across it. No parentheses-only source variant or across-call boolean experiment is authorized. Read-only reviews are freezing the true remaining lifetime divergence. Literal 100% goal stays active and incomplete.


Independent iterator and next-mechanism review
--------------------------------------------
Iterator review `session_board274c0_iterator_review/REVIEW.md`, SHA256
8e7839df5c42466d23da1943d6efb1607307bb1f5ab4717eb25a0891af075d77,
confirms the authorized source transform, all11 original relocations,
actual roots, existing42-byte extraction and helper negatives (454 nominal,
462 actual raw differences). Numeric replay uses the reviewed worker
interpreter and all65536 paired x/y marginal values plus four sign samples;
it is explicitly not an independent interpreter or all2^32 input pairs.

`session_board274c0_semantic_review/GROUPING_RECOMMENDATION.md`, SHA256
486b3b2d21de20405ce8aff545bea61cc0e4489449a400147e8a83f1821a2ad9,
rejects a parentheses-only compile. Current row and column byte offsets
already sum before destination addition. ROM SP24 at27610 holds a transient
signed row for clipping; current SP24 at27606 holds a cached row byte offset
across columns. Masked byte conversion occurs only after ROM clipping at
27634-2763e, versus pre-loop current275fa-27604. This different value/lifetime
is concrete; syntax grouping does not remove the row invariance.

A new read-only producer phase audit authenticates the boolean computation
AFTER the helper (273a2/273a6/273aa), retained through queue writes and promoted
from signed short at273e6 before OR2741a. Current cur_producer computes it late
at27414/27416. Root reviewed the actual instruction streams and finite65536
word semantics, then authorized exactly one genuine consumed short-zero local
experiment from immutable producer_cur.c. This forthcoming case is not yet
verified matching. It adds no proof capability or permission dependency.
Fresh canonical preflight still verifies all10 checkpoint17 production pins,
121792/200698 report, original combined/EPROM hashes and stored132/zero-skip
validation logs; production was not changed or retested unnecessarily.


Single postcall short-result experiment: terminal negative
---------------------------------------------------------
Read-only precursor `session_board2733a_boolean_review/REVIEW.md`, SHA256
854b8644521b7cb560598748dcbf112a5a03ea60d4a70499ad12b084360b3df7,
authenticates all65536 short-k values and327680 representative packed cases.
Its19 genuine complete producers/17 same-stem receipts have no earlier
consumed short-result local;148 placeholders remain excluded.

The exactly-one authorized original compile in
`session_board2733a_zero_next/STATUS.md`, SHA256
a3a0cd4af3b70435974a2d895a86048bb80c59e1e2d6f6ba34fc08606073a665,
adds only short zero, computes zero=(k==0) immediately after the existing
helper call and consumes zero only in a8. Source SHA256
c7c8eacecccb9451186ea632c82ea93273e5bdc529c69f97153a2e1fe1421567;
980-byte context SHA256
0488670383ba719e76566aac78e5b5c9b2a860b9e6bf662dc08d15561ae11561.
All32 frozen local/remote pins are verified. Original11 DIR32 records,
nominal first3 roots and restored42-byte default extraction authenticate.

Producer now has original390-byte footprint,180 reachable code/delaywords,
all30 original pool bytes, frame12, BSR2739a/RTS2749e/delay274a0 and all six
queue-store PCs. Boolean TST273a6/MOVT273aa, promotion273e6 and OR2741a are
original phases; selector reread27400 stays separate. Nominal differences
fall274 to34, all remaining in field/k/record register selection and private
p/a/b homes. Field isR14 versusROMR13; record/k R13 versusROMR4/R14; p/a/b
slots4/0/8 versusROM8/4/0. Existing default still rejects27344. No register
hint, padding, wider formal or further variant follows from that observation.
7392 actual pre-call/guard event windows and all65536 short-result effects
pass in their stated scopes; they do not prove complete queue/helper execution.
Unchanged writer476 is still raw-negative352; callback2769c remains−2.

This eighth original-compiler case adds **zero C bytes**. Production stays
checkpoint17,121792/200698 (60.68%),132 previously passing tests/zero skips,
and unchanged original combined/EPROM ROM hashes. Remaining78906 bytes include
all1638 runtime bytes. Literal100% goal is still active and incomplete.


Final independent zero receipt classification
--------------------------------------------
`session_board2733a_zero_review/REVIEW.md`, SHA256
d25217dbed51ef7613883fd7e538a9b56ceb6bd8439a1de69f44081081c4e196,
independently authenticates the source, original980-byte ELF/root/11relocation
receipt, protected42 default extraction, postcall phase and negative producer.
All180 original/candidate instruction words normalize to corresponding live
values under actual helper ABI/private-stack assumptions. All29 changed
instruction words account for the34 differing bytes; field/record/k live
roles and the p/a/b stack homes explain them. The mapping is phase dependent,
not one fixed global register permutation: candidate indexed load2738e reads
its record scratch and replaces that same register with k. No producer logical
value/event/control discrepancy was found in this review; exact raw equality
still fails and remains required for coverage.

All24 independent review pins verified locally and remotely. All eight
private experiment freezes were separately reverified on nuada by root.
All root commands and all three local subagents are terminal at this record.
Goal/plan and all frozen receipts are saved locally and on nuada. No canonical
source/map/tool or denominator change, no new proof capability, no compiler
following the single zero case, no new C credit. The next source mechanism
must explain a real compiler dataflow or type/lifetime cause; the role mapping
alone does not authorize register/name/declaration hint matrices. Literal100%
goal stays active, with checkpoint17 unchanged at121792/200698 (60.68%).


### Checkpoint 18: reviewed board producer context and caller type agreement

The genuine producer now uses `long p`, matching the independently retained
`src/vm_f0e8.c` declaration and its full-width address load at ROM f1dc.
Only the tile-helper boundary converts this carrier to a descriptor pointer;
the queue stores the full long directly. An authentic native compiler test
combines the retained caller declaration with the genuine producer. The
checkpoint17 pointer formal fails SHC2118 Prototype mismatch; the new formal
passes. Equal 32-bit ABI widths did not make the old C function types compatible.
This change does not establish a unique original source declaration.

Production also adopts the best independently reviewed producer body: a
consumed long `cur` snapshots the second selector read for lookup/helper input,
and short `zero` captures the boolean after the actual helper call and before
the queue writes. The later field-selector reread is retained. No other source
body/header changes, register or identifier hints, dummy code or padding were
introduced. The new980-byte context SHA256 is
0488670383ba719e76566aac78e5b5c9b2a860b9e6bf662dc08d15561ae11561;
protected42 callback bytes and its17996394… SHA256 remain identical. Only
_f27310 is retained. Producer390 still differs in34 bytes/29 instruction words,
the actual tile writer476 remains raw-negative, and the callback dispatch
still lies two bytes early. None receives new C credit.

Root's new full semantic harness compares176 complete original/candidate
producer executions using the actual ROM tile writer274c0 and actual private
_divls30d40, without stubbing or redirecting either. Only producer2733a–274c0
is patched in memory. All external reads/writes/calls agree, including5833
writes and600 divisions per image; stack, PR and preserved registers agree.
An independent subagent replay also checks queue packing and every write bound.
These are finite initialized game-domain traces with valid descriptor/tile
storage and signed32 subtraction constrained against C overflow. They do not
prove all inputs, native hardware behavior, compiled-writer correctness or
strict byte matching. They add zero coverage. Evidence is frozen in
session_board2733a_full_semantic/ and its independent review directory.

A producer cast mutant that previously changed layout is now optimized away
and cannot serve as a negative test. The replacement directly removes the
callback's required signed high-word narrowing. Native compilation shortens
the callback, and existing strict function-boundary validation rejects the
nominal42-byte cut. Actual failed stale/over-specific guard logs are preserved,
and the final two native compiler tests pass. The production proof tools,
map, nine-entry reviewed registry and fixed denominator remain unchanged.

The preliminary three-line carrier-only candidate was separately verified
with unchanged9150d42… context, but is superseded by this stronger producer
context. Its original pins, verification and build/test logs are preserved in
session_checkpoint18/interim_carrier_only/. Final source SHA256 is
ad6ee9c84b241ccff2d437c5c31e243306c276a6843e3b913f6e4ce340f2cf3f;
final test SHA256 is
de207a60fc63d9ca0e336fc0ec498307f1701e282c11693e441c237042b5bd99.

Other parallel work produced no new matching range. One unchanged fieldlater
source was freshly compiled at true5b80:1576 bytes versus nominal1616, with
all24 original DIR32 relocations authenticated and all four bodies negative.
The other six missing original-context receipts remain unresolved, rather
than being classified collectively negative. Independent interval-map audits
corrected two candidate premises: shifted eeb0/eeb4 are already retained in
EEB0–EEBC, and allocator26098 is already retained in25f6e–26264. Neither is
fresh ASM coverage. A read-only compiler backend audit found no preserved
optimizer/allocator trace in the normal wrapper output; no debug/output-mode
experiment was performed. Corresponding private evidence directories are
session_fieldlater_original_receipt/, session_shifted_exact_review/,
session_allocator26098_review/ and session_board2733a_backend_review/.

Final latest-body validation passes in both isolated and canonical projects:
clean make split/check/report preserves both original EPROM SHA1s and the
combined SHA1; 133 tests pass with both native compiler/permuter flags enabled
and zero skips (15.654s isolated,15.813s canonical). Final checkpoint18 verifier
checks all10 production pins, protected42 and980context hashes, unchanged
nine-entry registry, 191-unit report and combined/individual ROM hashes.
Independent final source/test review is frozen in
session_board2733a_production_best_review/, REVIEW SHA256
9e8929ff1a2129d2305976d0b00a84832dac2e44bb7b24df9ed0532c5ae1ccb2.

Checkpoint18 coverage is unchanged121792/200698 (60.68421%), gain0 for this
checkpoint and12638 from initial109154. There are78906 bytes incomplete:
77268 non-exempt plus all1638 compiler-runtime bytes. Report remains191units,
575/785 matched functions and141 complete units; heuristic called-function
count remains657/863. Runtime exclusions do not reduce the denominator or
complete the literal100% goal. No new switch/indirect/boundary proof capability
was implemented. Existing design approval question remains unanswered;
automatic goal continuations do not supply approval. Further work must resolve
real supported source/compiler causes or obtain the pending proof-design
approval, without counting finite semantic agreement as strict matching.


### Read-only continuation after checkpoint18

Canonical18 production10pins, report121792/200698 and original ROM were freshly
revalidated before this turn. The previous turn is classified as progress:
its authoritative genuine producer context/test changes and full canonical
verification remain saved. This turn adds supplementary source/receipt
knowledge; no production source/map/tool change, new compiler invocation,
new linker invocation, extraction capability or C credit occurred.

Two old discovery limitations are resolved using existing exact-source
historical artifacts. VM best_current sourcee55a6b… has a native original
972-byte context with23 nominal roots and20 independently authenticatedDIR32
records. The three ASM bodies remain negative: f2005/146 differing bytes,
f29a206/264, f3a2205/292. The other20 raw-exact functions are alreadyC;
plain default rejection of their two existing proved tail jumps is preserved.
Checksum source828d74… has an original1216-byte context, three nominal roots
and26 authenticDIR32 records resolved from actual external authorities.
30880 has125 raw differences/defaultreject308f8;30a44 has54/defaultreject30a46;
its274-byte30c2e suffix is exact and alreadyC. No unchanged recompile was needed.

Together with the prior fieldlater true-origin receipt, these supplement the
immutable20/27 census to23 separately audited selected original-linked
contexts. Four selected receipts remain unresolved: menu genuine_full,
save_reader best_negative, boardclear best312 and boardscroll state_2_0.
Inherited provenance/source-binding/map dates remain explicit, and unresolved
cases are not collectively labeled negative. The old census is not rewritten.
Evidence: session_coverage_gap18_review/VM_RECEIPT.json,
session_checksum_original_receipt18/EVIDENCE.json and
session_context_receipt_inventory18/INVENTORY.json with frozen input pins.

The fresh-root selection rejected CBA4 as an interior continuation. Actual
CAC8–CF68 is a real1184-byte menu callback with64-byteframe and ordinary
RTSCF2A/restoreR14CF2C; nextCF68 starts a genuine prologue. The previous
routine exits via JMPCA86/restoreCA88, not a supposed RTS atCA8A. Its pool
CA8A–CAC8 includes the misleading words00C8/00CC. Initialized-data record
31410 stores ROM3141C,RAM6030C7C,size4EE5. Its physical callback slot330D0
maps toRAM6032930; actual A4FC/A4FE load and A500JSR use tablebase603292C
and signed, scaled index1 to select RAM600C348→CAC8. These separate data/code
mappings are independently authenticated, not inferred from scanner labels.

CAC8 already has175 substantial historical definitions/130 distinct body
variants, so it is not an undrafted new family. Cleaner earlier examples still
leave repeat/history/counter initialization unresolved. The proposed whole-
state constructor is disproved: actual ACDC writes only the incoming selector
word atACF8/AD02/AD10, never the other CAC8 frame slots. Its font callee's
RAM602A96A maps to actualROM2B0EA, as the existing corrected font source already
records. No invented constructor, zero initialization, fake predecessor or
duplicate new C body was produced. Selection/constructor reviews are frozen
in session_undrafted_entry_review/ and
session_coverage_gap18_review/menu_cac8_review/. The latter authenticates420
actual CFG instructions/39 ordinary calls without treating oracle support
as compiler acceptance. Further CAC8 work requires an authentic source
account of its bookkeeping or a supported new mechanism, not a width matrix.

Producer remaining-difference inquiry is also terminal negative. Its field,
k and p/a/b values already have all authentic consumed later uses represented.
The record-address scratch dies at2738e. Six existing genuine helper changes
independently preserve all390 baseline producer bytes, so those helper
mechanisms do not explain this allocation difference. Unused legacy helper
prototypes and the queue's erased five-long protocol are not typed caller
authority. Current producer remains34raw-negative; protected42 stays exact.
No new source mechanism is justified without original source/header, original
typed local metadata or genuine translation-unit/compiler evidence. Frozen
session_board2733a_remaining18_review/ pins34 inputs and this bounded finding;
it does not claim all possible source effects are impossible.

All lanes are terminal. Canonical checkpoint18 remains121792/200698 (60.68%),
133 previously verified tests/zero skips, unchanged original ROM hashes and
78906 incomplete bytes, including all1638 runtime bytes. Production was
unchanged, so full compiler/build tests were not redundantly repeated. Literal
100% goal remains active and incomplete; pending proof-design approval is
unanswered and no switch/indirect/boundary workaround was implemented.


### Native receipt continuation19 (production checkpoint18 unchanged)

Three local subagents resolved the selected boardclear, boardscroll and
save-reader receipt gaps. One unchanged normal SHC5.0r32 compile each was
used for boardclear and boardscroll, both120s bounded and terminal; save-reader
uses an existing exact-source manifested native context, with no new compile
or link. Frozen evidence is in session_boardclear_receipt19/,
session_boardscroll_receipt19/ and session_save_reader_receipt19/.

Boardclear278C0–27B50 emits656 bytes with22 raw differences/defaultreject278C8;
allnine original DIR32 records authenticate. Its historical register qualifiers
are unchanged/disclosed; old comment-only alias is never treated as the exact
selected-source pin. Boardscroll27B50–27E70 emits792/800 bytes,526 common-extent
raw differences plus eight missing; allfive DIR32 records authenticate, default
actual-context rejects27B52. Genuine short offset wrap/impossible comparison
remain intact; signed-shift/add domain limits are explicit. Save-reader's668
bytes have four nominal roots and12 authenticated DIR32 records. Checksum132
and setter8 are alreadyC and still exact/defaultaccepted; writer268 differs88
bytes and reader260 differs30. Current retained original EEPROM exports/whole
unit equality independently authenticate actual external entry authority.

These supplement the immutable20/27 census and23/27 inventory18 to26/27
separately audited selected original linked contexts. Remaining menu source
is not classified as a linked/raw-negative receipt: saved object has1164.text
plus250 allocated.rodata bytes,40 original DIR32 records (23data), and following
B2F4/B352/B36E roots shift+88. Existing default rejection before linking remains.
No exact-source manifest or linked ELF/bin exists for that saved compile.

Read-only menu data audit uses actual boot descriptor31410 to map automatic
array100 bytes toROM3320E and string/padding150 bytes toROM33274. Each run is
exact; originalFFFF2-byte gap at33272 prevents one uniform native section
base from matching both. Native sectionalign4 also differs original array
RAM6032A6E2mod4. ROM uses three actual private R0=count/R1=dest/R2=src copies
40/40/20 to stack68/28/8; saved object uses ten+ten+five long copies, both108frame.
Independent review checks original object/symbols/relocations/data/disassemblies
with provenance/placement limits. No static substitution, fake private-ABI
wrapper, padding, section extraction or flag trial is justified. Existing
compiler manual/help documents general optimizer/layout settings but supplies
no authenticated original menu initializer choice. Private evidence:
session_menu_data_receipt19/ (independent review_graphics/),
session_menu_initializer_evidence19/ and session_context_receipt_inventory19/.

Fresh read-only checks on both hosts pass all10 production and27 checkpoint18
artifact pins, report121792/200698, original ROM/EPROM hashes and preserved
133-test/zero-skip results. Two new native links, zero production edits/newC;
full unchanged builds/tests were not repeated. Only absent local built-ROM
outputs and remote private selected-source snapshots were narrowly mirrored
before final checks; original source/map/proof tools stay unchanged. Canonical
checkpoint18 remains60.68421% with78906 incomplete (77268 non-exempt +1638 runtime).
This is receipt/source-mechanism progress, not matching-byte gain. Literal100%
goal stays active/incomplete. Pending switch-proof design approval remains
unanswered, and no new switch/indirect/boundary verifier capability was added.

### Source/native continuation20 (production checkpoint18 unchanged)

Three local subagents reviewed genuine ordinary entry roots and archived
source bodies. The bounded18-root piece/system census, six graphics roots
(81cc/85d8/87b8/9098/9180/96ac), rank12ad4, timer12fa8 and task191a4 families
already have substantial drafts. Existing typed graphics, rank allocation,
timer event-order and status-offset snapshot alternatives are documented;
no fresh register/name/declaration-order/width matrix was started. Evidence
is frozen in session_fresh_coverage20/, session_fresh_graphics20/,
session_fresh_task20/ and session_status_offset20/.

A genuine source correction was found: gravity3e2e loads RAM0602df7c, whose
retained original sound export is ROM2e6fc(void short), while five archived
drafts call f2df7c(int). The canonical piece translation-unit extension keeps
all15 existing definition bodies unchanged and appends the real gravity and
helper bodies with that corrected sound call. Only real field views replace
padding; four inherited inert statements are disclosed unchanged, with none
added. Independent full preflight and narrow scalar/event-order reviews
accepted the source with explicit SHC conversion/game-state domain limits.

One guarded normal SHC5.0r32 compile and one link are terminal in
session_gravity_native20/. Original native4320-byte context has17 authenticated
roots and38 DIR32 records; every relocation reconstructs the linked bytes.
Protected2f68–3c88 remains3360/3360 exact/defaultaccepted, including shared0364
at3d14. The actual sound relocation resolves0602df7c, independently verified
against the complete7200-byte retained sound unit. The unchanged preceding
DAS draft emits426 rather than422 bytes, shifting gravity/helper to3e32/3f96,
both+4. Their genuine relative356-/178-byte bodies differ only3/2 local BSR
displacement bytes; nominal-address comparisons differ338/162 bytes. These
relative diagnostics are not matching-byte credit. Original shared pool3f0c
does not match. The default verifier rejects actual function boundaries, and
actual-root checks reject incorrect original addresses. No extraction or
integration occurred. Independent saved-native audit is frozen in
session_gravity_native20_review/; no compiler retry, new flag or proof mode.

The bounded DAS cause review identifies one net extra EXTU.B instruction and
an additional alignment halfword, not two extra extension instructions.
Closed delay6/8/9/10/14 and direction0/16/32 ranges are semantically faithful;
archived type/inline alternatives do not establish a new supported correction.
The remaining placement requires authentic source/TU/compiler evidence, not
a width guess, forced root, pad or patched BSR.

Production remains121792/200698 (60.68421%), with78906 incomplete bytes:
77268 non-exempt plus all1638 runtime bytes. Original ROM/EPROM hashes and
checkpoint18's133-test/zero-skip results remain preserved; unchanged production
does not require repeating full builds. Zero newC this continuation. The
literal100% goal remains active/incomplete. Pending switch-proof design
approval is still unanswered; no new verifier capability or denominator
exception was introduced.

Final local input checking found two unequal old native-object mirrors and a
missing linked ELF. The two local objects were preserved privately without
assuming their source binding; only current canonical sound.o,
f_2f68.context.o and tgm2p.elf were mirrored after terminal transfers. This
does not alter canonical source/map/proof tools or add compiler invocations.
session_continuation20/ pins the mirrors, all terminal unit freezes and the
goal/plan, and verifies both local and canonical production/evidence inputs.

Object metadata qualification preserves distinct whole-file versions: the
graphics inventory consumed old local306aa for entry corroboration and used
original ROM directly for caller authority. Its saved old object and current
canonical150d68 have identical ELF headers/text/roots/relocations and differ
only in SourceDate.comment; sound mirrors likewise differ only in comment.
However, earlier ENTRY_ABI and precompile receipt recorded prefix-object272772
and that original file is unavailable for rechecking. No equivalence to that
missing version is asserted or timestamp fabricated. A separate current
authority audit validates actual150d68/retained3360 and sound7200. Final checks
qualify the historical reference and explicitly report the unconfirmed old
whole-file pin; they do not silently rewrite frozen historical evidence.

Current-authority qualification is terminal: exact saved150 and observed
current459 original objects separately authenticate15 roots/33DIR32, raw/default
retained3360 and external0364, while sound41roots/215DIR32 authenticate7200.
Saved306/150/459 non-comment sections agree; unavailable272 remains qualified.
Immutable original copies, rather than mutable build-path timestamps, retain
those whole-file version pins. Production/goal metrics remain unchanged.

The user's stalled-goal question identified a process problem: repeated
receipt/provenance continuations consumed time without matching-byte gain.
After closing this check, do not repeat exhausted lanes or chase generated
object SourceDate metadata. Further compiler work needs a concrete, evidence-
supported source/compiler mechanism and a bounded matching task. If no such
work remains, apply the existing blocked-goal audit rule honestly rather than
manufacturing activity. Pending proof-feature approval remains separate from
ordinary already-authorized source matching.


Continuation 21: stalled-goal diagnosis

Production remains 121,792 / 200,698 (60.68421%); 78,906 bytes remain.
No source/map/proof-tool production changes or compiler/linker runs occurred.
The three local workers completed bounded player/queued-row/call-identity,
wave/cache and save-reader checks without establishing a new source correction.
These limited negatives do not establish global exhaustion. Private reviews
are in session_causal_candidate21, session_graphics_correction21 and
session_save_contract21.

A requested global draft-presence check did not complete: its 120-second and
30-second parser attempts terminated with timeout 124, produced no shortlist,
and left no active process. No missing ordinary root was authenticated; do
not claim every unmatched root has a substantive draft. Do not repeat broad
corpus scans, provenance checks or exhausted variant matrices as a substitute
for a concrete matching hypothesis.

This turn made no matching-byte gain and supplied no new compiler candidate.
The previous gravity correction remains blocked by the known four-byte DAS
placement difference. The separate raw-exact 190-byte switch candidate still
awaits the already-presented verifier design approval. The literal 100% goal
remains active and incomplete; no completion or denominator exception is
claimed. Do not infer approval from an automatic continuation or from elapsed
time.


Continuation 22: no matching progress

The preceding goal turn21 is classified no progress. This turn rechecked
canonical report121792/200698 and tested a proposed next action against the
existing source/native evidence before any compiler invocation. Pair-only
3e2e/3f92 cannot preserve the five same-TU BSR calls to35f0/30d0. The earlier
review already recorded this restriction; fresh independent review confirmed
it. The authentic private pair source is explicitly review-only and must not
be compiled as another known-negative experiment.

A bounded original-ROM check of small report entries found literal/interior
seeds and two real shared-pool helpers8b7c/e39c. Existing genuine context and
text-helper reviews already cover their failed source families. No source
correction or new native candidate was established. There were no production
source/map/proof changes, no compiler/linker runs, and zero matching-byte gain.
This turn is no progress, not a verified wait; every worker is terminal.

The current pipeline is at an impasse: its only concrete ready positive
candidate is the separate raw-exact190-byte switch span. Its proposed verifier
capability still needs the previously requested human design approval.
Ordinary reconstruction remains authorized, but current bounded inquiries
supply no new evidence-backed matching mechanism. This is not a proof of
global exhaustion or an assertion that all remaining code is impossible.
Two consecutive goal turns21/22 have now returned no progress under this same
pipeline blocker. Keep the literal100% goal active/incomplete until the
blocked audit threshold is satisfied; do not recycle known-negative source,
provenance or corpus checks to disguise stalled work.


Continuation 23: goal marked BLOCKED

Fresh read-only canonical verification confirms unchanged checkpoint18:
121792/200698 (60.68421%),78906 incomplete bytes, all10 production and27
checkpoint pins, and original ROM/EPROM hashes. Previously completed133
no-skip tests remain historical validation; none was rerun or represented as
fresh. All local agents are terminal; no compiler/linker/shared build is live
in this pipeline.

Turns21,22,23 are three consecutive no-progress goal turns under the same
current pipeline blocker: no new evidence-backed ordinary matching candidate
was established, and the only concrete ready positive candidate needs the
still-unanswered switch verifier design approval. Existing source experiments
and broad audits must not be restarted as filler. This is not a claim of
exhaustive impossibility or completion, nor an SSH/compiler outage.

The goal service confirmed status BLOCKED on continuation23. The full literal
100% objective,200698 denominator and remaining runtime requirements are
unchanged. The ready next action, upon explicit human approval, is the reviewed
separate opt-in fixed13/R0/R1 guarded switch capability with completed CFG,
original-ELF ownership and table/relocation validation, adversarial tests and
independent review, followed by actual candidate/whole-ROM validation. Design:
tools/shc_probe/cases/session_switch_review/REVIEW.md. This candidate is190
bytes only; its acceptance would not satisfy the full100% objective.


Continuation24: approved switch proof integrated, +190 matching bytes

User explicitly approved the switch design and instructed the primary agent to
do everything itself going forward, without subagents or the brainstorming skill.
That directive supersedes the original delegation preference and all historical
approval-blocked notes. The goal service is active again. No new subagent was used.

The fixed13/R0/R1 opt-in switch proof is implemented in tools/switch_proof.py
and tools/c_prefix.py, with the explicit guarded-switches:1 build header.
Default MOVA/BRAF rejection remains. Original ELF text, function ownership and
relocations are checked; the complete CFG proves guard dominance and rejects
late bypasses, slot entry, table/code/literal overlap and invalid destinations.
Compiler input is snapshotted, stale outputs are invalidated, and proof manifests
are published atomically after successful packaging. Mixed switch/tail modes
are deliberately unsupported in this first family.

src/rank_switch_14b10.c preserves the reviewed genuine best_raw.c function/type/
declaration bodies. Canonical splits now retain exactly14b10–14bce,190 bytes,
and the packaged object exports only_f_14b10. Actual13 table destinations,
original object, unmodified linked bytes and complete proof were validated.
Isolated and canonical clean split/check/report builds reproduce the original
ROM SHA1 c84cf538962ddbb377290301d76d75d8b542e5a2 and original EPROMs.

Current authoritative report:121982/200698 (60.77888%),191 units/142 complete,
576/784 report functions. Heuristic called-function count is659/863 and is not
the fixed byte denominator.78716 bytes remain:77078 non-runtime plus all1638
runtime bytes. Total gain from109154 baseline is12828. The full100% objective
remains active and incomplete; this is concrete matching progress.

Both isolated and final canonical suites passed160 tests with zero skips and
PREFIX_COMPILE_TESTS=1 PERM_SETUP_TESTS=1. The first canonical suite had one
sh-elf-nm/read_symbols process error. The immediate symbol scan and a complete
diagnostic recheck passed without code changes; the original stderr was not
included in that first exception, so its transient cause is unconfirmed. Both
logs are retained. Do not call that initial failure a verified compiler bug or
silently discard it. Native packaging/source-change/default-mode/ELF corruption
negatives and independent structural fixtures are included in the160 tests.

Review was performed by the primary agent per user direction, not by a separate
agent. Implementation review:session_switch_impl24/REVIEW.md. Final report,
compiler/linked/packaged artifacts, manifests, logs and fixed production hashes:
session_checkpoint24_switch/{RESULTS,FREEZE}.json. Do not reuse checkpoint18's
production pins as a current-state assertion after these intentional changes.

Next concrete candidate is the existing raw-exact506-byte wave27e90 body,
which currently rejects a same-function literal JMP loop back. Any proof for
it must establish original .text relocation identity, unique target definition,
complete CFG edges and shared literal dependencies; generic JMP acceptance is
not a substitute. Its existing fixed-multiply assembly helper must be assessed
and disclosed consistently with project semantics; do not introduce assembly
or bytes to fake C matching. Continue solo, with no brainstorming approval gate.

## Continuation 25 — verified wave loop (+506 bytes)

Integrated the genuine f27e90 body at 0x27e90–0x2808a with an explicit,
default-off local-loop proof. The proof authenticates the original ELF relocation,
backward target, complete control flow, delay-slot ownership and literal data;
it publishes evidence only after all checks pass. Existing source context retains
the project's four-instruction fixed-point assembly helper and archived inert
compiler hint. Sine/cosine declarations now match the actual int ABI.

Canonical and isolated clean builds reproduce the original ROM and EPROM hashes.
Both full suites pass 179 tests with zero skips. Frozen artifacts and production
source pins are verified locally in tools/shc_probe/cases/session_checkpoint25_wave/.
The primary-agent review is in tools/shc_probe/cases/session_wave_loop25/REVIEW.md.

Current verified coverage: 122,488 / 200,698 bytes (61.031002%), a gain of 506
this continuation and 13,334 from the initial baseline. Remaining: 78,210 bytes,
including all 1,638 runtime bytes. Goal remains ACTIVE and incomplete. Work
continues solely in the primary agent, without brainstorming or further approval
gates. The following f2808a still has ten raw byte mismatches; prior negative
register-allocation sweeps must not be repeated without new evidence.

## Continuation 26 — verified field-flag callback (+14 bytes)

Previous continuation25 is concrete progress. This continuation adds the exact
14-byte f8156 callback, now retained at8156–8164. The entire genuine source body
is identical to existing item_8164.c; only header/comment retention metadata
changes. The following104-byte function remains independently retained.

The separate default-off field-flag-tails capability proves the complete seven-
instruction leaf, exact flags308 OR0x20 store in its uniquely owned delay slot,
unchanged arguments/stack/special registers, complete CFG and literal ownership,
and the original zero-addend target relocation. Ordinary defaults remain strict.
The target21d94 is independently authenticated by verified caller8430's actual
JSR84c4 and original ELF relocation8510. Its complete ordinary CFG has952 normal
instructions plus39 owned slots, a singleRTS and balanced296-byte frame. Target
ASM remains incomplete; its review gives no target coverage credit. Review and
evidence: tools/shc_probe/cases/session_flag_tail26/.

Isolated clean build and189-test full suite passed, followed by12 focused tests
including two additional literal/provenance negatives. Final canonical clean
build and191-test full suite pass with zero skips and original ROM/EPROM hashes.
All checkpoint artifacts and eight production pins are verified locally:
tools/shc_probe/cases/session_checkpoint26_flag/{RESULTS,FREEZE}.json.

Coverage is122,502/200,698 (61.037975%), +14 this continuation and13,348 from
baseline. Remaining78,196:76,558 non-runtime plus all1,638 runtime bytes. The
full literal100% goal stays ACTIVE and incomplete; primary agent works solo
without brainstorming or approval gates.

Before this integration, six bounded wave dataflow/helper compiles yielded no
improvement. Baseline and two no-argument helpers remain10 differences; explicit
speed local/value helper yields61; moving j initialization yields88 and fails
the protected506-byte proof. Evidence is frozen in session_wave_dataflow26/.
Do not repeat these forms or count their unchanged output as progress.

## Continuation 27 — separate gravity integration validated (+534 overall)

Previous continuation26 was concrete progress. During this continuation the
separate piece session integrated its534-byte gravity range on nuada. The
canonical source and split changes were preserved and copied locally; this
primary agent did not author that integration or delegate new work.

Fresh independent isolated clean split/check/report and191 enabled tests pass
with zero skips. All534 bytes3e2e–4044 equal ROM under the unchanged default
verifier. Original ELF has all17 nominal function roots; the packaged object
exports only_f_3e2e and_f_3f92, has no relocations and no outside literals. The
source's preceding3782 context bytes, including unmatched signed-index DAS,
stay excluded. Sound pool3f28 is correctly0602df7c targeting actualf2e6fc.
Source attribution: tools/shc_probe/cases/piece/GRAVITY_RANGE.md.

An initial isolated build started before file sync terminated and read the old
split map during splitting, causing link-boundary errors after the new map
arrived. This was primary-agent orchestration error, not a source/tool defect.
Sync completion was confirmed; a fresh clean build and full suite then passed
without source fixes. The failed log is preserved with the passing evidence.

Final checkpoint:123036/200698 (61.30405%),195 units/145 complete,578+2=580
matched report functions. Gain from initial baseline13882 bytes. Remaining77662
comprises76024 non-runtime and all1638 runtime bytes. Original ROM/EPROM hashes
remain exact. Artifacts, native original/extracted objects, reports, passing
logs and nine production pins: session_checkpoint27_gravity/{RESULTS,FREEZE}.json.
The full literal100% goal stays ACTIVE and incomplete.

This primary agent's medal work produced no additional source match. Eight
normal native compiles ruled out genuine table accessors, a drawing helper and
contiguous ROM aggregate views for the four-byte literal-order mismatch. The
best new accessor has22 differing bytes; other new forms shift actual roots or
regress further. Frame accessors change loop structure but retain the same wrong
table order, so no unroll-only flag/directive trial was justified. Evidence and
source/ELF/raw pins: session_medal_accessors27/ALL_RESULTS.json and FREEZE.json.
Park these exact forms rather than repeat them. Work continues solo without
brainstorming; historical checkpoint26 production pins are now superseded by
the intentionally changed split map and new gravity source.

## Continuation 28 — DAS conversion evidence, no new C bytes

Previous continuation27 made verified progress. Five bounded native compiles
used the newly aligned gravity context: signed-index DAS baseline15 raw differing
bytes, paired explicit unsigned-index/wide-delay form240, two staged-threshold
forms249 each, and an actual inline byte-copy initializer395. All new forms
shift the following gravity entry and fail its protected534-byte boundary.
The byte-copy form additionally changes an earlier protected prefix byte.
No canonical source, map, proof, denominator or runtime rule was changed.

Original ROM requires index zero-extension at3d36 and delayed byte conversion
intoR9 at3d40; the baseline omits the former and narrows delay early at3d2e.
These concrete differences explain why the high normalized score is insufficient
and the signed-index draft must remain excluded. Prior standalone type, cast,
conditional and helper families were inspected rather than reswept. New negative
evidence rules out these specific combined/staged/index-copy mechanisms; do not
repeat them. Source, native objects, resolved bytes, roots and raw negatives are
frozen in session_das_conversions28/{ALL_RESULTS,FREEZE}.json and REVIEW.md.

Checkpoint27 remains authoritative:123036/200698 (61.30405%),77662 remaining
including1638 runtime. Its191-test whole-suite pass is historical, not newly run
this turn. The full literal100% goal stays ACTIVE and incomplete. Continue solo
without brainstorming, seeking another source discrepancy rather than loosening
validation or accepting the mismatched DAS context.

## Continuation 29 — contextual successor recovery (+22 bytes)

The current verified checkpoint before this continuation was136836/200698 bytes
(68.18005161984674%). A new strict c-range now retains the complete22-byte
f225e4 aggregate-copy function at225e4–225fa. Its genuine f21d94 predecessor is
compiled only as context; all2162 context bytes remain excluded and assembly-backed.

A128-way behavior-equivalent context reduction placed the successor two bytes short.
A45-way SHC idiom sweep found that separating the f17614 call assignment adds exactly
one instruction and restores the original successor address, instruction schedule and
both external literal displacements. The retained function's complete CFG, delay slots,
source-table literal06035670 and SHC copy-helper literal060308ec all match the ROM.
Evidence: research/2026-10-05-f225e4-context-range/.

Fresh exact-ROM check passes (program SHA-1 c84cf538962ddbb377290301d76d75d8b542e5a2;
both chip hashes exact). The full native suite passes272 tests with zero skips. The
report is136858/200698 bytes (68.19101336336186%),622/778 functions and172/214
complete units. The tailnet dashboard publication was verified at entry150. The full
literal100% goal stays ACTIVE and incomplete; continue solo without brainstorming.

## Continuation 30 — production toolchain ruled in, alternatives ruled out

No new bytes in this continuation; checkpoint29 remains136858/200698
(68.19101336336186%). Primary online documentation and fresh native experiments
confirm the production toolchain choice. MAME identifies the PS5V2 CPU as Hitachi
HD6417604F28 SH-2. Renesas identifies V5 as the SYSROF family and documents the
current macsave/speed semantics.

All156 current production sources compile to identical text/relocations/global roots
under SHC5.0R31 and R32. V5.1R01 differs on17 sources. A five-range exact-ROM
matrix across all11 installed releases gives only5.0R31/R32 a5/5 result; older5.0
and every5.1 release lose at least one authenticated range. Existing native ASMSH and
Hitachi LNK/CNVS comparisons also resolve identically to production. Evidence:
research/2026-10-05-toolchain-validation/ and ...-toolchain-candidates/.

Keep5.0R32. Compiler switching cannot fix any current R31/R32 mismatch. Continue
with whole translation-unit source reconstruction, dual-ROM alignment and contextual
successor recovery. The100% goal stays ACTIVE and incomplete.

## Continuation 31 — predecessor-owned pool unlocks exact f9098 (+232 bytes)

The direct SHC generator investigation found a complete 232-byte successor at
9098–9180 whose instructions, switch flow, own literals and boundaries already
matched. Its only ten raw mismatches were three inline pool values owned by the
excluded f8c96 predecessor. A 292-case loop/type/alias sweep produced 42 layouts
that preserved every other retained byte but no honest spelling with the target
pool order, so those forms are now bounded negative evidence rather than a rut.

The production field_match_9098.c uses explicit typed context carriers only in
the excluded f8c96 loop to emit its predecessor-owned pool as 06065750,000fffff,
06065698. The retained f9098 body references none of them. The normal c_prefix
pipeline compiles and links all context, verifies every retained ROM byte,
exports only _f_9098 and packages only the exact 232-byte range. A negative test
that changes the final carrier value fails the byte verifier. Evidence and the
sweep are in research/2026-10-05-predecessor-first-57d4/f9098-pool-sweep/.

Clean split/check/report reproduces program SHA-1
c84cf538962ddbb377290301d76d75d8b542e5a2 and both exact EPROM hashes. The full
native suite passes 273 tests with zero skips. Coverage is now 137090/200698
(68.30660993133962%), 623/778 functions and 173/215 complete units: +232 bytes,
+1 matched function and +1 complete unit from checkpoint30. The full literal
100% goal remains ACTIVE and incomplete; continue solo without brainstorming.

## 2026-10-13 — verified callback dispatcher (+74 bytes)

Current authoritative coverage is137546/200698 =68.53381697874418% C. The agreed goal remains199060 C bytes with exactly1638 approved runtime ASM bytes, leaving61514 non-exempt bytes. It remains ACTIVE; this supersedes older progress snapshots and solo-work statements above. The authorized two-agent workflow remains in AGENTS.md.

The complete74-byte callback dispatcher2769e–276e8 now matches from genuine C. Replacing early return with explicit else/common return changes native scratch-history selection and fixes the last three bytes. A narrowly constrained dynamic-callback tail proof preserves raw equality and verifies complete CFG, original ELF provenance and balanced exits. Full304tests (zero skips),513 independent adversarial checks, canonical split/check/report, both chip hashes, two cold whole-ROM replays and live publication156 pass. Evidence: research/2026-10-13-callback-test-register/FINAL_REVIEW.json and docs/research/2026-10-13-callback-dispatch-match.md.

The94-byte startup helper remains five bytes different. Its0x40182f branch-emission scratch already exists, so the callback mechanism is not a new source fix there; research/2026-10-13-startup-callback-mechanism records861 authenticated selections and200 archiveddefinitions. Investigate the following276e8 setter parameter storage only after prior89controls and real context are reconciled; no duplicate broad sweep.

## 2026-10-13 — verified callback setter (+98 bytes)

Current authoritative coverage is **137644/200698 = 68.58264656349341% C**,
increased from137546 by98 bytes (+0.048829584749225205 percentage points).
The agreed goal remains199060 C bytes, with61416 non-exempt bytes left and
exactly1638 approved runtime ASM bytes. The goal remains ACTIVE and incomplete.

The complete callback setter276e8–2774a now matches from ordinary C. Authentic
SHCMDL evidence identified incoming/conversion register priority, stack spill
frequency, and outgoing argument preassignment. A named narrowed register formal,
a consumed second-value local, and coherent long(int) getter contract recover
all98 bytes. The getter's accepted608-byte unit and all5862 affected existing
bytes remain exact. Combined retained232 bytes pass the unchanged default range
proof, with eight whole functions and20 external literal dependencies. No new
assembly, proof extension, denominator change, or runtime exception was added.

Canonical and staged split/check/report,304 native-enabled tests with zero
skips, independent original-object/source review, two cold whole-ROM replays,
236 frozen input pins, both original chip hashes and program SHA256 all pass.
Live dashboard publication157 reports137644 bytes. Authoritative receipt:
research/2026-10-13-callback-setter-acceptance/FINAL_REVIEW.json; explanation:
docs/research/2026-10-13-callback-setter-match.md. Exactly11 source/split paths
changed; canonical-before retains the pre-integration backup.

The94-byte startup helper remains excluded with five raw differences. Its
branch-scratch history is already active, so no duplicate callback control is
justified. The next larger lead is96ac's genuine consumed lifetimes: original
4-byte frame and separate sound exits versus native16-byte frame, early fade-row
cache and merged exits. The actual-char sound ABI control is closed negative;
revisit the definition/lifetime graph before one bounded source experiment.
Frontier and routes are refreshed:44 ASM ranges,61416 unresolved bytes.

## 2026-10-13 — native frame/exit recovery and CSE investigation

Previous turn was verified progress: callback setter +98, canonical137644.
Fresh final-review replay confirms all236 source pins, original ROM identity,
current report137644/200698 (68.58264656349341%) and remaining61416 non-exempt
bytes. No additional source bytes are accepted in the following research.
The goal stays ACTIVE with the full199060-byte target and1638 runtime exceptions.

f96ac now has a concrete mechanism baseline: explicit dispatch labels recover
two sound tails; full-width snapshot locals eliminate three redundant promotion
spills. Their composition puts the timer atSP0 in the original4-byte frame.
Signed int snapshots restore two original signed comparison opcodes. All472
protected bytes and nominal roots remain exact, but the full1252-byte owner
still has1039 differences including28missing; it is not eligible. Both captures
and normal/debug MDL replays authenticate native REG/ILB. Combined packet22stages:
research/2026-10-13-field96ac-combined/REPORT.md, independently reviewed in the
lifetime packet. No repeated scalar-width or dispatch grid is justified.

One new flat-byte-table control preserves all512 index/column address cases
but transforms row CSE to a shared scalar index, adds two want spills and
remerges sound exits. Its998diff count is not acceptance or overall improvement;
all472 protected bytes remain exact. Native11-stage packet and independent
review: research/2026-10-13-field96ac-table-address/REPORT.md. That route is closed.

Writer1326c native PEP propagation is now precisely traced: it retargets immediate
1 fromR4 toR0 then deletes the R4→R0 copy when both register-use checks pass.
All nativeoutputs authenticate, eight stages, writer88diff/protected140exact;
prior seed/formal alternatives remain closed. The HUD named-inline-register
transfer is byte-identical to its rejected predecessor (eight stages), so no
register spelling grid follows. See save-writer-review and hud-inline-binding
packets. These findings narrow future experiments; none earns source credit.

Active authorized field96ac follow-up: callback_review agent isolates the MDL
pass and gate creating/hoisting the row CSE from the signed2D candidate, at most
24 actual stages, no source controls before causal evidence. New packet:
research/2026-10-13-field96ac-cse-origin. Parent alone integrates; no nested agents.


### Continued native evidence: field CSE and reset branch

The field96ac CSE packet closed at18 actual stages. Authenticated hardware
observations locate an early global-leaf materialization followed by409480's
negative-symbol-descendant guard; this prevents extracting a row containing
that generated leaf. Four direct-global table operands restore late case-local
address arithmetic without additional loads. Owner1248bytes/1021differences
including4missing still fails; protected472 and all preceding context exact.
The frame remains4 with separate tails but volume, not timer, spills. Independent
parent source/output review is sealed in the CSE packet120-file manifest.

Parent target-promotion packet has11 ordinary/capture stages: unsigned-byte tgt
snapshot for actual byte stores plus direct-global comparison operands. The
predicted separate EXTU.B operations appear, but rawtargetSP0 and timerSP4
produce frame8 and merge tails. Owner1220/1042differences including32missing,
protected472 exact. No admission. callback_review is authorized for one further
unchanged-source MDL hardware observation under the24-stage total cap, to resolve
rawtarget's merged-binding allocation eligibility; no register-hint source is
authorized without that cause.

Read-only frontier inventory found a distinct88fe reset-branch mechanism after
reviewing112 definitions/45 bodies. One nonempty-else/common-return control
reduces full546-byte owner47 to31 differing bytes, fixes both predicted palette
call scratch registers and the following selection-base schedule. All16 roots,
31 real literal slots, protected228 and all other context bytes are unchanged.
Parent independently confirmed source delta and preserved bytes. Packet
research/2026-10-13-frontier-producer-inventory has8 actual stages so far;
callback_mechanism may spend remaining16 on paired unchanged-source native
hardware traces to locate the first fdff scratch/schedule divergence. No second
source variant authorized. Both agent assignments remain isolated; parent alone
integrates. Canonical137644/200698 unchanged,61416 non-exempt bytes remaining,
goal ACTIVE toward199060; these mechanism results are not verified C gains.


### Alias eligibility recovered; next native cache question

Target-promotion review used one authenticated unchanged-source MDL hardware
stage (12 total across parent/review). Nonzero rawtarget self-bind rejects
R4–R7 even when free. A distinct11-stage alias packet removes only redundant
want/target locals and reads the same globals at actual consumers. Both bindings
become zero; wantR4,targetR6,tablebaseR7,stateR5 match ROM, frame4/two tails return.
Full owner1248/982differences (4missing),protected472 exact; no admission. Parent
independent review is in field96ac-snapshot-alias/PARENT_REVIEW.json. Existing
frame and global-read semantics preserved, no output changes. Register-vol is
rejected by its65535 priority boost; timer alias has no proven eligibility gain.
Target-address lifetime already ends at genuine last store; volume address9/4
beats target address3/-2, so no redundant lifetime-shortening source is justified.

88fe producer-inventory packet closed24/24:935+936 native selector choices,
ordinary/traced objects identical,47→31 genuine residuals. The next separate
read-only mask-recipe packet identifies two-entry scratch-cache eviction as a
possible cause of silent R2 release between calls104/105. callback_mechanism is
authorized for one unchanged-source GEN observation, counting any fresh driver
within new24 cap, to authenticate eviction caller and active recipe. No source
control until that gate supports one. Fifteen prior mask/width controls remain
closed. The startup2d06 suffix lacks an evidenced nominal-length predecessor;
existing38-source alignment review does not justify another compile.
Canonical137644/200698 remains unchanged; no new full tests or cold builds were
needed for rejected research. Frontier/routes refreshed and --check passed.
Full199060 goal remains ACTIVE,61416 non-exempt bytes remain.


### Continued native gate work: reset masks and startup pointer binding

Verified production remains137644/200698 (68.58264656349341%);61416
non-exempt bytes remain. No new admission in these packets.

88fe mask-recipe closes23/24 stages: genuine consumed mode separates mask
cache ages, changes the evicted entry R2 to R1 and improves full546 residual
31 to21. Independent parent ordinary-object relink confirms all16 roots,31
literal slots,protected228 and44 changed bytes confined to owner. Native
mode remains allocatedR5 instead of originalR0, with R6/R7 homes swapped.
Comma read-only review found no demonstrated age boundary without the mode
web; not falsely labeled tested. Current callback_mechanism assignment
investigates FRT/MDL result forwarding in an isolated24-stage packet.

Startup branch-Y closes11 stages with native REG/ILB identity: falsep
self-bind coalesces with base toR14, while truep stays unboundR5. The
register-keyword route cannot remove that binding. Best94-byte helper
remains five differences; no strict credit.

Small-owner inventory freshly relinks EC0C656 (541 differences) and
F29A556 (415 differences, innerF3A2 root two bytes early); neither exposes
a new fast ABI/alias/common-return mechanism. Width native scheduling
already has a closed PEP gate, so callback_review pivots read-only to the
newly accepted callback setter's genuine following-context effects.

The agreed199060-byte goal stays ACTIVE with only1638 runtime exceptions.

### Reset owner: recovered accepted positive, then allocation tie

The earlier216 readiness negative was insufficient history: accepted217 at
`docs/research/2026-10-04-ready-sequencing-match.md` already proves split GLOBAL
updates keep distinct GEN ages while optimizing away the intermediate store.
Parent found the canonical positive and transferred it to88fe. Ordinary8 stages
recover all31 prior differences but introduce six earlier pa/pb R4/R5 swaps.
Whole546 owner,16roots,31literals,protected228 retain original extent/values.
No new coverage until all six match. This supersedes the earlier assumption
that a split global update necessarily emits a forbidden extra store.

Global-update-transfer20 stages authenticate native27-node allocation and
sort model for joined and split forms. No candidate was added: flags address
priority5→7 changes unstable partition order, swapping promotedpaTEMP3 and
pb, eachpriority3/profit1. Rawpa staysR6. Separate namedregisterpromotion8
stages recovers pair but coalesces rawpa and disturbs permanent homes,51diff;
rejected. Comma, inline-result and declaration guesses are not new positives.

Current native questions: genuine earlyreturn within explicitelse and actual
flags address numeric-node reference counting. Position-only numericaddress
model predicts the same badpair; numeric node71 uses a distinct measuredweight
gate, so one uniform actualaddress control is authorized to discriminate that
mechanism. Do not conflate type/hash position with a confirmed weight result.
Prepared acceptance scripts infield88fe-acceptance are unexecuted expectations,
not evidence of138190 C bytes. Current verified total remains137644/200698,
61416 non-exempt bytes remain; goal stays ACTIVE.

### 2026-10-16 cloud: readiness reset 88fe retained (137644 → 138190)

`src/field_reset_88fe.c` retains exact546 bytes [88fe,8b20) from the genuine
85d8 unit (c-range, 4986 context bytes excluded, 0 external literal loads).
The flags word is a fixed lvalue `*(unsigned long *)0x06064880` in f_88b4 and
f_88fe, so the shared literal 8998 is one numeric constant web; this fixes the
six promoted pa/pb R4/R5 swaps. Before/after: 137644 → 138190 C bytes
(+546, +0.272 pp, 68.8547%). Full304 tests (0 skips), canonical split/check/
report, both chip SHA-1s and two cold whole-ROM replays
(`research/cold-2026-10-16-88fe-a`, passed) pass. 60870 non-exempt bytes
remain; goal stays ACTIVE.

### 2026-10-16 cloud: VS setup 85d8 retained (138190 → 138670)

`src/field_setup_85d8.c` retains exact 480 bytes [85d8,87b8) as the c-prefix of
the genuine 85d8 unit (5052 context bytes excluded, 3 external literal loads).
The task pointer is loaded into a local before its test, the sound bytes are
plain stores, and b6 is cleared before the chained b4 pair (16 compiles). Its
terminal transfer needed a new exact r3 long-tail form C (two byte stores in a
three-register epilogue), approved by Colin, with mutation fixtures, plus a
reviewed `_f_2b4e8` registry entry (whole-C frame_2b4e8.o export, original
zero-addend R_SH_DIR32 at pool 8878). Before/after: 138190 → 138670 C bytes
(+480, +0.239 pp, 69.0939%). Full 314 tests, canonical split/check/report, both
chip SHA-1s and two cold whole-ROM replays (`research/cold-2026-10-16-85d8-b`,
passed) pass. 60390 non-exempt bytes remain.

## Non-matching track (shiftable build only; never matching coverage)

Functionally equivalent C for unresolved ranges, in `src/nonmatching/` and
`splits_nonmatching.txt`, linked only by `make shiftable NONMATCHING=1`.
`splits.txt`, `make check` and the coverage figures ignore it. A unit is
accepted when difftest reports MATCHED_TRIALS over 500 complete trials for
each of its functions and the shiftable build with it passes the full MAME
replay check. See `docs/research/2026-10-16-nonmatching-track.md`.

### 2026-10-16 cloud: nine never-executed units accepted (4,846 asm bytes)

Accepted: f_7fa0, f_8b86, f_ec0c, f_f29a+f_f3a2, f_1326c, f_2090c, f_20a9c,
f_21d94 and f_277d0+f_27862 (ranges 7fa0, 8b86, ec0c, f29a, 1326c, 2090c,
20a9c, 21d94, 277d0). `tools/nonmatching_check.py`: 11/11 functions
MATCHED_TRIALS over 500 complete trials. `make shiftable NONMATCHING=1`
(sha1 e27a372b, `.text` padded to 0x3107c) with `tools/replay_check.sh`:
attract 12,000 and gameplay 24,000 frames, all 360 checkpoints identical,
without idle pinning. Neither replay executes these functions, so the
replay shows only that the link leaves the game unchanged; difftest covers
their behaviour. Units the replays execute wait on Colin's decision about
`--pin-idle`.

### 2026-10-16 cloud: four more never-executed units accepted (4,798 asm bytes)

Accepted: f_8c96 (drafted from the disassembly), f_2657c+f_26cb0+f_26e18
(drafted from the disassembly), f_274c0 and f_2ac4c. 13 units, 9,644 asm
bytes in all. `tools/nonmatching_check.py`: 6/6 new functions MATCHED_TRIALS
over 500 complete trials. `make shiftable NONMATCHING=1` (sha1 04c5d8ce)
with `tools/replay_check.sh`: attract 12,000 and gameplay 24,000 frames, all
360 checkpoints identical without idle pinning. Neither replay executes
these functions.

### 2026-10-16 cloud: rank-code unit accepted (1,430 asm bytes)

Accepted: f_238a8+f_238fc (`rankcode_238a8.c`, from the disassembly and the
context in src/rankcode_draw_23e3e.c). 14 units, 11,074 asm bytes in all.
`tools/nonmatching_check.py`: 2/2 MATCHED_TRIALS over 500 complete trials.
`make shiftable NONMATCHING=1` (sha1 987d89ef) with `tools/replay_check.sh`:
attract 12,000 and gameplay 24,000 frames, all 360 checkpoints identical
without idle pinning. Neither replay executes these functions.

### 2026-11-17 phrixus: three settings units and the ROM check accepted (12,480 asm bytes)

Accepted: `settings_a226.c` (f_a226, f_a608, f_acdc, f_ad80, f_af8c),
`settings_b3c0.c` (f_b3c0, f_b892, f_bc02), `settings_be28.c` (f_be28,
f_c21a, f_cac8, f_cf68) and `checksum_30880.c` (f_30880). 18 units, 23,554
asm bytes in all. `tools/nonmatching_check.py`: 13/13 functions pass, eleven
of them under the non-returning rule with their listed inputs. `make
shiftable NONMATCHING=1` (sha1 ed4d3dd3) with `tools/replay_check.sh`:
attract 12,000 and gameplay 24,000 frames, all 360 checkpoints identical
without idle pinning. Neither replay executes these functions.

Five of the functions had failed with "only the original hit the step limit".
That was a miscount in `tools/difftest/sh2emu.py`: a step limit hit inside a
stubbed call was reported one step short, so it read as a return. The
miscount could fail a function but not pass one. Fixed, with a test.

`settings_d394.c` is not accepted and not linked: f_d394 and f_dbe8 get
DIFFERENT on inputs where a stubbed call returns a value the game cannot
produce and the original then writes into its own frame or literal pool.

### 2026-11-17 phrixus: 26 executed units staged, not accepted

`splits_nonmatching_staged.txt` lists the 26 units the replays execute. All
40 functions pass `tools/nonmatching_check.py` (`f_5b80` with a 1,000M step
limit), and the 40-unit build (sha1 2f0c7dc4) passes the pinned replay with
the game frame counter identical to the original's. They are staged because
the pinned replay's missed-frame test changed: it now compares the game's
frame counter instead of looking for frames without idle loops, which also
fires on padding alone. By the old reading the build fails in three attract
frames. Colin decides whether the new reading counts. Only `make mod` links
the staged list. See docs/research/2026-11-17-mod-build.md.

### 2026-11-12 phrixus: first-principles review (0 bytes)

Coverage unchanged at 139,096 / 200,698. Host and release checks: wibo 1.2.0
on macOS and native Windows 11 give identical code for all 204 units tested;
v5.0r31 and v5.0r32 are identical on 212 units and no other release is closer
to the ROM once pool placement is discounted. `tools/shc_probe/triage.py`
classes the 61 drafted unresolved functions by instruction alignment: 22 far
(26,428 bytes), 24 mid, 14 near, 1 registers-only. A scripted enumeration of
source forms took `f_d962` from 118 to 233 of 269 aligned instructions (loop
entered at its test, inlined centre-print helper, `run` on the stack); it is
not exact and earns nothing. See
docs/research/2026-11-12-first-principles-review.md.

### 2026-11-12 phrixus: inlined-return helper in the settings menus (0 bytes)

Coverage unchanged at 139,096 / 200,698. A `#pragma inline` function with a
`return` leaves a label at each expansion, which stops SHC rotating the loop
around it, hoisting into a preheader, unrolling a neighbouring loop and
merging switch arms. With the centred print written that way
(`cprint` in `src/settings_reset_9c0c.c`), `funcscore.py` gives `f_d962`
310/310 (was 25), `f_dbe8` 569/578 (was 38), `f_e074` 402/404 (was 37) and
`f_e412`, `f_e490` exact. None is at its ROM address yet. `make check` and the
full suite pass. `tools/shc_probe/formsearch.py` is the search that led there.
See docs/research/2026-11-12-inline-return-labels.md.

### 2026-11-12 phrixus: f_d394 structure (0 bytes)

Coverage unchanged at 139,096 / 200,698. `f_d394` is at 590 of 590
instructions in number and 248/659 halfwords in place (was 53): pre-increment
tests, an ABS expression on an unsigned call, signed table bytes, `int x`.
One constant tie (1 against the pad mask 8 for `r8`) and the genuine `.rodata`
offset remain. `tools/shc_probe/leversearch.py` added. See the f_d394 section
of docs/research/2026-11-12-inline-return-labels.md.

### 2026-11-12 phrixus: f_c21a readings (0 bytes)

Coverage unchanged at 139,096 / 200,698. `f_c21a` is at 967/1080 halfwords in
place (was 81) with every stack slot matching: the sound test prints `music`
and `effect` (the draft printed the repeat counters), the voice row is four
explicit calls, and 44 bytes of its frame are an unused local. See the f_c21a
section of docs/research/2026-11-12-inline-return-labels.md.

### 2026-11-17 phrixus: mod build (0 bytes)

Coverage unchanged at 139,096 / 200,698. `make mod` links the game from its C
sources by symbol instead of by original offset, so functions can grow and a
mod directory can replace files and add code and variables; it writes a MAME
ROM set. With unedited sources and the code padded into the original's boot
phase, the source-linked image (sha1 0b95c72a) plays both replays identically
to the original without pinning. `make mod-check` repeats that with the
non-matching C under the pinned replay. `mods/example` is a worked example.
`make check`, `make shiftable` and the full suite pass unchanged. See
docs/MODDING.md and docs/research/2026-11-17-mod-build.md.

### 2026-11-17 phrixus: non-matching track complete, 45 units (0 matching bytes)

Colin left two open decisions to this session. Both were answered yes:

- The pinned replay reads a missed frame from the game's frame counter
  `g_6065644`, which all four frame drivers increment once per wait. The
  older zero-idle reading also fired on padding alone.
- A stub may be held to its callee's result range where the callee's code
  proves it (`difftest.py --returns`, `difftest-returns ... (why: ...)` in
  the source). Used twice, in `settings_d394.c`: `f_2beca=0..4` and
  `f_2bf58=0..63`.

Accepted with those: the 26 units the replays execute (31,298 asm bytes, 40
functions) and `settings_d394.c` (4,104 bytes, 5 functions). 45 units,
58,956 asm bytes in all; `splits_nonmatching_staged.txt` is gone.
`tools/nonmatching_check.py`: 77/77 functions pass. `make shiftable
NONMATCHING=1` (sha1 60f22cbe) with `tools/replay_check.sh --pin-idle`:
attract 12,000 and gameplay 24,000 frames, all 360 checkpoints identical,
frame counter identical, no frame missed. The 19 never-executed units
(sha1 bd8ad056) pass the strict replay unpinned. Every compiler-generated
unresolved range now has functionally equivalent C in the shiftable and mod
builds; the boot code, three pool tails and the exempt runtime helpers stay
assembly. Matching coverage is unchanged at 139,096 / 200,698. See
docs/research/2026-11-17-mod-build.md.
