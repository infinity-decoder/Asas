"""The asas-idn command."""

import argparse
import dataclasses
import json
import sys

from .names import Change, InvalidName, Result, check, compare


def main(argv: list[str] | None = None) -> int:
    """Run the command. Return 0 if every name is accepted, otherwise 1."""
    parser = argparse.ArgumentParser(
        prog="asas-idn", description="Check, encode and compare Urdu domain names."
    )
    commands = parser.add_subparsers(dest="command", required=True)

    check_parser = commands.add_parser("check", help="encode names or explain why not")
    check_parser.add_argument("names", nargs="+", metavar="NAME")
    check_parser.add_argument("--json", action="store_true", help="print JSON")

    compare_parser = commands.add_parser(
        "compare", help='print "same", "confusable" or "different"'
    )
    compare_parser.add_argument("first", metavar="NAME")
    compare_parser.add_argument("second", metavar="NAME")

    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")

    if args.command == "compare":
        try:
            print(compare(args.first, args.second))
        except InvalidName as error:
            print(_describe(error.result))
            return 1
        return 0

    results = [check(name) for name in args.names]
    if args.json:
        rows = [{"ok": result.ok, **dataclasses.asdict(result)} for result in results]
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        print("\n".join(map(_describe, results)))
    return 0 if all(result.ok for result in results) else 1


def _describe(result: Result) -> str:
    if result.ok:
        lines = [result.name, f"  encoded: {result.ascii}"]
        lines += [f"  {_describe_change(change)}" for change in result.changes]
    else:
        lines = [result.given]
        lines += [f"  rejected: {problem.message}" for problem in result.problems]
    return "\n".join(lines)


def _describe_change(change: Change) -> str:
    before = _with_code_point(change.before)
    if not change.after:
        return f"{change.reason}: {before} was left out"
    return f"{change.reason}: {before} became {_with_code_point(change.after)}"


def _with_code_point(text: str) -> str:
    return f"{text} U+{ord(text):04X}" if len(text) == 1 else text


if __name__ == "__main__":
    sys.exit(main())
