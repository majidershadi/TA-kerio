"""Offline fixture checks. Splunk search-time evaluation is outside this suite."""

import json
import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROPS = HERE.parent / "TA-kerio" / "default" / "props.conf"
LINES = PROPS.read_text(encoding="utf-8").splitlines()
CASES = [json.loads(row) for row in
         (HERE / "fixtures.jsonl").read_text(encoding="utf-8").splitlines()]
ALIASES = {"kerio_src": "src", "kerio_url": "url", "kerio_http_method": "http_method"}


def load_pattern():
    prefix = "EXTRACT-_kerio_web = "
    pattern, = [line[len(prefix):] for line in LINES if line.startswith(prefix)]
    # Only translate named captures in memory. Keep the Splunk pattern on disk.
    return re.compile(re.sub(r"\(\?<(\w+)>", r"(?P<\1>", pattern))


def model_fields(captures, existing):
    """Model the intended field values for comparison with the fixtures."""
    result = existing.copy()
    if captures:
        for source, target in ALIASES.items():
            result.setdefault(target, captures[source])
        if result.get("user") is None:
            raw = captures["kerio_user_raw"]
            result["user"] = None if raw == "-" else raw
    return result


class ExtractionTests(unittest.TestCase):
    def test_props_contract(self):
        self.assertEqual([s for s in LINES if s.startswith("[")], ["[kerio:syslog]"])
        self.assertEqual([s for s in LINES if s.startswith("FIELDALIAS-")],
                         [f"FIELDALIAS-{key} = {key} ASNEW {value}"
                          for key, value in ALIASES.items()])
        self.assertEqual([s for s in LINES if s.startswith("EVAL-")], [
            'EVAL-user = coalesce(user,if(kerio_user_raw="-",null(),kerio_user_raw))'
        ])

    def test_fixture_coverage(self):
        self.assertCountEqual([row["case"] for row in CASES],
                              ["connect", "zero_status", "post", "missing_bytes",
                               "repeat", "diagnostic"])

    def test_captures_and_modeled_fields(self):
        pattern = load_pattern()
        for row in CASES:
            with self.subTest(case=row["case"]):
                match = pattern.search(row["raw"])
                captured = match.groupdict() if match else None
                self.assertEqual(captured, row["captures"])
                self.assertEqual(model_fields(captured, {}), row["standard"])

    def test_existing_values_in_model(self):
        existing = dict(src="192.0.2.77", user="prior", http_method="HEAD",
                        url="https://prior.example/")
        for row in CASES:
            with self.subTest(case=row["case"]):
                self.assertEqual(model_fields(row["captures"], existing), existing)


if __name__ == "__main__":
    unittest.main()
