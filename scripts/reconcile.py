"""Compare UTF-8 CSV snapshots using explicit record keys."""
import argparse
import csv
import json
from collections import defaultdict
from decimal import Decimal, InvalidOperation, Inexact, getcontext

getcontext().prec = 100
getcontext().traps[Inexact] = True


def number(value):
    try:
        amount = Decimal(value)
    except InvalidOperation:
        raise ValueError(f"Invalid decimal: {value!r}") from None
    if not amount.is_finite():
        raise ValueError("Amounts must be finite")
    return amount


def read(path, keys, amounts):
    groups = defaultdict(list)
    totals = dict.fromkeys(amounts, Decimal(0))
    blanks = []
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        columns = reader.fieldnames or []
        if not columns or len(set(columns)) != len(columns) or any(not c.strip() for c in columns):
            raise ValueError(f"{path}: missing, blank or repeated headers")
        missing = (set(keys) | set(amounts)) - set(columns)
        if missing:
            raise ValueError(f"{path}: missing columns {sorted(missing)}")
        for index, row in enumerate(reader, 1):
            if None in row or None in row.values():
                raise ValueError(f"{path}: malformed record {index}")
            for column in amounts:
                totals[column] += number(row[column])
            key = tuple(row[c] for c in keys)
            if all(part.strip() for part in key):
                groups[key].append((index, row))
            else:
                blanks.append(index)
    return groups, totals, blanks, columns


def reconcile(left, right, keys, amounts=(), tolerance="0"):
    limit = number(tolerance)
    if limit < 0 or (limit and not amounts):
        raise ValueError("Use a nonnegative tolerance with amount columns")
    if not keys or set(keys) & set(amounts) or len(set(keys)) != len(keys) or len(set(amounts)) != len(amounts):
        raise ValueError("Choose distinct keys and amount columns")
    a, old, blank_a, headers = read(left, keys, amounts)
    b, new, blank_b, other = read(right, keys, amounts)
    if set(headers) != set(other):
        raise ValueError("Header sets differ")
    report = dict(blank_records=[blank_a, blank_b], duplicates=[], left_only=[],
                  right_only=[], changed=[], within_tolerance=[], unchanged=0)
    for key in sorted(a.keys() | b.keys()):
        first, second = a.get(key, []), b.get(key, [])
        identity = dict(zip(keys, key))
        if len(first) > 1 or len(second) > 1:
            report["duplicates"].append(dict(key=identity, left=[i for i,_ in first],
                                              right=[i for i,_ in second]))
            continue
        if not first or not second:
            report["left_only" if first else "right_only"].append(identity)
            continue
        changes = {}
        for column in headers:
            x, y = first[0][1][column], second[0][1][column]
            if x == y:
                continue
            if column in amounts:
                delta = number(y) - number(x)
                if abs(delta) <= limit:
                    if delta:
                        report["within_tolerance"].append(dict(key=identity, column=column, delta=str(delta)))
                    continue
            changes[column] = [x, y]
        if changes:
            report["changed"].append(dict(key=identity, fields=changes))
        else:
            report["unchanged"] += 1
    report["totals"] = {c: dict(left=str(old[c]), right=str(new[c]), delta=str(new[c]-old[c]))
                        for c in amounts}
    report["match"] = not (blank_a or blank_b or report["duplicates"] or report["changed"]
                           or report["left_only"] or report["right_only"])
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left")
    parser.add_argument("right")
    parser.add_argument("--key", action="append", required=True)
    parser.add_argument("--amount", action="append", default=[])
    parser.add_argument("--tolerance", default="0")
    args = parser.parse_args()
    try:
        result = reconcile(args.left, args.right, args.key, args.amount, args.tolerance)
    except (OSError, ValueError, csv.Error, ArithmeticError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
