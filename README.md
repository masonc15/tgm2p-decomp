# TGM2+ matching decompilation

I decompiled [*Tetris: The Absolute The Grand Master 2 PLUS*](https://tetris.wiki/Tetris_The_Absolute_The_Grand_Master_2)
into C. **100% of the SH-2 code matches** (200,698 bytes). With the original
data, the build reproduces both program ROMs byte for byte.

TGM2+ (or TAP) is Arika's 2000 update to the second arcade game in its
*Tetris The Grand Master* series. It added [T.A. Death](https://tetris.wiki/Tetris_The_Absolute_The_Grand_Master_2#T.A._Death),
a mode where every piece lands instantly.

So how does it keep getting faster? The time between landing and
[locking into place](src/f_2f68.c#L585-L637) drops
[from 30 frames to 15](src/f_2f68.c#L100-L115).
Even the [pause before a piece starts sliding](src/f_2f68.c#L497-L545)
when you hold left gets shorter.

I wanted to see what I could do with TGM2+ once I had the source.
Now I can change that pause and see how it feels.

## Where to start reading

- [What happens each frame?](src/main_loop.c)
- [Which comes first, rotation or sideways movement?](src/f_2f68.c#L728-L793)
- [When can a piece kick off a wall?](src/f_2f68.c#L402-L492)
- [What counts as a recovery for the RE medal?](src/medal.c#L86-L105)

A name like `f_3c88` means the function starts at ROM offset `0x3c88`.
[splits.txt](splits.txt) maps offsets to source files.
[symbols.txt](symbols.txt) lists external symbols.

## Build and verify

Put your own program ROMs in `roms/`. The build needs their data and
interrupt vectors. Neither file is included.

| File | Expected SHA-1 |
| --- | --- |
| `2b.u21` | `783e8413b11f1fa08d331b09ef4ed63f62b87ead` |
| `1b.u22` | `3f7e81756470c173cc17a7e7dee91437571fd0c3` |

Set up the [toolchain](docs/WORKSPACE.md#toolchain) in `~/tgm2p` or point
`TGM2P_TOOLCHAIN` at it. The [Linux build recipe](tools/ci/Dockerfile)
lists the tools and checksums.

```sh
. tools/env.sh
# Install the parser once per toolchain.
"$PY" -m pip install --no-deps --only-binary=:all: --require-hashes -r tools/sh2cc/requirements.txt
make split check report
make status
```

`make check` [compares the rebuilt program byte by byte](tools/build.py#L576-L586)
and prints `OK` for each ROM in `build/roms/tgm2p/`. `make report` writes
the [objdiff](https://github.com/encounter/objdiff) results to `build/report.json`.

### Try a mod

With the full ROM set in `$TGM2P_TOOLCHAIN/mame/tgm2p/`, run
`make mod MOD=mods/example` to build the [frame counter](mods/example/src/mod_banner.c).
Keep changes in a [mod directory](docs/MODDING.md#a-mod-directory)
so `make check` still passes.

## Why matching was tricky

There's an [`if (0)` in the code for pressing left](src/f_2f68.c#L532-L545).
[Hitachi's SHC v5.0r32](https://github.com/masonc15/tgm2p-decomp/blob/a81c198dd28aa157bcfd0aca01114d49a3496ba4/README.md#evidence-for-the-original-game-compiler)
generates no instructions for it. Take it out, though, and
[the gravity routine moves four bytes](docs/research/2026-12-12-das-match.md)
further along in the ROM.

Then there's [SHC's division helper](docs/research/2026-12-13-runtime-division.md).
Write `a / b` in C and SHC calls the function you're trying to decompile.

I wrote a small SH-2 C compiler called [sh2cc](docs/SH2CC.md) for the
[boot code and exception handlers](docs/research/2026-12-13-boot.md)
and the [compiler runtime](RUNTIME_EXCEPTIONS.md). SHC uses `inline_asm`
to include sh2cc's output for [fixed-point multiplication](docs/research/2026-12-13-fixed.md)
at 49 sites.
