import json
import os
import random
import subprocess
import sys
import unittest
from pathlib import Path

from relay import decode, encode


class RelayTest(unittest.TestCase):
    def test_examples(self):
        for row in Path(__file__).with_name("examples.jsonl").read_text(encoding="utf-8").splitlines():
            m = json.loads(row)
            self.assertEqual(decode(encode(m)), m)

    def test_absent_vs_empty(self):
        cases = [("Q0|T1|試験", "constraints"), ("R0|T1|d", "detail")]
        for wire, key in cases:
            self.assertNotIn(key, decode(wire))
            self.assertEqual(decode(wire + "|")[key], "")

    def test_random_unicode_and_delimiters(self):
        rng = random.Random(42)
        symbols = list("日本語ぺ🍣abc001|\\\r\n\t  ")
        for _ in range(400):
            s = "".join(rng.choices(symbols, k=rng.randrange(150)))
            m = {"type": "request", "id": "A-3:test", "task": "確認" + s, "constraints": s}
            self.assertEqual(decode(encode(m)), m)

    def test_reject_malformed(self):
        for wire in ("Q1|A|x", "R0|A|x", "Q0||x", "Q0|A|x|x|x", "Q0|A| ",
                     "Q0|A|x\\q", "Q0|A|x\\", "Q0|A|x\n", "Q0|A|x\x00",
                     "R0|A|d|\ud800", "Q0|A|" + "x" * 65536):
            with self.subTest(wire=repr(wire[:20])), self.assertRaises(ValueError):
                decode(wire)

    def test_reject_extra_or_null(self):
        for ext in ({"other": "x"}, {"detail": None}):
            with self.assertRaises(ValueError):
                encode({"type": "reply", "id": "A", "status": "done", **ext})

    def test_cli_round_trip_and_bad_utf8(self):
        env = dict(os.environ, PYTHONIOENCODING="ascii")
        def cli(mode, data):
            return subprocess.run([sys.executable, str(Path(__file__).with_name("relay.py")), mode],
                                  input=data, capture_output=True, env=env)
        m = {"type": "request", "id": "A", "task": "試験🍣|改行\n", "constraints": ""}
        encoded = cli("encode", json.dumps(m, ensure_ascii=False).encode())
        self.assertEqual(encoded.returncode, 0, encoded.stderr)
        out = cli("decode", encoded.stdout)
        self.assertEqual(json.loads(out.stdout), m)
        self.assertEqual(cli("decode", b"R0|A|d|\xff").returncode, 2)
        self.assertEqual(cli("encode", b'{"type":"reply","id":"A","id":"B","status":"done"}').returncode, 2)


if __name__ == "__main__":
    unittest.main()
