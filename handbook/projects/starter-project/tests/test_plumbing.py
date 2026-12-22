import json
import os
import unittest
from pathlib import Path
from unittest import mock

from starter.config import load_config
from starter.errors import ConfigError, TemporaryServiceError
from starter.files import safe_write
from starter.jobs import JOBS
from starter.retry import retry
from tests.helper import ProjectTest


class ConfigTest(ProjectTest):
    def test_mistakes_give_a_clear_message(self):
        cases = {
            "[app]\nlog_levle = 'INFO'": "Unknown setting",
            "[ap]": "Unknown section",
            "[app]\nlog_level = 'LOUD'": "log_level must be",
            "[fetch_api]\nworkers = 'four'": "workers must be int",
            "[fetch_api]\nworkers = 0": "workers must be 1 or more",
            "[fetch_api]\nurl = 'file:///etc/hosts'": "must start with https",
            "[fetch_api]\ntoken = 'abc'": "STARTER_API_TOKEN",
            "not toml": "isn't valid TOML",
        }
        for text, message in cases.items():
            with self.subTest(text), self.assertRaisesRegex(ConfigError, message):
                load_config(self.write("config.toml", text))

    def test_missing_file(self):
        with self.assertRaisesRegex(ConfigError, "not found"):
            load_config(self.folder / "nothing.toml")

    def test_environment_wins_and_token_stays_hidden(self):
        path = self.write("config.toml", "[app]\nlog_level = 'INFO'")
        with mock.patch.dict(os.environ, STARTER_LOG_LEVEL="DEBUG", STARTER_API_TOKEN="example-token"):
            config = load_config(path)
        self.assertEqual(config.app.log_level, "DEBUG")
        self.assertEqual(config.fetch_api.token, "example-token")
        self.assertNotIn("example-token", repr(config))

    def test_the_real_config_file_is_valid(self):
        load_config(Path(__file__).parent.parent / "config.toml")


class RetryTest(unittest.TestCase):
    def call(self, *results):
        work = mock.Mock(side_effect=results, __name__="work")
        with mock.patch("time.sleep"), mock.patch("starter.retry.log"):
            try:
                return retry(TemporaryServiceError)(work)(), work.call_count
            except Exception as error:
                return type(error), work.call_count

    def test_retry(self):
        busy = TemporaryServiceError("busy")
        self.assertEqual(self.call(busy, busy, "ok"), ("ok", 3))
        self.assertEqual(self.call(busy, busy, busy), (TemporaryServiceError, 3))
        self.assertEqual(self.call(ValueError("bad data")), (ValueError, 1))   # not worth retrying


class CommandLineTest(ProjectTest):
    def run_with(self, error, settings=""):
        with mock.patch.dict(JOBS, {"clean-csv": mock.Mock(side_effect=error)}):
            return self.run_job("clean-csv", settings)

    def test_a_bug_is_logged_in_full(self):
        self.assertEqual(self.run_with(ZeroDivisionError("oops")), 1)
        self.assertIn("Traceback", self.read("logs/starter.log"))

    def test_stopped_by_the_user(self):
        self.assertEqual(self.run_with(KeyboardInterrupt()), 130)

    def test_config_error(self):
        self.assertEqual(self.run_job("clean-csv", "[app]\nlog_level = 'LOUD'"), 2)

    def test_log_file_cannot_be_created(self):
        self.write("logs", "this is a file, not a folder")
        self.assertEqual(self.run_job("clean-csv"), 2)

    def test_json_log(self):
        self.run_with(ZeroDivisionError("oops"), "[app]\nlog_format = 'json'")
        lines = [json.loads(line) for line in self.read("logs/starter.log").splitlines()]
        self.assertEqual(len({line["run_id"] for line in lines}), 1)
        self.assertIn("ZeroDivisionError", lines[-1]["error"])


class SafeWriteTest(ProjectTest):
    def test_an_error_keeps_the_old_file(self):
        path = self.write("result.txt", "old")
        with self.assertRaises(RuntimeError), safe_write(path) as file:
            file.write("half")
            raise RuntimeError
        self.assertEqual(path.read_text(), "old")
        self.assertEqual(list(self.folder.iterdir()), [path])
