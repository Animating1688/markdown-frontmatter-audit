import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "markdown_frontmatter_audit",
    ROOT / "scripts" / "markdown_frontmatter_audit.py",
)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class FrontmatterAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_valid_frontmatter(self):
        path = self.write(
            "valid.md",
            "---\ntitle: Hello\ndescription: A page\ntags:\n  - docs\n---\n# Hi\n",
        )
        report = MODULE.audit_file(path, ["title", "description"])
        self.assertEqual(report.issues, [])
        self.assertEqual(report.files_with_frontmatter, 1)

    def test_missing_frontmatter(self):
        path = self.write("plain.md", "# Just a heading\n")
        report = MODULE.audit_file(path, [])
        self.assertEqual(report.issues[0].code, "missing-frontmatter")

    def test_unclosed_frontmatter(self):
        path = self.write("unclosed.md", "---\ntitle: Hello\n")
        report = MODULE.audit_file(path, [])
        self.assertEqual(report.issues[0].code, "unclosed-frontmatter")

    def test_duplicate_and_malformed_lines(self):
        path = self.write(
            "bad.md",
            "---\ntitle: A\ntitle: B\nnot a key value line\n---\n",
        )
        codes = {issue.code for issue in MODULE.audit_file(path, []).issues}
        self.assertIn("duplicate-key", codes)
        self.assertIn("malformed-line", codes)

    def test_unquoted_colon_and_unclosed_quote(self):
        path = self.write(
            "quote.md",
            "---\ntitle: Hello: World\ndescription: \"oops\n---\n",
        )
        codes = {issue.code for issue in MODULE.audit_file(path, []).issues}
        self.assertIn("unquoted-colon", codes)
        self.assertIn("unclosed-quote", codes)

    def test_tab_indent(self):
        path = self.write("tab.md", "---\ntitle: Hello\ntags:\n\t- docs\n---\n")
        codes = {issue.code for issue in MODULE.audit_file(path, []).issues}
        self.assertIn("tab-indent", codes)

    def test_required_keys(self):
        path = self.write("required.md", "---\ntitle: Hello\n---\n")
        codes = {issue.code for issue in MODULE.audit_file(path, ["title", "description"]).issues}
        self.assertIn("missing-required-key", codes)

    def test_directory_aggregation(self):
        self.write("a.md", "---\ntitle: A\n---\n")
        self.write("b.md", "# no frontmatter\n")
        report = MODULE.audit(self.root)
        self.assertEqual(report.files_scanned, 2)
        self.assertEqual(report.files_with_frontmatter, 1)
        self.assertEqual(len(report.issues), 1)


if __name__ == "__main__":
    unittest.main()
