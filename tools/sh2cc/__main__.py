"""Read C from standard input and write GNU SH assembler on success."""

import argparse
import json
import sys

from pycparser.c_parser import ParseError

from .frontend import Mode, Unit
from .target import GPR
from .typesys import Diagnostic


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--reserve", type=int, nargs="*", choices=range(15), default=[])
    ap.add_argument("--clear-xor", action="store_true")
    ap.add_argument("--save-pair", action="store_true")
    ap.add_argument("--regparm", action="store_true", help="arguments in r0..r3, preserve r2..r15")
    ap.add_argument("--shc-inline", action="store_true", help="emit SHC inline functions as JSON")
    ap.add_argument(
        "--unroll", type=int, choices=range(1, 17), default=0, help="inline copy group length"
    )
    ap.add_argument("--table-shifts", action="store_true", help="use suffix tables for variable shifts")
    ap.add_argument(
        "--share-right",
        action="store_true",
        help="share the logical right dispatch across translation units",
    )
    opt = ap.parse_args()
    if opt.share_right and not (opt.regparm and opt.table_shifts):
        ap.error("shared shifts require register arguments and table shifts")
    mode = Mode(
        tuple(GPR[i] for i in opt.reserve),
        opt.clear_xor,
        opt.save_pair,
        opt.regparm,
        opt.unroll,
        opt.table_shifts,
        opt.share_right,
    )
    try:
        unit = Unit(sys.stdin.read(), mode)
        if opt.shc_inline:
            from .inline import expand

            result = json.dumps(expand(unit))
        else:
            result = unit.translate()
    except (ParseError, Diagnostic) as e:
        ap.error(str(e))
    sys.stdout.write(result)


if __name__ == "__main__":
    main()
