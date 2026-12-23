import argparse
import json
import sys
from decimal import Decimal


def normalize(table):
    if not isinstance(table, list):
        raise ValueError("expected a top-level array")
    if table == [] or table == [[]]:
        return []
    header = table[0]
    if not isinstance(header, list) or not header or not all(isinstance(x, str) for x in header):
        raise ValueError("expected a nonempty string header or a columnless table without rows")
    for index, row in enumerate(table[1:], 1):
        if not isinstance(row, list) or len(row) != len(header):
            raise ValueError(f"row {index}: expected an array with {len(header)} cells")
    return table


def invalid_constant(token):
    raise ValueError(f"not a JSON number: {token}")


def main():
    parser = argparse.ArgumentParser(description="Check a header-first JSON table and emit safe JSON to stdout.")
    parser.parse_args()
    try:
        source = sys.stdin.buffer.read()
        result = normalize(json.loads(source, parse_float=Decimal, parse_constant=invalid_constant))
        sys.stdout.buffer.write(source if result else b"[]\n")
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
