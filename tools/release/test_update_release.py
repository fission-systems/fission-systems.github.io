"""Tests for update_release.py. Run: python3 -m unittest discover -s tools/release"""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import update_release as ur

ROOT = Path(__file__).resolve().parents[2]


class SiteCopy:
    """A scratch copy of the pages the script edits."""

    def __enter__(self):
        self.dir = Path(tempfile.mkdtemp())
        for p in ur.PAGES:
            (self.dir / p).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / p, self.dir / p)
        return self.dir

    def __exit__(self, *exc):
        shutil.rmtree(self.dir)


def outside_block(text):
    """The page with its release block, schema.org version and pinned tags removed."""
    text = ur.BLOCK.sub("", text)
    text = ur.FIRST_RUN.sub("", text)
    text = ur.PINNED_TAG.sub(r"\1", text)
    return re.sub(r', "softwareVersion": "[^"]*"', "", text)


class UpdateTest(unittest.TestCase):
    def test_writes_each_language_and_touches_nothing_else(self):
        with SiteCopy() as site:
            before = {p: (site / p).read_text(encoding="utf-8") for p in ur.PAGES}
            ur.main(["v9.8.7", "2031-01-02", "--site", str(site)])
            for p in ur.PAGES:
                after = (site / p).read_text(encoding="utf-8")
                lang = ur.page_lang(after)
                self.assertEqual(after.count('data-fission-release="v9.8.7"'), 1, p)
                self.assertIn(f">{ur.LABELS[lang][0]}</a>", after, p)
                self.assertIn(f">{ur.LABELS[lang][1]}</a>", after, p)
                self.assertIn("v9.8.7 · 2031-01-02", after, p)
                self.assertIn('"softwareVersion": "9.8.7"', after, p)
                self.assertIn("/releases/tag/v9.8.7", after, p)
                self.assertIn("/changelog/v9.8.7/", after, p)
                self.assertEqual(outside_block(after).replace("\n", ""), outside_block(before[p]).replace("\n", ""), p)

    def test_install_page_gets_the_release_block(self):
        """/install/ shows the same release as the landing pages."""
        self.assertIn("install/index.html", ur.PAGES)
        with SiteCopy() as site:
            ur.main(["v9.8.7", "2031-01-02", "--site", str(site)])
            text = (site / "install/index.html").read_text(encoding="utf-8")
            self.assertEqual(text.count('data-fission-release="v9.8.7"'), 1)
            self.assertIn("v9.8.7 · 2031-01-02", text)
            self.assertIn('"softwareVersion": "9.8.7"', text)

    def test_install_commands_follow_the_release(self):
        """A command pinned to a tag (cargo --tag) moves with the release."""
        with SiteCopy() as site:
            ur.main(["v9.8.7", "2031-01-02", "--site", str(site)])
            text = (site / "install/index.html").read_text(encoding="utf-8")
            self.assertIn("--tag v9.8.7 ", text)
            self.assertNotIn("v1.2.0", text)

    def test_second_run_is_a_no_op_and_a_newer_release_replaces_the_block(self):
        with SiteCopy() as site:
            ur.main(["v9.8.7", "2031-01-02", "--site", str(site)])
            once = {p: (site / p).read_text(encoding="utf-8") for p in ur.PAGES}
            ur.main(["v9.8.7", "2031-01-02", "--site", str(site)])
            self.assertEqual(once, {p: (site / p).read_text(encoding="utf-8") for p in ur.PAGES})
            ur.main(["v9.9.0", "2031-02-03", "--site", str(site)])
            text = (site / "ko/index.html").read_text(encoding="utf-8")
            self.assertNotIn("v9.8.7", text)
            self.assertEqual(text.count("fission-release:begin"), 1)

    def test_refuses_to_go_back_unless_asked(self):
        with SiteCopy() as site:
            ur.main(["v9.8.7", "2031-01-02", "--site", str(site)])
            with self.assertRaises(SystemExit):
                ur.main(["v9.8.6", "2031-01-03", "--site", str(site)])
            ur.main(["v9.8.6", "2031-01-03", "--site", str(site), "--allow-rollback"])
            self.assertIn('data-fission-release="v9.8.6"', (site / "index.html").read_text(encoding="utf-8"))

    def test_rejects_prereleases_and_bad_dates(self):
        for args in (["v1.3.0-rc.1", "2031-01-02"], ["v1.3.0", "Jan 2"], ["latest", "2031-01-02"]):
            with self.assertRaises(SystemExit):
                ur.main(args + ["--site", str(ROOT)])

    def test_template_still_builds(self):
        """build_i18n.py translates the block's labels in every language."""
        with SiteCopy() as site, tempfile.TemporaryDirectory() as out:
            ur.main(["v9.8.7", "2031-01-02", "--site", str(site)])
            subprocess.run(
                [sys.executable, str(ROOT / "tools/i18n/build_i18n.py"), str(site / "tools/i18n/template.en.html"), out],
                check=True,
                capture_output=True,
            )
            ko = (Path(out) / "ko/index.html").read_text(encoding="utf-8")
            self.assertIn(">최신 릴리스</a>", ko)
            self.assertIn(">릴리스 노트</a>", ko)


if __name__ == "__main__":
    unittest.main()
