"""Run from the repo root: python3 -m unittest discover -s src/example"""
import copy, json, pathlib, subprocess, sys, tempfile, unittest
import extract_check as x, make_data

HERE = pathlib.Path(__file__).parent
DATA = json.loads((HERE / "invoices.json").read_text(encoding="utf-8"))
GOOD = {"net": "1,000.00", "tax_rate": "20%", "tax": "200.00", "total": "1,200.00", "issue_date": "1 Mar 2026", "due_date": "31 Mar 2026"}
RULES = {"required": ["net", "total"], "sum": [["net", "tax", "total"]], "percent": [["net", "tax_rate", "tax"]], "order": [["issue_date", "due_date"]]}


class OnPage(unittest.TestCase):
    def test_whole_values_only(self):
        for value, text, want in [("240.00", "Total 1,240.00", False), ("1,240.00", "Total 1,240.00", True), ("1,240", "Total 1,240.00", False), ("PO-77", "PO-771", False),
                                  ("1,240.00", "Total 1,240.00.", True), ("1 Mar 2026", "11 Mar 2026", False), ("GB37 TEST 29", "to: GB37  TEST\n29 now", True), ("5%", "VAT 25% 1", False)]:
            self.assertEqual(x.on_page(value, text), want, (value, text))


class Rules(unittest.TestCase):
    def test_a_good_document_breaks_nothing(self):
        self.assertEqual(x.broken_rules(GOOD, RULES), set())

    def test_sums_flag_every_field_involved(self):
        self.assertEqual(x.broken_rules({**GOOD, "total": "1,250.00"}, RULES), {"net", "tax", "total"})
        self.assertEqual(x.broken_rules({**GOOD, "tax_rate": "5%"}, RULES), {"net", "tax_rate", "tax"})

    def test_dates_and_empty_fields(self):
        self.assertEqual(x.broken_rules({**GOOD, "due_date": "1 Feb 2026"}, RULES), {"issue_date", "due_date"})
        self.assertEqual(x.broken_rules({**GOOD, "due_date": None}, RULES), set())
        self.assertEqual(x.broken_rules({**GOOD, "net": None}, RULES), {"net"})

    def test_a_value_that_cannot_be_read_is_flagged(self):
        for field, value in (("total", "12OO.00"), ("total", "1,2000.00"), ("due_date", "31 Feb 2026")):
            self.assertIn(field, x.broken_rules({**GOOD, field: value}, RULES))

    def test_iban_checksum(self):
        self.assertTrue(x.iban_ok("GB82 WEST 1234 5698 7654 32"))  # the standard published example
        self.assertFalse(x.iban_ok("GB82 WEST 1234 5698 7654 23"))
        self.assertFalse(x.iban_ok("not an iban"))


class Kinds(unittest.TestCase):
    def test_four_kinds_of_error(self):
        text = "Date 1 Mar 2026, ordered 2 Feb 2026"
        for read, truth, want in [("1 Mar 2026", "1 Mar 2026", None), (None, None, None), ("", None, None), ("2 Feb 2026", "1 Mar 2026", "wrong place"),
                                  ("7 Mar 2026", "1 Mar 2026", "wrong value"), (None, "1 Mar 2026", "missing"), ("1 Mar 2026", None, "invented")]:
            self.assertEqual(x.kind(read, truth, text), want)


class Scoring(unittest.TestCase):
    def test_perfect_reading(self):
        d = copy.deepcopy(DATA)
        for doc in d["docs"]:
            doc["read"] = doc["second"] = doc["truth"]
        r = x.score(d)
        self.assertEqual((r["right_docs"], len(r["errors"]), r["checks"]["all three"]["looked_at"]), (40, 0, 0))

    def test_without_a_second_reading(self):
        d = copy.deepcopy(DATA)
        for doc in d["docs"]:
            del doc["second"]
        r = x.score(d)["checks"]
        self.assertEqual((r["second reading"]["looked_at"], r["found on the page"]["caught"]), (0, 8))

    def test_bad_input_is_an_error(self):
        def change(f):
            d = copy.deepcopy(DATA); f(d); return d
        for bad in (change(lambda d: d["docs"][0]["read"].pop("net")), change(lambda d: d["rules"].update(sum=[["net", "taxx", "total"]])), change(lambda d: d["rules"].update(sums=[])),
                    change(lambda d: d["docs"].append(d["docs"][0])), change(lambda d: d["docs"][0].pop("truth")), change(lambda d: d.update(docs=[]))):
            with self.assertRaises(ValueError):
                x.score(bad)


class Example(unittest.TestCase):
    def test_data_is_what_make_data_writes(self):
        self.assertEqual(DATA, make_data.build())

    def test_the_numbers_in_the_playbook(self):
        r = x.score(DATA)
        self.assertEqual((r["fields"], len(r["errors"]), r["right_docs"]), (480, 18, 26))
        self.assertEqual([(v["caught"], v["good"], v["right_docs"]) for v in r["checks"].values()], [(8, 0, 32), (5, 10, 30), (13, 8, 35), (15, 18, 37)])
        self.assertEqual(r["checks"]["all three"]["left"], [("d15", "issue_date"), ("d17", "issue_date"), ("d23", "supplier_vat")])


class Commands(unittest.TestCase):
    def run_script(self, *args):
        return subprocess.run([sys.executable, str(HERE / "extract_check.py"), *map(str, args)], capture_output=True, text=True)

    def test_report(self):
        self.assertIn("26 of 40 = 65.0%", self.run_script().stdout)

    def test_list_works_without_the_right_answers(self):
        d = copy.deepcopy(DATA)
        for doc in d["docs"]:
            del doc["truth"]
        with tempfile.TemporaryDirectory() as t:
            f = pathlib.Path(t) / "my.json"; f.write_text(json.dumps(d), encoding="utf-8")
            self.assertEqual(len(self.run_script("--list", "--data", f).stdout.splitlines()), 33)
            r = self.run_script("--data", f)
            self.assertEqual((r.returncode, "Traceback" in r.stderr), (1, False))


if __name__ == "__main__":
    unittest.main()
