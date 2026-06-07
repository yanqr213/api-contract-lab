import threading
import unittest
from http.server import ThreadingHTTPServer

from api_contract_lab.contract import parse_contract
from api_contract_lab.runner import build_url, run_contract
from api_contract_lab.sample_server import SampleHandler


class RunnerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), SampleHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def test_build_url(self):
        self.assertEqual(build_url("http://example.test/api", "/health"), "http://example.test/api/health")

    def test_run_contract_get_and_post(self):
        contract = parse_contract(
            {
                "name": "local",
                "base_url": self.base_url,
                "cases": [
                    {
                        "name": "health",
                        "request": {"method": "GET", "path": "/health"},
                        "expect_status": 200,
                        "assertions": [{"type": "json_path_equals", "path": "$.ok", "expected": True}],
                    },
                    {
                        "name": "echo",
                        "request": {"method": "POST", "path": "/echo", "body": {"hello": "world"}},
                        "expect_status": 201,
                        "assertions": [{"type": "json_path_equals", "path": "$.received.hello", "expected": "world"}],
                    },
                ],
            }
        )
        result = run_contract(contract)
        self.assertTrue(result.ok)
        self.assertEqual(result.total, 2)
        self.assertEqual(result.passed, 2)

    def test_fail_fast_stops_after_first_failure(self):
        contract = parse_contract(
            {
                "name": "local",
                "base_url": self.base_url,
                "cases": [
                    {
                        "name": "bad",
                        "request": {"method": "GET", "path": "/health"},
                        "expect_status": 500,
                    },
                    {
                        "name": "good",
                        "request": {"method": "GET", "path": "/health"},
                        "expect_status": 200,
                    },
                ],
            }
        )
        result = run_contract(contract, fail_fast=True)
        self.assertFalse(result.ok)
        self.assertEqual(result.total, 1)


if __name__ == "__main__":
    unittest.main()
