import os
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from zlm import AutoApplyModel, section_mapping
from zlm.utils.cache import ResultCache


class CacheTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.cache = ResultCache(self.root / "cache")

    @patch.object(AutoApplyModel, "resume_cv_pipeline", autospec=True)
    @patch.object(AutoApplyModel, "get_llm_instance")
    def test_cli_bypass(self, client, pipeline):
        with patch.object(sys, "argv", ["main.py", "--no-cache"]):
            runpy.run_path("main.py", run_name="__main__")
        self.assertIsNone(pipeline.call_args.args[0].cache)

    def test_failed_expired_and_corrupt_results(self):
        self.assertIsNone(self.cache.get_or_compute("key", lambda: None))
        compute = Mock(return_value={"answer": 1})
        self.cache.get_or_compute("key", compute)
        path, = self.cache.directory.glob("*.json")
        os.utime(path, (0, 0))
        self.cache.get_or_compute("key", compute)
        path.write_text("{")
        self.cache.get_or_compute("key", compute)
        self.assertEqual(compute.call_count, 3)

    @patch("zlm.latex_to_pdf")
    @patch("zlm.read_data_from_url", return_value="Job description")
    @patch.object(AutoApplyModel, "get_llm_instance")
    def test_repeat_run_and_one_edited_section(self, client, scrape, render):
        invoke = client.return_value.get_response
        invoke.return_value.model_dump.return_value = {"company_name": "Company", "job_title": "Role", "keywords": []}
        profile = {name: [] for name in section_mapping}
        for run in range(2):
            model = AutoApplyModel(downloads_dir=str(self.root), cache=self.cache)
            job, path = model.job_details_extraction(url="https://example.org/job")
            self.assertNotIn("url", job)
            self.assertIn("https://example.org/job", Path(path).read_text())
            model.resume_builder(job, profile)
        scrape.assert_called_once()
        self.assertEqual((self.cache.hits, self.cache.misses), (7, 7))
        profile["projects"].append({"name": "New project"})
        model.resume_builder(job, profile)
        self.assertEqual(invoke.call_count, 8)
        self.assertEqual(render.call_count, 3)

        uncached = AutoApplyModel(downloads_dir=str(self.root))
        uncached.job_details_extraction(url="https://example.org/job")
        self.assertEqual(scrape.call_count, 2)
