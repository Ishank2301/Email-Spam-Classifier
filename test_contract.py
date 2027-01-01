"""Check identical input contracts on both SQLite deployments."""
import importlib.util
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent


class ContractTests(unittest.TestCase):
    def test_services(self):
        with tempfile.TemporaryDirectory() as tmp:
            from unittest.mock import patch
            out = Path(tmp) / "release"
            subprocess.run([sys.executable, "prepare_release.py", str(out)], cwd=ROOT, check=True)
            with patch.dict(os.environ, APP_DB=str(Path(tmp) / "test.db")):
                for path in (ROOT / "service.py", out / "main.py"):
                    with self.subTest(target=path.name):
                        spec = importlib.util.spec_from_file_location("contract", path)
                        module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(module)
                        with TestClient(module.app) as client:
                            self.check_api(client)

    def check_api(self, client):
        def post(payload):
            return client.post("/api/predict", json=payload)

        for value in ("!", "12345", "中文", "qqzvxzq", "", "home " * 800 + "x"):
            response = post({"message": value})
            self.assertEqual(response.status_code, 422)
            if value:
                self.assertNotIn(value, response.text)
        for value in ("HoME", "home " * 800):
            self.assertTrue(math.isfinite(post({"message": value}).json()["score"]))

        from classifier import score
        for msg in ["HOME later", "home HOME home later", "unseenxxxx", "free PRIZE"]:
            reference = score(msg)
            res = post({"message": msg})
            if reference is None:
                self.assertEqual(res.status_code, 422)
            else:
                self.assertAlmostEqual(reference, res.json()["score"], delta=1e-6)
                self.assertEqual(reference >= 0.5, res.json()["score"] >= 0.5)
