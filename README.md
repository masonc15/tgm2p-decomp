# TGM2+ matching decompilation

I wanted to see what I could do with TGM2+ once I had the source.

For example, when you hold left, how long does the game wait before
it moves the piece again? How does that change as you level up?
Now I can [look up the delay](src/f_2f68.c#L512-L530), change it
and see how it feels.

I went for a 100% match so I'd know I was starting with the arcade
game. The C here matches all 200,698 bytes of SH-2 code in
*Tetris: The Absolute The Grand Master 2 PLUS*. With the original
data, I can rebuild both program ROMs byte for byte.

## What made it tricky

There's an [`if (0)` in the code that handles pressing left](src/f_2f68.c#L532-L541).
Hitachi's SHC v5.0r32 generates no instructions for it. Take it out,
though, and SHC handles the movement delay differently. That
[moves the gravity routine four bytes](docs/research/2026-12-12-das-match.md)
further along in the ROM.

Then I had to decompile [SHC's division helper](docs/research/2026-12-13-runtime-division.md).
If you write `a / b` in C, SHC just calls the function you're trying to
decompile.

I ended up writing a small SH-2 C compiler called [sh2cc](docs/SH2CC.md).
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
