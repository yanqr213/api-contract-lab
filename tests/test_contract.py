import json
import tempfile
import unittest
from pathlib import Path

from api_contract_lab.contract import ContractError, load_contract, parse_contract


class ContractTests(unittest.TestCase):
    def sample(self):
        return {
            "name": "demo",
            "base_url": "http://example.test",
            "headers": {"X-Test": "yes"},
            "timeout": 2,
            "cases": [
                {
                    "name": "health",
                    "request": {"method": "GET", "path": "/health"},
                    "expect_status": 200,
                    "assertions": [{"type": "json_path_equals", "path": "$.ok", "expected": True}],
                }
            ],
        }

    def test_parse_contract(self):
        contract = parse_contract(self.sample())
        self.assertEqual(contract.name, "demo")
        self.assertEqual(contract.base_url, "http://example.test")
        self.assertEqual(contract.cases[0].request.method, "GET")
        self.assertEqual(contract.cases[0].assertions[0].path, "$.ok")

    def test_load_contract_from_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "contract.json"
            path.write_text(json.dumps(self.sample()), encoding="utf-8")
            contract = load_contract(path)
        self.assertEqual(contract.timeout, 2)

    def test_rejects_empty_cases(self):
        raw = self.sample()
        raw["cases"] = []
        with self.assertRaises(ContractError):
            parse_contract(raw)

    def test_rejects_unsupported_method(self):
        raw = self.sample()
        raw["cases"][0]["request"]["method"] = "DELETE"
        with self.assertRaises(ContractError):
            parse_contract(raw)


if __name__ == "__main__":
    unittest.main()
