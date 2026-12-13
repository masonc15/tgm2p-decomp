"""Hermetic front end to the pinned freestanding C compiler.

The subprocess consumes C on stdin. Its working directory contains only the
verified compiler and parser modules. It receives no reference file, symbol
map, source path, expected size or origin. GNU as consumes its stdout directly.
"""

from __future__ import annotations

import hashlib
import json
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
VERSION = "1.0.0"
PIN_SHA256 = "12cb04773816bdc6f49ded26d59ca9b575d7e9c8df2ec4405c02c9cb1785c6b0"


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
        subprocess.run(
            ["sh-elf-as", "--isa=sh2", "--big", "-o", str(obj.resolve()), "-"],
            input=result.stdout,
            cwd=work,
            check=True,
        )


if __name__ == "__main__":
    compile_c(Path(sys.argv[1]).read_bytes(), Path(sys.argv[2]), sys.argv[3:])
