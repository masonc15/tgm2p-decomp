# tgm2p-decomp

This is a C decompilation of [Tetris: The Absolute The Grand Master 2 PLUS](https://tetris.wiki/Tetris_The_Absolute_The_Grand_Master_2) (TGM2+ or TAP), Arika's 2000 arcade Tetris game where T.A. Death drops pieces instantly from the start. I did this to understand the arcade game and build mods and experiments on it.

100% of the SH-2 executable code (200,698 bytes) matches in C, rebuilding both program ROMs byte for byte with original data and vectors. Only the code is matched, so many names are still hex offsets like `f_3c88`. No ROMs are included.

## Why matching was hard

Most files compile with Hitachi SHC v5.0r32. For the parts SHC cannot match alone, including [runtime helpers](RUNTIME_EXCEPTIONS.md) and the other cases in [docs/SH2CC.md](docs/SH2CC.md), I wrote a small SH-2 C compiler called `sh2cc`.

SHC is also quirky. An `if (0)` in [src/f_2f68.c](src/f_2f68.c#L532-L545) emits no instructions, yet removing it changes how SHC compiles held left input and [shifts gravity four bytes later](docs/research/2026-12-12-das-match.md).

## Where to start

[splits.txt](splits.txt) maps ROM ranges to source files. Start with [src/main_loop.c](src/main_loop.c), [wall kicks](src/f_2f68.c#L402-L492), [rotation before movement before gravity](src/f_2f68.c#L728-L793), or the [recovery medal](src/medal.c#L86-L105) (150 blocks cut down to 70 or fewer).

Keep edits separate from matching code with the [mod guide](docs/MODDING.md#a-mod-directory) and [frame counter example](mods/example/README.md).

## Building

Put your own `2b.u21` and `1b.u22` in `roms/`, configure the [toolchain](docs/WORKSPACE.md#toolchain) (`~/tgm2p` or `TGM2P_TOOLCHAIN`), and run from the repo root (`pip` once per toolchain).

```sh
. tools/env.sh
"$PY" -m pip install --no-deps --only-binary=:all: --require-hashes -r tools/sh2cc/requirements.txt
make split check report
make status
```

`make check` compares both rebuilt ROMs and `make report` writes `build/report.json`.
