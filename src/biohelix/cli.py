"""Command line. --verify runs the battery. Reports always carry the disclaimer."""

from __future__ import annotations

import argparse
import json
import sys

from .constants import DISCLAIMER, VERSION
from .kernel import interpret_fasta, interpret_variant
from .verify import run


def _build() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="biohelix", description=DISCLAIMER)
    parser.add_argument("--verify", action="store_true", help="run the locked battery and exit")
    parser.add_argument("--fasta", help="FASTA path, strand mode, partner defaults to the complement")
    parser.add_argument("--variant", help="ref/alt, allele mode, for example A/G")
    parser.add_argument("--partner", help="aligned partner sequence; default for FASTA is the complement")
    parser.add_argument("--scale", default="base", choices=("base", "codon", "gene", "genome"))
    parser.add_argument("--background", type=float, default=0.0, help="host background in SD; allele mode only")
    parser.add_argument("--environment", type=float, default=0.0, help="gradient G in [0, 1]; 1 withholds amplify")
    parser.add_argument("--context", type=float, default=0.0, help="sequence context credit")
    parser.add_argument("--reg", type=float, default=0.0, help="given regulatory credit")
    parser.add_argument("--splice", type=float, default=None, help="given splice-stage residual")
    parser.add_argument("--r", type=float, default=None, help="given residual magnitude for one allele")
    parser.add_argument("--annotation", default=None, help="host note; clinical labels are refused")
    return parser


def _read(path: str) -> str:
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def main(argv: list[str] | None = None) -> int:
    args = _build().parse_args(argv)
    if args.verify:
        results = run()
        failed = 0
        for item in results:
            mark = "pass" if item.passed else "FAIL"
            print(f"[{mark}] {item.name}" + ("" if item.passed else f" — {item.detail}"))
            failed += 0 if item.passed else 1
        print(f"{len(results) - failed} passed, {failed} failed  (biohelix {VERSION})")
        return 1 if failed else 0
    if args.variant:
        if "/" not in args.variant:
            print("variant must look like A/G", file=sys.stderr)
            return 2
        ref, alt = args.variant.split("/", 1)
        report = interpret_variant(
            ref,
            alt,
            R=args.r,
            scale=args.scale,
            background_z=args.background,
            environment_g=args.environment,
            context_credit=args.context,
            reg_credit=args.reg,
            splice_delta=args.splice,
            host_annotation=args.annotation,
        )
        print(json.dumps(report.to_dict(), indent=2))
        return 0
    if args.fasta:
        text = sys.stdin.read() if args.fasta == "-" else _read(args.fasta)
        kwargs = dict(
            scale=args.scale,
            background_z=args.background,
            environment_g=args.environment,
            context_credit=args.context,
            reg_credit=args.reg,
            splice_delta=args.splice,
        )
        if args.partner is not None:
            kwargs["partner"] = args.partner
        reports = interpret_fasta(text, **kwargs)
        print(json.dumps([item.to_dict() for item in reports], indent=2))
        return 0
    if argv is None and len(sys.argv) == 1:
        _build().print_help()
        print("\n" + DISCLAIMER, file=sys.stderr)
        return 2
    _build().print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
