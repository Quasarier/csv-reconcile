import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from scripts.reconcile import reconcile


class Checks(unittest.TestCase):
    def test_demo(self):
        report = reconcile("examples/shop.csv", "examples/warehouse.csv", ["id"], ["amount"])
        self.assertEqual(report["totals"]["amount"]["delta"], "0")
        self.assertEqual([item["key"]["id"] for item in report["changed"]], ["001", "002"])
        self.assertFalse(report["match"])

    def test_pairs(self):
        cases = [
            ("1,a\n2,b", "2,b\n1,a", "unchanged", 2),
            ("001,a", "1,a", "left_only", [{"id": "001"}]),
            ("1,a", "2,a", "right_only", [{"id": "2"}]),
            (",a", " ,b", "blank_records", [[1], [1]]),
            ("1,a\n1,b", "1,a", "duplicates", [{"key":{"id":"1"}, "left":[1,2], "right":[1]}]),
            ('1,"a,b"', '1,"a,b"', "match", True),
            ('1,"a\nb"', '1,"a\nb"', "match", True),
            ("1,1.00", "1,1.01", "match", True),
            ("1,1.00", "1,1.02", "match", False),
            ("1,0.1\n2,0.2", "1,0.3", "totals", {"v":{"left":"0.3","right":"0.3","delta":"0.0"}}),
            ("1,a\n1,b", "1,b\n1,a", "unchanged", 2),
            ("", "", "match", True),
        ]
        with TemporaryDirectory() as folder:
            paths = [Path(folder)/name for name in ("a.csv","b.csv")]
            for i, (a,b,field,expected) in enumerate(cases):
                with self.subTest(case=i):
                    for path, body in zip(paths, (a,b)):
                        path.write_text("id,v\n"+body, encoding="utf-8-sig")
                    keys = ["id","v"] if i == 10 else ["id"]
                    numeric = 7 <= i <= 9
                    result = reconcile(*paths, keys, ["v"] if numeric else [], "0.01" if numeric else "0")
                    self.assertEqual(result[field], expected)
            for bad in ["id,id\n1,2", "id,v\n1", "id,v\n1,2,3", "id,v\n1,NaN", 'id,v\n1,"2']:
                paths[0].write_text(bad, encoding="utf-8")
                with self.assertRaises((ValueError, __import__("csv").Error)):
                    reconcile(*paths, ["id"], ["v"])
