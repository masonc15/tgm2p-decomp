# Compiler runtime exceptions

All **1,638 bytes** of the original two exceptions are now verified from C.
**Zero bytes** retain an assembly exception. The [runtime verifier](tools/runtime_proof.py)
checks the original interval hashes, reviewed C source hashes, object contents,
entry points, relocations and linked bytes. The build and frontier both run it.

| ROM interval | Bytes | Source and evidence |
|---|---:|---|
| [0x030d40, 0x03106c) | 812 | [Division and remainder](docs/research/2026-12-13-runtime-division.md) |
| [0x03106c, 0x03127c) | 528 | [Forward copy, left shift and arithmetic right shift](docs/research/2026-12-13-runtime-shifts.md) |
| [0x0312ba, 0x0313e4) | 298 | [Alignment, short remainder and logical right shift](docs/research/2026-12-13-runtime-shifts.md) |

## Original boundaries

The historical regions remain `[0x030d40, 0x03127c)` (1,340 bytes) and
`[0x0312ba, 0x0313e4)` (298 bytes). The intermediate milestone covered
199,060 / 200,698 bytes (99.183848%). Completing both regions brings the
same measure to 200,698 / 200,698 bytes.

The 62-byte string comparison at `0x03127c` is ordinary SHC code. The
linker groups it with the next C object. Its end at `0x0312ba` needs two
bytes of erased-ROM fill to align that object's text to four bytes. This
alignment belongs to the original 298-byte interval. Only those 298 bytes
enter the runtime total from the 360-byte group. Neither the string comparison
nor the memory fill at `0x0313e4` contributes to that total.

## Why a separate compiler was necessary for this build

`symbols.txt` identifies the SHC division, remainder and shift helper addresses. `README.md` identifies the runtime block beginning at ROM `0x30d40`. Disassembly of that routine starts with `tst r0,r0` and uses the dividend in `r1`; the arithmetic helpers use a private register convention, not ordinary C parameters.

The local SHC manual, `refs/shc_manual_1997.txt`, documents ordinary parameter allocation to `R4` through `R7` around lines 2354–2389. Its global-register pragma restricts integer register bindings to R8–R14 at line 3322. The intrinsic list at lines 2631–2840 provides no direct arbitrary-register parameter binding.

The diagnostic `tools/shc_probe/cases/inline_goal/runtime_30d40_probe.c` was compiled with SHC v5.0r32, `-macsave=1 -optimize=1 -speed`. It uses `R4/R5` parameters and emits a relocation to `__divls` at object offset `0x28`: ordinary C division calls the original helper rather than implementing its private ABI. This is evidence of the supported-toolchain obstacle, not a proof about every hypothetical compiler.

[sh2cc](docs/SH2CC.md) implements the private register calling convention.
The source uses C operations. The compiler generates SH-2 instructions from
the typed expressions, without access to the reference program.
