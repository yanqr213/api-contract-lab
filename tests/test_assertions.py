import unittest

from api_contract_lab.assertions import evaluate_assertions
from api_contract_lab.json_path import MISSING, read_path, tokenize
from api_contract_lab.models import AssertionSpec


class AssertionTests(unittest.TestCase):
    def test_tokenize_json_path(self):
        self.assertEqual(tokenize("$.items[0].id"), ["items", 0, "id"])

    def test_read_path_missing(self):
        self.assertIs(read_path({"items": []}, "$.items[0].id"), MISSING)

    def test_json_path_equals_passes(self):
        results = evaluate_assertions(
            [AssertionSpec(type="json_path_equals", path="$.ok", expected=True)],
            {"ok": True},
            '{"ok": true}',
            {},
        )
        self.assertTrue(results[0].passed)

    def test_json_path_type_rejects_bool_as_integer(self):
        results = evaluate_assertions(
            [AssertionSpec(type="json_path_type", path="$.ok", expected="integer")],
            {"ok": True},
            '{"ok": true}',
            {},
        )
        self.assertFalse(results[0].passed)

    def test_header_equals_case_insensitive_input(self):
        results = evaluate_assertions(
            [AssertionSpec(type="header_equals", field="content-type", expected="application/json")],
            {},
            "",
            {"content-type": "application/json"},
        )
        self.assertTrue(results[0].passed)

    def test_body_contains(self):
        results = evaluate_assertions(
            [AssertionSpec(type="body_contains", expected="created")],
            {},
            '{"message": "created"}',
            {},
        )
        self.assertTrue(results[0].passed)


if __name__ == "__main__":
    unittest.main()
