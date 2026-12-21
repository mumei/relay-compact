import re
import unittest
from pathlib import Path

from relay import decode, encode


class Relay2Test(unittest.TestCase):
    def test_documentation_examples(self):
        ref = Path(__file__).resolve().parents[1] / "references" / "relay-2.md"
        rows = re.findall(r"^[QR]2\|.+$", ref.read_text(encoding="utf-8"), re.M)
        self.assertEqual(len(rows), 5)
        for line in rows:
            with self.subTest(line=line):
                self.assertEqual(encode(decode(line)), line)

    def test_shortening_examples_round_trip_and_reduce_bytes(self):
        ref = Path(__file__).resolve().parents[1] / "references" / "shortening.md"
        rows = re.findall(r"^Q2\|.+$", ref.read_text(encoding="utf-8"), re.M)
        self.assertEqual(len(rows), 6)
        for before, after in zip(rows[::2], rows[1::2]):
            with self.subTest(example=before):
                for line in (before, after):
                    self.assertEqual(encode(decode(line)), line)
                self.assertEqual(before.split("|")[:3], after.split("|")[:3])
                self.assertLess(len(after.encode("utf-8")), len(before.encode("utf-8")))

    def test_multiple_write_targets_and_literal_delimiters(self):
        line = r"Q2|T2|make|A\|B|at:a.md|at:b.md|re:T1|!送信"
        request = decode(line)
        self.assertEqual(request["task"], "A|B")
        self.assertEqual(request["clauses"], ["at:a.md", "at:b.md", "re:T1", "!送信"])
        self.assertEqual(encode(request), line)

    def test_reference_is_only_text(self):
        line = 'Q2|T2|do|Post draft|ok:approval-42 "Post this draft."'
        request = decode(line)
        self.assertEqual(request["clauses"], ['ok:approval-42 "Post this draft."'])
        self.assertNotIn("authorized", request)
        self.assertEqual(encode(request), line)

    def test_human_wait_not_blocked(self):
        self.assertEqual(decode("R2|T2|u|Need user's decision")["status"], "waiting_human")
        self.assertEqual(decode("R2|T2|b|No repository access")["status"], "blocked")
        self.assertNotIn("detail", decode("R2|T2|d"))
        self.assertEqual(decode("R2|T2|d|")["detail"], "")

    def test_reject_invalid_or_legacy_extensions(self):
        bad = (
            "Q2|T2|ask", "Q2|T2|other|Task", "Q2|T2|ask| ",
            "Q2|T2|ask|Task|random:x", "Q2|T2|ask|Task|at:",
            "Q2|T2|make|Task|re:T2", "Q2|T2|make|Task|re:invalid id",
            "Q2|T2|make|Task|re:T0|re:T1", "Q2|T2|do|Task|ok: record",
            "Q2|T2|do|Task|ok:a|ok:b", "Q3|T2|ask|Task",
            "R2|T2|u", "R2|T2|u| ", r"R2|T2|u|\n", "R0|T2|u|Which?",
            "Q1|T2|ask|Task",
        )
        for line in bad:
            with self.subTest(line=line), self.assertRaises(ValueError):
                decode(line)

    def test_old_wire_and_json_unchanged(self):
        old = {"type": "reply", "id": "T42", "status": "blocked", "detail": "No access"}
        self.assertEqual(encode(old), "R0|T42|b|No access")
        self.assertEqual(decode(encode(old)), old)
