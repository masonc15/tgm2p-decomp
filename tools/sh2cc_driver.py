"""Hermetic front end to the pinned freestanding C compiler.

The subprocess consumes C on stdin. Its working directory contains only the
verified compiler and parser modules. It receives no reference file, symbol
map, source path, expected size or origin. For separate objects GNU as
consumes its stdout directly. In header mode SHC's assembler reads each
generated leaf from its own include file.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
from importlib.util import find_spec
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMPILER = HERE / "sh2cc"
parser = find_spec("pycparser")
if parser is None or parser.origin is None:
    raise SystemExit("install the pinned C parser from tools/sh2cc/requirements.txt")
PARSER = Path(parser.origin).resolve().parent
VERSION = "1.3.0"
PIN_SHA256 = "85e9fc0beee992317e901aede74359c825a462f7b6a1499a1d4a7122bf946115"


def stage(name, directory, pins, scratch):
    expected = pins[name]
    sources = {p.name: p for p in directory.glob("*.py")}
    if set(sources) != set(expected) or not sources:
        raise ValueError(f"{name} compiler input list changed")
    dest = scratch / name
    dest.mkdir()
    for n, path in sorted(sources.items()):
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != expected[n]:
            raise ValueError(f"{path} differs from the compiler pin")
        (dest / n).write_bytes(data)


def compile_c(source, obj, flags):
    manifest = (COMPILER / "pin.json").read_bytes()
    if hashlib.sha256(manifest).hexdigest() != PIN_SHA256:
        raise ValueError("wrong freestanding compiler manifest")
    pins = json.loads(manifest)
    if pins["version"] != VERSION or flags[:1] != [f"--sh2cc={VERSION}"]:
        raise ValueError("inconsistent freestanding compiler version")
    # Remove the project file header before starting the freestanding tool.
    first, sep, body = source.partition(b"\n")
    if sep and first.startswith(b"/* rom:") and first.rstrip().endswith(b"*/"):
        source = b"\n" + body
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        stage("sh2cc", COMPILER, pins, work)
        stage("pycparser", PARSER, pins, work)
        launch = (
            'import runpy, sys; sys.path.insert(0, "."); runpy.run_module("sh2cc", run_name="__main__")'
        )
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-S", "-c", launch, *flags[1:]],
            cwd=work,
            env={"LC_ALL": "C"},
            input=source,
            stdout=subprocess.PIPE,
            check=True,
        )
        if obj is None:
            return result.stdout
        subprocess.run(
            ["sh-elf-as", "--isa=sh2", "--big", "--fatal-warnings", "-o", str(obj.resolve()), "-"],
            input=result.stdout,
            cwd=work,
            check=True,
        )


def headers(src, include, work, overlay=None):
    """Compile included headers before SHC sees the caller, without changing it."""
    sources = re.findall(
        rb'^[ \t]*#[ \t]*include[ \t]+"inline/([a-zA-Z0-9_]+\.h)"[ \t]*\r?$',
        src.read_bytes(),
        re.MULTILINE,
    )
    if not sources:
        raise ValueError("no C inline header")
    out = work / "inline"
    out.mkdir()
    serial = 0
    for header in sorted(set(sources)):
        filename = header.decode("ascii")
        path = include / filename
        if overlay is not None and (overlay / filename).is_file():
            path = overlay / filename
        source = path.read_bytes()
        result = compile_c(source, None, [f"--sh2cc={VERSION}", "--shc-inline"])
        with (out / filename).open("x", encoding="ascii", newline="\r\n") as f:
            for name, prototype, body in json.loads(result):
                file = f"cc{serial:05d}.src"
                serial += 1
                with (work / file).open("x", encoding="ascii", newline="\r\n") as asm:
                    asm.write(body)
                f.write(f"#pragma inline_asm({name})\n{prototype}\n{{\n")
                f.write(f'\t.INCLUDE "{file}"\n}}\n')


if __name__ == "__main__":
    if sys.argv[1] == "--headers":
        overlay = Path(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] else None
        headers(Path(sys.argv[2]), Path(sys.argv[3]), Path.cwd(), overlay)
    else:
        compile_c(Path(sys.argv[1]).read_bytes(), Path(sys.argv[2]), sys.argv[3:])
