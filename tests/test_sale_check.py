"""Run: python -m unittest discover tests"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = os.path.join(os.path.dirname(__file__), "..", "skills", "coding-standard", "scripts")
sys.path.insert(0, SCRIPTS)
import sale_check  # noqa: E402

# Put together here, so that this file itself holds nothing that looks like a key.
FAKE_KEY = "AKIA" + "A" * 16


class SaleCheck(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)
        self.root = self.folder
        self.git("init", "-q")

    def git(self, *args, author="Ann"):
        who = ["-c", f"user.name={author}", "-c", f"user.email={author}@example.com", "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null"]
        subprocess.run(["git", "-C", self.root, *who, *args], check=True, capture_output=True)

    def commit(self, files, author="Ann"):
        for path, text in files.items():
            full = os.path.join(self.root, path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as file:
                file.write(text)
        self.git("add", "-A")
        self.git("commit", "-qm", "Add files", author=author)

    def found(self, area):
        return [finding for finding in sale_check.look(self.root) if finding.area == area]

    def lock(self, packages):
        return {"package-lock.json": json.dumps({"packages": {f"node_modules/{name}": package for name, package in packages.items()}})}

    def test_a_secret_that_was_removed_is_still_found_and_never_shown(self):
        self.commit({"src/a.js": f'const k = "{FAKE_KEY}";\n'})
        self.commit({"src/a.js": "const k = process.env.K;\n"})
        [finding] = self.found("secrets")
        self.assertEqual(finding.level, sale_check.STOPS)
        self.assertIn("src/a.js", finding.text)
        self.assertNotIn(FAKE_KEY, finding.text)

    def test_a_password_in_an_example_is_for_a_person_to_judge(self):
        self.commit({"guide.md": 'pass' + 'word = "correct-horse"\n'})
        self.assertEqual(self.found("secrets")[0].level, sale_check.PRICE)

    def test_a_bundle_is_not_a_file_someone_maintains(self):
        long = "x = 1\n" * (sale_check.MAX_FILE_LINES + 1)
        self.commit({"site/model-DLKIF_J-.js": long, "src/my-fragment.js": long})
        [finding] = self.found("handover")
        self.assertIn("1 files", finding.text)
        self.assertIn("src/my-fragment.js", finding.text)

    def test_strong_copyleft_stops_only_when_it_ships_and_cannot_be_avoided(self):
        self.commit(self.lock({"a": {"license": "AGPL-3.0"}, "b": {"license": "(MIT OR GPL-3.0)"}, "c": {"license": "GPL-3.0", "dev": True}, "d": {"license": "MIT"}}))
        [finding] = self.found("licences")
        self.assertEqual(finding.level, sale_check.STOPS)
        self.assertIn("a (AGPL-3.0)", finding.text)
        for name in ("b (", "c (", "d ("):
            self.assertNotIn(name, finding.text)

    def test_lesser_copyleft_does_not_stop_a_deal(self):
        self.commit(self.lock({"a": {"license": "LGPL-3.0"}, "b": {}}))
        self.assertEqual([finding.level for finding in self.found("licences")], [sale_check.PRICE, sale_check.TIDY])

    def test_a_lock_file_above_the_manifest_counts(self):
        self.commit({"package-lock.json": "{}", "apps/web/package.json": "{}", "tools/pyproject.toml": ""})
        text = " ".join(finding.text for finding in self.found("build"))
        self.assertNotIn("package.json has no lock", text)
        self.assertIn("tools/pyproject.toml has no lock file", text)

    def test_every_author_is_counted(self):
        self.commit({"a.py": "a = 1\n"})
        self.commit({"b.py": "b = 1\n"}, author="Bob")
        self.assertIn("2 people", self.found("ownership")[0].text)

    def test_work_on_one_laptop_is_told(self):
        self.commit({"a.py": "a = 1\n"})
        with open(os.path.join(self.root, "b.py"), "w", encoding="utf-8") as file:
            file.write("b = 1\n")
        self.assertEqual(len(self.found("one laptop")), 2)

    def test_no_verdict_on_what_cannot_be_read(self):
        with self.assertRaises(sale_check.CannotRead):
            sale_check.look(self.root)
        self.assertEqual(sale_check.main([os.path.join(self.root, "missing")]), 2)


if __name__ == "__main__":
    unittest.main()
