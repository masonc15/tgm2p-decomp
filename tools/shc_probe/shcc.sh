#!/bin/bash
# Compile one C file with a given Hitachi SHC version for big-endian SH-2.
# usage: shcc.sh <shc-version-dir> <out.o> <src.c> [extra shc flags...]
# Runs shc.exe under wibo the same way decomp.me does, then converts the
# SYSROF object to ELF with rof2elf.py so sh-elf-objdump/objdiff can read it.
set -euo pipefail
TOOLCHAIN="${TGM2P_TOOLCHAIN:-$([ -d /drive2/tgm2p ] && echo /drive2/tgm2p || echo "$HOME/tgm2p")}"
COMPILERS="${SHC_COMPILERS:-$TOOLCHAIN/compilers}"
HERE="$(cd "$(dirname "$0")" && pwd)"
INLINE_ROOT=""
if [[ "$1" == "--inline-root" ]]; then INLINE_ROOT="$2"; shift 2; fi
VER="$1"; OUT="$(realpath -m "$2")"; SRC="$(realpath "$3")"; shift 3
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
cd "$WORK"
cp -r "$COMPILERS/$VER/bin/." .
# SHC wants DOS line endings and an 8.3-ish name.
sed 's/$/\r/' "$SRC" > src.c
# Unwritten gaps (alignment before literal pools) are 0xFF in the EPROM image;
# rof2elf_fillff.py is rof2elf.py with its gap fill changed from 0x00 to 0xFF.
ROF="$COMPILERS/${ROF2ELF:-rof2elf_fillff.py}"
if grep -Eq '^[[:space:]]*#[[:space:]]*include[[:space:]]+"inline/' "$SRC"; then
	# SHC receives only an interface. asmsh reads the standalone output
	# of the separately pinned leaf compiler at the generated call sites.
	"${PY:-$TOOLCHAIN/venv/bin/python}" -I -B "$HERE/../sh2cc_driver.py" --headers \
		"$SRC" "$HERE/../../src/inline" "$INLINE_ROOT"
	SHC_LIB=. SHC_TMP=. "$COMPILERS/wibo" ./shc.exe src.c \
		-comment=nonest -cpu=sh2 -endian=big -sjis -string=const "$@" -code=asmcode -object=src.src \
		> shc.log 2>&1 || { cat shc.log; exit 1; }
	SHC_LIB=. SHC_TMP=. "$COMPILERS/wibo" ./asmsh.exe src.src -cpu=sh2 -endian=big -object=src.obj \
		> asm.log 2>&1 || { cat asm.log; exit 1; }
	python3 "$HERE/inline_asm/rof2elf_expr.py" "$ROF" src.obj "$OUT" --isa=sh2 > /dev/null
else
	SHC_LIB=. SHC_TMP=. "$COMPILERS/wibo" ./shc.exe src.c \
		-comment=nonest -cpu=sh2 -endian=big -sjis -string=const "$@" -object=src.obj \
		> shc.log 2>&1 || { cat shc.log; exit 1; }
	python3 "$ROF" src.obj "$OUT" --isa=sh2 > /dev/null
fi
