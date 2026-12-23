"""Build with blood build dotenv_cli.main -o .blood/dotenv before running."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / ".blood" / "dotenv"


class DotenvCLI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cwd = Path(temp.name)
        self.file = self.cwd / ".env"

    def call(self, *args, code=0):
        result = subprocess.run(
            [CLI, *args], cwd=self.cwd, text=True, capture_output=True, timeout=10,
            env={"PATH": os.defpath, "HOST": "shell"},
        )
        self.assertEqual(result.returncode, code, result.stderr)
        return result

    def test_edit(self):
        self.assertEqual(self.call("set", "NAME", "Planet Earth").stdout, "")
        self.assertEqual(self.file.stat().st_mode & 0o077, 0)
        self.assertEqual(self.call("get", "NAME").stdout, "Planet Earth\n")
        self.call("set", "NAME", "Mars")
        self.assertEqual(self.call("list").stdout, "NAME=Mars\n")
        self.call("unset", "NAME")
        self.call("get", "NAME", code=1)
        self.call("unset", "NAME", code=1)

    def test_custom_file(self):
        self.call("-f", "local.env", "set", "NAME", "Earth")
        self.assertEqual(self.call("--file", "local.env", "get", "NAME").stdout, "Earth\n")
        self.assertFalse(self.file.exists())

    def test_run(self):
        self.file.write_text("HOST=file\nURL=https://${HOST}\n")
        command = ["--", sys.executable, "-c",
                   "import os,sys; print(os.environ['URL'], sys.argv[1]); sys.exit(2)",
                   "two words"]
        for flags, host in [([], "shell"), (["--override"], "file")]:
            result = self.call("run", *flags, *command, code=2)
            self.assertEqual(result.stdout, f"https://{host} two words\n")
            self.assertEqual(result.stderr, "")

    def test_errors(self):
        self.file.write_text("=private\n")
        result = self.call("set", "A", "secret", code=1)
        self.assertIn("line 1", result.stderr)
        self.assertNotIn("private", result.stderr)
        self.assertNotIn("secret", result.stderr)
        self.assertEqual(self.file.read_text(), "=private\n")
        self.assertIn("Usage", self.call("run", "--", code=2).stderr)
        self.assertIn("0.0.5", self.call("--version").stdout)

    def test_symlink(self):
        target = self.cwd / "target"
        target.write_text("NAME=Earth")
        self.file.symlink_to(target)
        self.call("set", "NAME", "Mars", code=1)
        self.assertTrue(self.file.is_symlink())
        self.assertEqual(target.read_text(), "NAME=Earth")


if __name__ == "__main__":
    unittest.main()
