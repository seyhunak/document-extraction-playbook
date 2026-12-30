"""Check extracted fields three ways, and see which errors each check catches.

  python3 src/example/extract_check.py                    score the invented invoices, offline
  python3 src/example/extract_check.py --list             show the fields a person should look at
  python3 src/example/extract_check.py --data my.json     use your own documents

Needs only Python 3.9 or later. Nothing leaves your computer.
"""
import argparse, datetime, decimal, json, pathlib, re

HERE = pathlib.Path(__file__).parent
KINDS = ["wrong value", "wrong place", "missing", "invented"]
CHECKS = ["found on the page", "rules in code", "second reading"]


def squash(text):
    return re.sub(r"\s+", " ", text).strip()


def on_page(value, text):
    """True if the value is printed in the document as a whole word or number, not inside a longer one."""
    return re.search(r"(?<![\w.,-])" + re.escape(squash(value)) + r"(?![\w-]|[.,]\d)", squash(text)) is not None


def money(value):
    if not re.fullmatch(r"-?\d{1,3}(,\d{3})*(\.\d+)?%?|-?\d+(\.\d+)?%?", value):
        raise ValueError(value)
    return decimal.Decimal(value.replace(",", "").rstrip("%"))


def day(value):
    return datetime.datetime.strptime(value, "%d %b %Y").date()


def iban_ok(value):
    """The checksum that every IBAN carries (ISO 13616, mod 97)."""
    s = value.replace(" ", "").upper()
    return bool(re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]{11,30}", s)) and int("".join(str(int(c, 36)) for c in s[4:] + s[:4])) % 97 == 1


def broken_rules(read, rules):
    """Names of the fields that take part in a broken rule. An empty optional field breaks nothing."""
    bad, cent = set(), decimal.Decimal("0.01")
    bad.update(f for f in rules.get("required", []) if not read.get(f))

    def test(fields, holds):
        if all(read.get(f) for f in fields):
            try:
                ok = holds(*(read[f] for f in fields))
            except (ValueError, decimal.InvalidOperation):
                ok = False
            if not ok:
                bad.update(fields)
    for fields in rules.get("sum", []):       # the last field is the total of the others
        test(fields, lambda *v: abs(sum(map(money, v[:-1])) - money(v[-1])) <= cent)
    for fields in rules.get("percent", []):   # base, rate, result
        test(fields, lambda b, r, x: abs(money(b) * money(r) / 100 - money(x)) <= cent)
    for fields in rules.get("order", []):     # the first date is not after the second
        test(fields, lambda a, b: day(a) <= day(b))
    for field in rules.get("iban", []):
        test([field], iban_ok)
    return bad


def flags(doc, fields, rules):
    """For each check, the fields it would send to a person."""
    read, second = doc["read"], doc.get("second")
    return {CHECKS[0]: {f for f in fields if read.get(f) and not on_page(read[f], doc["text"])},
            CHECKS[1]: broken_rules(read, rules),
            CHECKS[2]: {f for f in fields if (read.get(f) or None) != (second.get(f) or None)} if second else set()}


def kind(read, truth, text):
    if (read or None) == (truth or None):
        return None
    if not read:
        return "missing"
    if not truth:
        return "invented"
    return "wrong place" if on_page(read, text) else "wrong value"


def check(data):
    """A misspelled field name is an error, never a silent pass."""
    fields = data["fields"]
    for name, value in data.get("rules", {}).items():
        if name not in ("required", "sum", "percent", "order", "iban"):
            raise ValueError(f"unknown rule {name!r}")
        used = value if name in ("required", "iban") else [f for group in value for f in group]
        if set(used) - set(fields):
            raise ValueError(f"rule {name!r} uses unknown fields: {sorted(set(used) - set(fields))}")
    if not data["docs"]:
        raise ValueError("there are no documents")
    seen = set()
    for d in data["docs"]:
        if d["id"] in seen:
            raise ValueError(f"document {d['id']} appears twice")
        seen.add(d["id"])
        for part in ("read", "second", "truth"):
            if part in d and set(d[part]) != set(fields):
                raise ValueError(f"document {d['id']}: {part} must have exactly the listed fields, with null for an empty one")


def score(data):
    check(data)
    fields, rules, docs = data["fields"], data.get("rules", {}), data["docs"]
    if any("truth" not in d for d in docs):
        raise ValueError("scoring needs the right answers (truth) for every document. Use --list without them")
    errors, flagged = {}, {c: set() for c in CHECKS}
    for d in docs:
        for f in fields:
            k = kind(d["read"][f], d["truth"][f], d["text"])
            if k:
                errors[d["id"], f] = k
        for c, hit in flags(d, fields, rules).items():
            flagged[c] |= {(d["id"], f) for f in hit}
    flagged["all three"] = set().union(*flagged.values())
    n = len(docs) * len(fields)
    clean = lambda left: len(docs) - len({i for i, _ in left})
    return {"fields": n, "docs": len(docs), "errors": errors, "right_docs": clean(errors),
            "checks": {c: {"caught": len(set(errors) & hit), "good": len(hit - set(errors)), "looked_at": len(hit), "left": sorted(set(errors) - hit),
                           "right_docs": clean(set(errors) - hit), "kinds": {k: sum(v == k and e in hit for e, v in errors.items()) for k in KINDS}}
                       for c, hit in flagged.items()}}


def report(r):
    e, n = len(r["errors"]), r["fields"]
    print(f"{r['docs']} documents, {n} fields\n")
    print(f"Fields right        {n - e} of {n} = {(n - e) / n:.1%}")
    print(f"Documents all right {r['right_docs']} of {r['docs']} = {r['right_docs'] / r['docs']:.1%}\n")
    print(f"{'Check':<19}{'Errors caught':>14}{'Good fields sent':>18}{'Documents all right after review':>34}")
    for c, v in r["checks"].items():
        print(f"{c:<19}{v['caught']:>8} of {e:<2}{v['good']:>18}{v['right_docs']:>28} of {r['docs']}")
    totals = {k: sum(v == k for v in r["errors"].values()) for k in KINDS}
    print(f"\n{'Caught, by kind':<19}" + "".join(f"{k:>14}" for k in KINDS))
    for c, v in r["checks"].items():
        print(f"{c:<19}" + "".join(f"{str(v['kinds'][k]) + ' of ' + str(totals[k]):>14}" for k in KINDS))
    a = r["checks"]["all three"]
    print(f"\nA person looks at {a['looked_at']} of {n} fields ({a['looked_at'] / n:.1%}). {len(a['left'])} errors get past all three checks:")
    for i, f in a["left"]:
        print(f"   {i} {f}: {r['errors'][i, f]}")


def main():
    ap = argparse.ArgumentParser(description="Check extracted fields three ways.")
    ap.add_argument("--data", default=HERE / "invoices.json", help="JSON with fields, rules and docs")
    ap.add_argument("--list", action="store_true", help="show the fields to review; needs no right answers")
    args = ap.parse_args()
    try:
        data = json.loads(pathlib.Path(args.data).read_text(encoding="utf-8"))
        if not args.list:
            return report(score(data))
        check(data)
        for d in data["docs"]:
            hits = flags(d, data["fields"], data.get("rules", {}))
            for f in data["fields"]:
                why = [c for c in CHECKS if f in hits[c]]
                if why:
                    print(f"{d['id']}  {f:<14}{str(d['read'][f]):<34}{', '.join(why)}")
    except (OSError, KeyError, TypeError, AttributeError, ValueError) as e:
        ap.exit(1, f"Cannot check: {e}\n")


if __name__ == "__main__":
    main()
