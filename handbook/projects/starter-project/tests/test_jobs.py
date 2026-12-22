import json
import sqlite3
import threading
from contextlib import closing
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest import mock

from tests.helper import ProjectTest


class CleanCsvTest(ProjectTest):
    settings = "[clean_csv]\ninput = 'in.csv'"

    def test_good_and_rejected_rows(self):
        self.write("in.csv", "name,email,joined\n"
                             "Ana,ANA@example.com,26.11.2026\n"
                             "Raj,wrong,2026-01-01\n"
                             "Lee,lee@example.com,2026-02-30\n"
                             "Ana,ana@example.com,2026-01-01\n"
                             "Short\n")
        self.assertEqual(self.run_job("clean-csv", self.settings), 3)
        self.assertEqual(self.read("output/signups_clean.csv").splitlines(),
                         ["name,email,joined", "Ana,ana@example.com,2026-11-26"])
        self.assertEqual(len(self.read("output/signups_rejected.csv").splitlines()), 5)
        self.assertNotIn("wrong", self.read("logs/starter.log"))     # no personal data in the log

    def test_input_that_cannot_be_used(self):
        self.assertEqual(self.run_job("clean-csv", self.settings), 4)      # no file
        self.write("in.csv", "name,mail\n")
        self.assertEqual(self.run_job("clean-csv", self.settings), 4)      # no email column
        self.assertIn("email", self.screen)


class CountWordsTest(ProjectTest):
    settings = "[count_words]\ninbox = 'in'\nworkers = 3"

    def test_many_files_with_one_bad(self):
        for number in range(150):                                    # more than the queue can hold
            self.write(f"in/{number}.txt", "one two two")
        (self.folder / "in/bad.txt").write_bytes(b"\xff\xfe\xff")
        self.assertEqual(self.run_job("count-words", self.settings), 3)
        self.assertIn("150 done, 1 failed", self.screen)
        self.assertEqual(json.loads(self.read("output/word_counts/7.json"))["top"][0], ["two", 2])

    def test_only_changed_files_run_again(self):
        self.write("in/a.txt", "one")
        self.write("in/b.txt", "one")
        self.run_job("count-words", self.settings)
        self.write("in/b.txt", "one two")
        self.assertEqual(self.run_job("count-words", self.settings), 0)
        self.assertIn("a.txt: no change", self.screen)
        self.assertIn("b.txt: 2 words", self.screen)

    def test_missing_folder(self):
        self.assertEqual(self.run_job("count-words", self.settings), 4)

    def test_stop_finishes_the_workers(self):
        self.write("in/a.txt", "one")
        with mock.patch("starter.jobs.count_words.sorted", side_effect=KeyboardInterrupt, create=True):
            self.assertEqual(self.run_job("count-words", self.settings), 130)
        self.assertFalse([t for t in threading.enumerate() if t.name.startswith("worker-")])


class FakeService(BaseHTTPRequestHandler):
    """A small web server on this computer, so the test needs no internet."""
    answers: dict[int, list[int]] = {}           # record number -> status codes to give, in order
    tokens: set = set()

    def do_GET(self):
        number = int(self.path.rsplit("/", 1)[1])
        self.tokens.add(self.headers.get("Authorization"))
        codes = self.answers.get(number, [])
        self.send_response(codes.pop(0) if codes else 200)
        self.end_headers()
        self.wfile.write(json.dumps({"id": number, "title": f"title {number}"}).encode())

    def log_message(self, *args):
        pass


class FetchApiTest(ProjectTest):
    def setUp(self):
        super().setUp()
        FakeService.answers, FakeService.tokens = {}, set()
        server = HTTPServer(("127.0.0.1", 0), FakeService)
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        self.addCleanup(lambda: (server.shutdown(), thread.join(), server.server_close()))
        self.settings = f"[fetch_api]\nurl = 'http://127.0.0.1:{server.server_port}/posts'\nlast_id = 5"
        self.enterContext(mock.patch("time.sleep"))          # don't wait between retries

    def rows(self):
        with closing(sqlite3.connect(self.folder / "output/posts.db")) as db:
            return db.execute("SELECT id, title FROM posts ORDER BY id").fetchall()

    def test_retry_and_safe_to_repeat(self):
        FakeService.answers = {2: [503, 503]}                # works on the third try
        self.assertEqual(self.run_job("fetch-api", self.settings), 0)
        self.assertEqual(self.run_job("fetch-api", self.settings), 0)
        self.assertEqual(self.rows(), [(n, f"title {n}") for n in range(1, 6)])

    def test_some_records_fail(self):
        FakeService.answers = {3: [404]}                     # 404 isn't retried
        self.assertEqual(self.run_job("fetch-api", self.settings), 3)
        self.assertEqual([row[0] for row in self.rows()], [1, 2, 4, 5])

    def test_everything_fails(self):
        FakeService.answers = {n: [500] * 3 for n in range(1, 6)}
        self.assertEqual(self.run_job("fetch-api", self.settings), 5)

    def test_token_is_sent_but_never_logged(self):
        with mock.patch.dict("os.environ", STARTER_API_TOKEN="example-token"):
            self.run_job("fetch-api", "[app]\nlog_level = 'DEBUG'\n" + self.settings)
        self.assertEqual(FakeService.tokens, {"Bearer example-token"})
        self.assertNotIn("example-token", self.read("logs/starter.log"))
