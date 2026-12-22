"""A temporary project folder for each test, so tests never touch your real files."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from starter.cli import main


class ProjectTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def write(self, name: str, text: str) -> Path:
        path = self.folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def run_job(self, job: str, settings: str = "") -> int:
        """Run a job as the command line would. Returns the exit code; self.screen has the messages."""
        config = self.write("config.toml", settings)
        screen = io.StringIO()
        with contextlib.redirect_stderr(screen):
            code = main([job, "--config", str(config)])
        self.screen = screen.getvalue()
        return code

    def read(self, name: str) -> str:
        return (self.folder / name).read_text(encoding="utf-8")
