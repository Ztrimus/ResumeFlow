import unittest
from unittest.mock import patch

import httpx
from streamlit.testing.v1 import AppTest

from job_feed import search_jobs


class JobFeedTests(unittest.TestCase):
    @patch("job_feed.httpx.get")
    def test_search(self, get):
        get.return_value.json.return_value = {"jobs": [None, {}, {
            "title": "Developer", "organization": "Example", "description_text": "Build tools"
        }]}
        self.assertEqual(len(search_jobs("Developer")), 1)
        get.assert_called_once_with(
            "https://api.thejobsapi.com/v1/demo/jobs",
            params={"title": "Developer", "limit": 10}, timeout=8,
        )

    @patch("job_feed.search_jobs")
    def test_selection_is_explicit_and_cleared_on_failure(self, search):
        search.return_value = [{
            "title": "Developer", "organization": "Example", "description_text": "Build tools"
        }]
        app = AppTest.from_string(
            "import streamlit as st\nfrom job_feed import select_job_description\n"
            "st.session_state.result = select_job_description()"
        ).run()
        search.assert_not_called()
        app.text_input[0].input("Developer")
        app.button[0].click().run()
        self.assertEqual(app.session_state.result, "")
        app.selectbox[0].select(0).run()
        self.assertEqual(app.session_state.result, "Developer at Example\n\nBuild tools")
        search.assert_called_once_with("Developer")
        search.side_effect = httpx.ReadTimeout("timeout")
        app.button[0].click().run()
        self.assertTrue(app.warning)
        self.assertEqual(app.session_state.result, "")
        self.assertFalse(app.exception)

    @patch("job_feed.httpx.get")
    def test_empty_and_unexpected_responses(self, get):
        get.return_value.json.return_value = {"jobs": []}
        self.assertEqual(search_jobs("Developer"), [])
        get.return_value.json.return_value = {"jobs": None}
        with self.assertRaises(ValueError):
            search_jobs("Developer")
