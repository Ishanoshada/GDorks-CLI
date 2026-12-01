import contextlib
import io
import json
import unittest
from unittest.mock import patch

import gdorks


class CatalogueTests(unittest.TestCase):
    def test_list_categories_returns_catalogue_categories(self):
        categories = gdorks.list_categories()
        self.assertIn("SQLi", categories)
        self.assertEqual(len(categories), len(set(categories)))

    def test_get_dorks_returns_unique_items_from_category(self):
        result = gdorks.get_dorks("SQLi", 4)
        self.assertEqual(len(result), 4)
        self.assertEqual(len(result), len(set(result)))
        self.assertTrue(set(result).issubset(gdorks.DORKS["SQLi"]))

    def test_get_dorks_rejects_unknown_category(self):
        with self.assertRaisesRegex(ValueError, "Unknown category"):
            gdorks.get_dorks("unknown")


class CliTests(unittest.TestCase):
    def test_list_json(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exit_code = gdorks.main(["--list", "--json"])

        self.assertEqual(exit_code, 0)
        self.assertIn("SQLi", json.loads(output.getvalue())["categories"])

    def test_get_json(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exit_code = gdorks.main(["--get", "SQLi", "2", "--json"])

        result = json.loads(output.getvalue())
        self.assertEqual(exit_code, 0)
        self.assertEqual(result["category"], "SQLi")
        self.assertEqual(len(result["dorks"]), 2)

    def test_get_all_json_includes_every_local_category(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exit_code = gdorks.main(["--get-all", "--json"])

        self.assertEqual(exit_code, 0)
        self.assertEqual(json.loads(output.getvalue()), gdorks.DORKS)

    def test_get_all_live_requests_each_category(self):
        response_body = b'{"dorks":["sample query"]}'
        responses = [io.BytesIO(response_body) for _ in gdorks.list_categories()]
        output = io.StringIO()
        with patch.object(gdorks, "urlopen", side_effect=responses) as urlopen:
            with contextlib.redirect_stdout(output):
                exit_code = gdorks.main(["--get-all", "--live", "--json"])

        self.assertEqual(exit_code, 0)
        self.assertEqual(urlopen.call_count, len(gdorks.list_categories()))
        self.assertEqual(
            json.loads(output.getvalue()),
            {category: ["sample query"] for category in gdorks.list_categories()},
        )

    def test_no_arguments_prints_cli_help(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exit_code = gdorks.main([])

        self.assertEqual(exit_code, 0)
        self.assertIn("usage: gdorks", output.getvalue())

    def test_package_has_no_web_server_entry_points(self):
        self.assertFalse(hasattr(gdorks, "run_server"))
        self.assertFalse(hasattr(gdorks, "Handler"))

    def test_live_request_posts_category_and_count(self):
        response = io.BytesIO(b'{"dorks":["inurl:/view.shtml"]}')
        with patch.object(gdorks, "urlopen", return_value=response) as urlopen:
            result = gdorks.get_live_dorks("CCTV", 10)

        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, gdorks.LIVE_API_URL)
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(
            json.loads(request.data),
            {"category": "CCTV", "num_dorks": "10"},
        )
        self.assertEqual(result, ["inurl:/view.shtml"])

    def test_live_request_rejects_invalid_response_shape(self):
        response = io.BytesIO(b'{"dorks":"not a list"}')
        with patch.object(gdorks, "urlopen", return_value=response):
            with self.assertRaisesRegex(ValueError, "list of dorks"):
                gdorks.get_live_dorks("CCTV", 10)

    def test_live_cli_prints_remote_results(self):
        response = io.BytesIO(b'{"dorks":["inurl:/view.shtml"]}')
        output = io.StringIO()
        with patch.object(gdorks, "urlopen", return_value=response):
            with contextlib.redirect_stdout(output):
                exit_code = gdorks.main(["--get", "CCTV", "10", "--live"])

        self.assertEqual(exit_code, 0)
        self.assertEqual(output.getvalue(), "inurl:/view.shtml\n")

    def test_browser_option_opens_website(self):
        with patch.object(gdorks.webbrowser, "open", return_value=True) as open_browser:
            exit_code = gdorks.main(["--browser"])

        self.assertEqual(exit_code, 0)
        open_browser.assert_called_once_with(gdorks.WEBSITE_URL)


if __name__ == "__main__":
    unittest.main()
