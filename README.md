# TGM2+ matching decompilation

We wanted to play TGM2+ natively on a Mac without MAME and keep it as
close to the arcade game as possible. If a piece locks a frame early,
did we mess something up or does the arcade game do that too?

We wanted a way to check. The C here matches 100% of the 200,698 SH-2
code bytes in *Tetris: The Absolute The Grand Master 2 PLUS*. With the
original data, we can rebuild both program ROMs byte for byte. We got
the Mac port working too. That's a separate project.

## What made it tricky

There's an [`if (0)` in the code that handles pressing left](src/f_2f68.c#L532-L541).
Hitachi's SHC v5.0r32 generates no instructions for it. Take it out,
though, and SHC handles the movement delay differently. That
[moves the gravity routine four bytes](docs/research/2026-12-12-das-match.md)
further along in the ROM.

Then we had to decompile [SHC's division helper](docs/research/2026-12-13-runtime-division.md).
If you write `a / b` in C, SHC just calls the function you're trying to
decompile.

We ended up writing a small SH-2 C compiler called [sh2cc](docs/SH2CC.md).
It handles boot code, exception handlers and the [compiler runtime](RUNTIME_EXCEPTIONS.md).
SHC also uses `inline_asm` to include sh2cc's output for
[fixed-point multiplication](docs/research/2026-12-13-fixed.md) at 49 sites.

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

After a change, `make check` verifies both ROMs in `build/roms/tgm2p/`.
`make report` writes the objdiff results to `build/report.json`.

## Source map

Start with [the main loop](src/main_loop.c) at `0x009b90`.
[splits.txt](splits.txt) maps ROM offsets to source files.
[symbols.txt](symbols.txt) lists addresses for external symbols.

To change gameplay without breaking the match, put your edits in a
[mod directory](docs/MODDING.md#a-mod-directory).

[Earlier compiler experiments and range checks](https://github.com/masonc15/tgm2p-decomp/blob/a81c198dd28aa157bcfd0aca01114d49a3496ba4/README.md#evidence-for-the-original-game-compiler)
