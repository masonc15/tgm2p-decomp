# TGM2+ matching decompilation

The C sources match 100% of the 200,698 SH-2 code bytes in
*Tetris: The Absolute The Grand Master 2 PLUS*, including the
[compiler runtime](RUNTIME_EXCEPTIONS.md). The build reproduces both
program ROMs for the Psikyo PS5V2 board byte for byte.

## Build and verify

Set up the [toolchain](docs/WORKSPACE.md#toolchain) and put your copies of
`2b.u21` and `1b.u22` in `roms/`. The build needs both files for the original
vectors and data.

```sh
. tools/env.sh
# Install the parser once per toolchain.
"$PY" -m pip install --no-deps --only-binary=:all: --require-hashes -r tools/sh2cc/requirements.txt
make split check report
make status
```

After editing C, run `make check`. It compares the rebuilt program with
the original and verifies the SHA-1 of each ROM in `build/roms/tgm2p/`.
`make report` writes the objdiff results to `build/report.json`.

## Source map

Start with [the main loop](src/main_loop.c) at `0x009b90`.
[splits.txt](splits.txt) maps ROM offsets to source files.
[symbols.txt](symbols.txt) lists addresses for external symbols.

Hitachi SHC v5.0r32 compiles most of the game. Our [sh2cc](docs/SH2CC.md)
compiler handles startup, exception handlers and runtime helpers. At 49 sites,
SHC uses `inline_asm` to include the code sh2cc generates for
[fixed-point multiplication](docs/research/2026-12-13-fixed.md).

To change gameplay without breaking the match, put your edits in a
[mod directory](docs/MODDING.md#a-mod-directory).

[Earlier compiler experiments and range checks](https://github.com/masonc15/tgm2p-decomp/blob/a81c198dd28aa157bcfd0aca01114d49a3496ba4/README.md#evidence-for-the-original-game-compiler)
