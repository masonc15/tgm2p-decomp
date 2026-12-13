"""Independent checks on the two original compiler-runtime exceptions.

A split can leave its bytes in assembly or use a reviewed whole translation
unit. This verifier has no code generation path. It checks the original
intervals, the source identity, the compiler's complete unlinked object and
the actual linked bytes and function bindings.
"""

import hashlib
from dataclasses import dataclass
from pathlib import Path

from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection

ROOT = Path(__file__).resolve().parents[1]
REGIONS = (
    (0x30D40, 0x3127C, "60c5f52e4d896b9858728464e8e810e0d8afe679c0f8b4723558a524b203e0c7"),
    (0x312BA, 0x313E4, "b9e18f944f4faa374d8b9725104fbfa0f6bf487bd1475cb86b83e4e4880caf44"),
)
TOTAL = 1638
RAM_DELTA = 0x06000000 - 0x780


@dataclass(frozen=True)
class Proof:
    start: int
    end: int
    source: str
    source_sha256: str
    text_sha256: str
    entries: tuple
    relocations: tuple
    preceding: tuple = ()

    @property
    def size(self):
        return self.end - self.start

    @property
    def runtime_start(self):
        return self.start + (self.preceding[1] if self.preceding else 0)

    @property
    def runtime_size(self):
        return self.end - self.runtime_start


UNITS = (
    Proof(
        0x30D40,
        0x3106C,
        "src/runtime_division.c",
        "eff7dfd5c14003be7f755c5e8b4fc16573f91219c322985d3a81d19d730a794d",
        "12f3ceb97db67a90a64065e19c4e08efa2864877d85230325762e13f97237bc9",
        ((0, "__divls"), (0xB4, "__divlu"), (0x15C, "__divws"), (0x1AC, "__modls"), (0x274, "__modlu")),
        tuple((i, "_g_60b19b0", 0) for i in (0xAC, 0x154, 0x1A4, 0x26C, 0x324)),
    ),
    Proof(
        0x3106C,
        0x3127C,
        "src/runtime_shift.c",
        "29fceffa40c0046ff2572857fbc8b4b37236a0d83c4e02549117595377ceda9d",
        "5b8c27b6ba13b6a58e3fc88ce00f0fe523fc2b1f170ccb4182799c7abf220d76",
        ((0, "__slow_mvn"), (0x58, "__sftl"), (0x118, "__sftra")),
        (
            (0x74, ".text", 0),
            (0x78, ".text", 0),
            (0x148, ".text", 0),
            (0x14C, ".text", 0),
            (0x150, "__sh2cc_lshr32_r2", 0),
        ),
    ),
    Proof(
        0x3127C,
        0x313E4,
        "src/runtime_right.c",
        "279caf9c5b941a1d9605adebc35fac4bbff8b2fdd8ff494189c860d31162daf2",
        "317c9eecc566997c06d53b110a9b079380cf9cee1bd0b1acd9641c808e3c7342",
        ((0, "_f_3127c"), (0x40, "__modws"), (0xC8, "__sftrl"), (0xD4, "__sh2cc_lshr32_r2")),
        ((0xA0, "_g_60b19b0", 0), (0xE4, ".text", 0), (0xE8, ".text", 0)),
        (
            "src/runtime_strncmp.c",
            62,
            "402ae3ce4247c8e9a9d4b34b583dab330b3ecb701e5c3adea68efcb5a49723e6",
            "b83289afdbf398f8883cc0ad5197cb379508c2aab1ecae68f8046fe515501268",
        ),
    ),
)


def check(condition, msg):
    if not condition:
        raise ValueError("runtime verification failed: " + msg)


def partition(segments, reference):
    """Prove that every byte of each original interval is accounted for."""
    registered = {(u.start, u.end, "c", u.source): u for u in UNITS}
    found = []
    left = 0
    for start, end, digest in REGIONS:
        check(
            hashlib.sha256(reference[start:end]).hexdigest() == digest, f"reference drift at {start:#x}"
        )
        cursor = start
        for a, b, kind, path in segments:
            if a >= end or b <= start:
                continue
            if kind == "asm":
                check(a == cursor and a < b <= end, f"assembly boundary at {a:#x}")
                left += b - a
            else:
                unit = registered.get((a, b, kind, path))
                check(unit is not None, f"unverified {kind} split at {a:#x}")
                # The preceding string routine has its own source and text
                # hashes. Its bytes are outside both runtime intervals.
                check(unit.runtime_start == cursor and cursor < b <= end, f"boundary at {a:#x}")
                found.append(unit)
            cursor = b
        check(cursor == end, f"uncovered runtime bytes at {cursor:#x}")
    check(tuple(found) == UNITS, "missing verified source range")
    check(left + sum(u.runtime_size for u in found) == TOTAL, "original extent changed")
    return left


def verify_object(unit, path):
    with path.open("rb") as f:
        obj = ELFFile(f)
        check(
            obj["e_machine"] == "EM_SH" and obj["e_type"] == "ET_REL" and not obj.little_endian,
            "expected big-endian SH relocatable",
        )
        text = obj.get_section_by_name(".text")
        index = obj.get_section_index(".text")
        allocated = [s.name for s in obj.iter_sections() if s["sh_flags"] & 2 and s.data_size]
        check(allocated == [".text"] and text["sh_flags"] == 6, "unexpected allocated section")
        check(
            len(text.data()) == unit.size
            and hashlib.sha256(text.data()).hexdigest() == unit.text_sha256,
            "object text differs",
        )
        if unit.preceding:
            _, length, _, digest = unit.preceding
            check(hashlib.sha256(text.data()[:length]).hexdigest() == digest, "preceding C text differs")
        syms = obj.get_section_by_name(".symtab")
        entries = sorted(
            (s["st_value"], s.name)
            for s in syms.iter_symbols()
            if s["st_shndx"] == index
            and s["st_info"]["type"] == "STT_FUNC"
            and s["st_info"]["bind"] == "STB_GLOBAL"
        )
        check(tuple(entries) == unit.entries, "function layout differs")
        actual = []
        for sec in obj.iter_sections():
            if not isinstance(sec, RelocationSection):
                continue
            check(sec["sh_info"] == index and sec.is_RELA(), "unexpected relocation section")
            for rel in sec.iter_relocations():
                check(rel["r_info_type"] == 1, "expected R_SH_DIR32")
                symbol = obj.get_section(sec["sh_link"]).get_symbol(rel["r_info_sym"])
                name = symbol.name
                if symbol["st_info"]["type"] == "STT_SECTION":
                    check(
                        symbol["st_shndx"] == index and symbol["st_value"] == 0,
                        "unexpected section base",
                    )
                    name = ".text"
                else:
                    check(
                        symbol["st_shndx"] == "SHN_UNDEF"
                        and symbol["st_info"]["bind"] == "STB_GLOBAL"
                        and name
                        and name != ".text",
                        "expected an external symbol",
                    )
                actual.append((rel["r_offset"], name, rel["r_addend"]))
        check(tuple(sorted(actual)) == unit.relocations, "relocation set differs")


def verify(segments, reference, root=ROOT):
    left = partition(segments, reference)
    build = root / "build"
    image = (build / "tgm2p.bin").read_bytes()
    with (build / "tgm2p.elf").open("rb") as f:
        elf = ELFFile(f)
        text = elf.get_section_index(".text")
        entries = {
            (s["st_value"], s.name)
            for s in elf.get_section_by_name(".symtab").iter_symbols()
            if s["st_shndx"] == text
            and s["st_info"]["type"] == "STT_FUNC"
            and s["st_info"]["bind"] == "STB_GLOBAL"
        }
    for unit in UNITS:
        src = root / unit.source
        check(
            hashlib.sha256(src.read_bytes()).hexdigest() == unit.source_sha256,
            f"unreviewed source for {unit.source}",
        )
        if unit.preceding:
            path, _, digest, _ = unit.preceding
            check(
                hashlib.sha256((root / path).read_bytes()).hexdigest() == digest,
                f"unreviewed preceding source for {unit.source}",
            )
            check(
                image[unit.start : unit.runtime_start] == reference[unit.start : unit.runtime_start],
                "preceding code differs after linking",
            )
        verify_object(unit, build / "obj" / (src.stem + ".o"))
        for offset, name in unit.entries:
            check((unit.start + RAM_DELTA + offset, name) in entries, f"wrong linked entry {name}")
    for start, end, _ in REGIONS:
        check(reference[start:end] == image[start:end], f"linked bytes differ at {start:#x}")
    return TOTAL - left
