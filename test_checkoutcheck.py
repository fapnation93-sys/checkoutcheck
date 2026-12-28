import contextlib
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from checkoutcheck import inspect_paths, main


class Checks(unittest.TestCase):
    def codes(self, *paths):
        return [x["code"] for x in inspect_paths(paths)]

    def test_valid(self):
        self.assertEqual(self.codes("auxiliary", "com10", "lib/a", "lib/b"), [])

    def test_devices(self):
        self.assertEqual(self.codes("aux.txt", "COM1/log", "nul"), ["reserved-device"] * 3)

    def test_punctuation(self):
        self.assertEqual(self.codes("a:b", "bad.", "dir /ok"),
                         ["invalid-character", "trailing-space-or-dot", "trailing-space-or-dot"])

    def test_directories(self):
        self.assertIn("collision", self.codes("Src/a", "src/b"))

    def test_file_directory(self):
        self.assertIn("collision", self.codes("DOC", "doc/intro"))

    def test_unicode(self):
        self.assertIn("collision", self.codes("caf\u00e9", "cafe\u0301"))

    def test_git_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git", "init", "-q", tmp], check=True)
            sub = Path(tmp, "sub")
            sub.mkdir()
            git = ['git', '-C', tmp]
            blob = subprocess.check_output(git + ['hash-object', '-w', '--stdin'], input=b'x').decode().strip()
            for name in ('A', 'a'):
                subprocess.run(git + ['update-index', '--add', '--cacheinfo',
                                      '100644', blob, name], check=True)
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main([str(sub), "--json"]), 1)
            self.assertEqual(json.loads(out.getvalue())[0]["code"], "collision")
