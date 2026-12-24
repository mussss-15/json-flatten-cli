#!/usr/bin/env python3
"""Flatten and unflatten nested JSON objects into dot-notation keys."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def flatten(obj: Any, sep: str = ".", prefix: str = "") -> dict[str, Any]:
    out: dict[str, Any] = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            key = f"{prefix}{sep}{k}" if prefix else str(k)
            out.update(flatten(v, sep, key))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            key = f"{prefix}{sep}{i}" if prefix else str(i)
            out.update(flatten(v, sep, key))
    else:
        out[prefix] = obj
    return out


def unflatten(flat: dict[str, Any], sep: str = ".") -> dict[str, Any]:
    root: dict[str, Any] = {}
    for compound, value in flat.items():
        parts = compound.split(sep)
        cur = root
        for part in parts[:-1]:
            if part not in cur or not isinstance(cur[part], dict):
                cur[part] = {}
            cur = cur[part]
        cur[parts[-1]] = value
    return root


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Flatten or unflatten JSON objects using dot-notation keys."
    )
    parser.add_argument("file", nargs="?", default="-", help="JSON file path (default: stdin).")
    parser.add_argument("-u", "--unflatten", action="store_true", help="Unflatten dot keys back to nested JSON.")
    parser.add_argument("-s", "--sep", default=".", help="Key separator (default: '.').")
    parser.add_argument("--indent", type=int, default=2, help="JSON output indentation (default: 2).")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    raw = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8")
    data = json.loads(raw)
    if args.unflatten:
        if not isinstance(data, dict):
            print("Error: unflatten requires a JSON object.", file=sys.stderr)
            return 1
        result = unflatten(data, args.sep)
    else:
        result = flatten(data, args.sep)
    print(json.dumps(result, indent=args.indent, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
