# Completing the private runtime · 2026-12-13

The last two assembly ranges contributed 826 bytes. With the earlier
[812 bytes](2026-12-13-runtime-division.md), this accounts for all 1,638
bytes in the two original runtime intervals. There are now **200,698 of
200,698 linked C bytes**, no outstanding or exempt assembly and no entries
in the optional nonmatching split list. See the [original boundaries](../../RUNTIME_EXCEPTIONS.md).

## Source and linkage

| ROM offset | Entry or object | Evidence |
|---|---|---|
| `0x3106c` | `_slow_mvn` | R0 count, R1 destination, R2 source. `_quick_mvn` is an alias. |
| `0x310c4` | `_sftl` | Unsigned left shift with signed count |
| `0x31184` | `_sftra` | Arithmetic right shift with signed count |
| `0x3127c` | `f_3127c` | Existing 62-byte SHC string comparison, outside runtime |
| `0x312ba` | Alignment | Two bytes before the naturally aligned second input |
| `0x312bc` | `_modws` | Signed 16-bit remainder with the existing zero-divisor error |
| `0x31344` | `_sftrl` | Unsigned logical right shift with signed count |
| `0x31350` | Shared dispatch | Branch target for the nonnegative arithmetic right shift path |

The first three functions are in [runtime_shift.c](../../src/runtime_shift.c).
[Runtime_right.c](../../src/runtime_right.c) supplies the last two helpers.
Negative counts preserve the input. For counts at least 32 the logical
operations return zero and the arithmetic shift returns the sign mask.
The C guards keep invalid shifts out of the expressions.

[sh2cc 1.3.0](../SH2CC.md) selects a counted loop for general variable
shifts. For eligible return expressions the table option builds chains of
one-bit shifts sharing whole-byte suffixes. When few bits survive, masking
and rotating can save steps. The assembler computes the 32 signed offsets
of each table by subtracting labels. A nonnegative arithmetic right shift
by more than eight can share an unsigned right shift entry. The exported
entry names the register convention of the saved temporary. The compiler
sees no target addresses, expected sizes, ROM contents or instruction
templates. Its pinned manifest has SHA-256
`85e9fc0beee992317e901aede74359c825a462f7b6a1499a1d4a7122bf946115`.

The C copy advances both pointers in order, including when the output
overlaps the input. The compiler unrolls this loop by four with a test
after each transfer. It preserves R2 through R15, including the incoming
source, and the return address. Ordinary SHC variable shift callers
reference `__sftrl`, `__sftra` and `__sftl` in the object relocation table.

The second interval starts **two bytes before** the first helper.
[Runtime_strncmp.c](../../src/runtime_strncmp.c) compiles unchanged with
stock SHC. Its complete object and the complete right-shift object form
one relocatable link group. The linker uses four-byte alignment from the
second object and the board's erased-byte fill. There is no specified gap
length or forced function offset. A direct link of the individual objects
at two other bases agrees with the group on text, symbols and relocations.
Alternative predecessors exercise zero and two bytes of alignment. A
changed predecessor fails the matching proof.

The [verifier](../../tools/runtime_proof.py) checks both original reference
digests, each source digest, complete object text, public entries, exact
relocation lists, the final function bindings and linked bytes. The first
62 bytes of the 360-byte group have their own source and unlinked text
hashes and are excluded from the runtime sum. The second group's 298 bytes
include the alignment. Objdiff independently compares the entire group
against a target rendered from the reference.

## Reproduce the checks

Use the original EPROMs and [build environment](../WORKSPACE.md). The
additional checks below use Clang, GCC 16, a stock GCC 14.2.0 SH cross
compiler from the [boot check](2026-12-13-boot.md), and MAME with the full
ROM set. Set `GCC_SH` to the cross compiler path.

```sh
. tools/env.sh
"$PY" -m pip install --no-deps --only-binary=:all: --require-hashes -r tools/sh2cc/requirements.txt
make split check report
make status
"$PY" tools/frontier.py --check
cmp build/prog.bin build/tgm2p.bin
"$PY" tools/check_runtime.py --cc clang --cc gcc-16 --random 50000
"$PY" tools/check_boot.py "$GCC_SH" --each-bank
"$PY" tools/check_fixed.py --cc clang --cc gcc-16 --gcc-sh "$GCC_SH"
export TGM2P_MAME_ROMS="$TGM2P_TOOLCHAIN/mame/tgm2p"
PREFIX_COMPILE_TESTS=1 PERM_SETUP_TESTS=1 SHIFTABLE_TESTS=1 \
    "$PY" -m unittest discover -s tools -p 'test_*.py' -v
"$PY" tools/cold_replay.py --out "research/cold-$(date +%s)"
make shiftable
make shiftable NONMATCHING=1
tools/replay_check.sh --pin-idle build/shiftable-nm/tgm2p.bin
make mod-check
make mod MOD=mods/example
```

## Results

* All 165 objdiff units completed, with 731 matching functions. The split
  map has 126 whole C units and 39 verified compiler ranges or prefixes.
  The three binary spans remain the vectors, two-byte inter-file gap and
  program data.
* The runtime check executed 490,703 calls with independent host builds
  and a Python oracle. These include 2,650 forward copies and 1,000
  adjacent string comparisons. Copy cases compare the ordered byte reads
  and writes. Runtime execution reached all 721 instruction halfwords.
  The remaining 196 bytes are tables, pools or alignment. All 31
  halfwords of the adjacent comparison were also reached.
* Independent programs exercise 8-, 16- and 32-bit transfers, different
  unroll factors, logical and arithmetic tables, changed guards, two link
  orders, ordinary shift loops and different temporary registers. Negative
  controls reject changed sources, entries, boundaries and relocations.
* The boot check compared 25,296,149 ordered board transactions. The
  [fixed-point check](2026-12-13-fixed.md) ran 1,240,876 input pairs across
  49 live sites. Stock SH GCC also reproduced the complete standalone
  multiply leaf. The compiler-generated handoff to SHC uses a temporary
  include declaration. The maintained source contains no inline instructions.
* The source-linked replay matched all 360 checkpoints over 12,000 attract
  and 24,000 gameplay frames, with no missed frames. One attract frame had
  no idle loop in the padded build. The minimum during gameplay was four.
  The example mod's counter advanced at every 25-frame sample from frame
  100 through 900. Independent overlays of each group member and the
  shared inline header were picked up without clearing cached objects.

| Output | Identity |
|---|---|
| `2b.u21` SHA-1 | `783e8413b11f1fa08d331b09ef4ed63f62b87ead` |
| `1b.u22` SHA-1 | `3f7e81756470c173cc17a7e7dee91437571fd0c3` |
| Joined program SHA-256 | `d194be16dc778cdc21fe3507b3e6253f69696a08e7d4d9bf031bbe69b45896c7` |
