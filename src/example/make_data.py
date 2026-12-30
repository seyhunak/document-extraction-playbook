"""Writes invoices.json. Every company, number and error is invented. Run: python3 src/example/make_data.py"""
import datetime, json, pathlib, random

FIELDS = ["supplier", "supplier_vat", "invoice_no", "issue_date", "due_date", "po_number", "currency", "net", "tax_rate", "tax", "total", "iban"]
RULES = {"required": ["supplier", "supplier_vat", "invoice_no", "issue_date", "currency", "net", "tax_rate", "tax", "total", "iban"],
         "percent": [["net", "tax_rate", "tax"]], "sum": [["net", "tax", "total"]], "order": [["issue_date", "due_date"]], "iban": ["iban"]}
NAMES = ["Alderbrook Paper", "Bramley Tools", "Corvane Freight", "Dunmore Glass", "Eastvale Foods", "Fernhill Print", "Garrow Electric", "Hazelmere Cleaning"]
OWN_VAT = "T-100-0001"
# document: field -> what the reading returned. "?" stands for a digit read wrongly, "@name" for another value printed on the page.
FIRST = {2: {"total": "?"}, 5: {"net": "?"}, 8: {"iban": "?"}, 9: {"invoice_no": "?", "issue_date": "@order_date"}, 13: {"tax": "?"},
         15: {"issue_date": "@order_date"}, 17: {"issue_date": "@order_date"}, 20: {"total": "@balance", "po_number": "PO-7741"}, 23: {"supplier_vat": "@own_vat"},
         26: {"supplier_vat": "@own_vat", "due_date": None}, 29: {"iban": "@old_iban"}, 31: {"due_date": "@delivery_date", "po_number": None},
         34: {"po_number": "PO-2210"}, 38: {"due_date": "30 Jun 2026"}}
SECOND = {1: {"po_number": None}, 4: {"supplier_vat": "@own_vat"}, 9: {"invoice_no": "?"}, 11: {"due_date": "@delivery_date"}, 15: {"issue_date": "@order_date"},
          17: {"issue_date": "@order_date"}, 19: {"iban": "?"}, 22: {"invoice_no": "?"}, 23: {"supplier_vat": "@own_vat"}, 27: {"issue_date": "@order_date"},
          30: {"total": "?"}, 34: {"po_number": "PO-2210"}, 36: {"due_date": None}}
NO_PO, NO_DUE = {6, 20, 25, 34}, {12, 33, 38}


def iban(rng):
    body = "TEST" + "".join(rng.choices("0123456789", k=14))
    digits = "".join(str(int(c, 36)) for c in body + "GB00")
    s = f"GB{98 - int(digits) % 97:02}{body}"
    return " ".join(s[i:i + 4] for i in range(0, len(s), 4))


def misread(value):
    """Change the second-to-last digit, as a poor scan would."""
    i = [k for k, c in enumerate(value) if c.isdigit()][-2]
    return value[:i] + str((int(value[i]) + 5) % 10) + value[i + 1:]


def build():
    rng, docs = random.Random(11), []
    show = lambda d: f"{d.day} {d:%b %Y}"
    for i in range(1, 41):
        issue = datetime.date(2026, 3, 1) + datetime.timedelta(days=rng.randrange(60))
        cents, rate = rng.randrange(20, 900) * 1000, rng.choice([5, 20])
        tax, name = cents * rate // 100, rng.choice(NAMES)
        m = lambda c: f"{c / 100:,.2f}"
        t = {"supplier": name + " Ltd", "supplier_vat": f"T-{rng.randrange(200, 999)}-{rng.randrange(1000, 9999)}", "invoice_no": f"{name[0]}{rng.randrange(10000, 99999)}",
             "issue_date": show(issue), "due_date": None if i in NO_DUE else show(issue + datetime.timedelta(days=30)), "po_number": None if i in NO_PO else f"PO-{rng.randrange(1000, 9999)}",
             "currency": rng.choice(["GBP", "EUR"]), "net": m(cents), "tax_rate": f"{rate}%", "tax": m(tax), "total": m(cents + tax), "iban": iban(rng)}
        other = {"order_date": show(issue - datetime.timedelta(days=rng.randrange(8, 20))), "delivery_date": show(issue + datetime.timedelta(days=4)),
                 "balance": m(cents + tax + rng.randrange(5, 60) * 1000), "own_vat": OWN_VAT, "old_iban": iban(rng)}
        lines = [f"{t['supplier']}    VAT no. {t['supplier_vat']}", f"INVOICE {t['invoice_no']}    Date: {t['issue_date']}",
                 f"Bill to: Example Trading Ltd    VAT no. {OWN_VAT}", f"Order date: {other['order_date']}    Delivered: {other['delivery_date']}"]
        lines += [f"Your order: {t['po_number']}"] if t["po_number"] else []
        lines += [f"Net {t['net']}    VAT {t['tax_rate']} {t['tax']}    Total {t['currency']} {t['total']}", f"Account balance including earlier invoices: {other['balance']}"]
        lines += [f"Please pay by {t['due_date']}"] if t["due_date"] else ["Payment on receipt"]
        lines += [f"Pay to: {t['iban']}", f"Our old account {other['old_iban']} is closed."]

        def reading(errors):
            out = dict(t)
            for f, e in errors.get(i, {}).items():
                out[f] = misread(t[f]) if e == "?" else other[e[1:]] if e and e[0] == "@" else e
            return out
        docs.append({"id": f"d{i:02}", "text": "\n".join(lines), "truth": t, "read": reading(FIRST), "second": reading(SECOND)})
    return {"note": "Invented documents. Both readings are simulated: no model produced them.", "fields": FIELDS, "rules": RULES, "docs": docs}


if __name__ == "__main__":
    out = pathlib.Path(__file__).parent / "invoices.json"
    out.write_text(json.dumps(build(), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
