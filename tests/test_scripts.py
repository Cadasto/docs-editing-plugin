"""page-check.py and compare-prose.py on the inputs that broke the grep and sed they replace."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
GOOD = ('<html lang="en"><head><title>Install</title><meta content="Install on Linux." name="description">'
        '<link rel="canonical" href="https://example.org/install/">'
        '<script type="application/ld+json">{"@context":"https://schema.org","@type":"TechArticle"}</script>'
        '<script type="application/ld+json">[{"@context":"https://schema.org","@type":"BreadcrumbList"}]</script>'
        '</head><body><h1>Install</h1><svg><title>icon</title></svg><h2>Linux</h2>'
        '<a href="/ref/">command reference</a><img src="a.png" alt=""></body></html>')


def run(script, *args, stdin=None):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)], input=stdin,
                          capture_output=True, text=True)


class PageCheck(unittest.TestCase):
    def test_minified_good_page_is_clean(self):
        done = run("page-check.py", "-", stdin=GOOD)
        self.assertEqual(done.returncode, 0, done.stdout)

    def test_finds_defects_on_one_line(self):
        bad = ('<html><head><title>A</title><meta name="robots" content="NOINDEX, follow">'
               '<link rel="canonical" href="/a"><script type="application/ld+json">{"@type": }</script></head>'
               '<body><h1>A</h1><h1>B</h1><h3>C</h3><a href="/x">Click here</a><img src="b.png"></body></html>')
        done = run("page-check.py", "-", stdin=bad)
        self.assertEqual(done.returncode, 1)
        for text in ("noindex", "no meta description", "not absolute", "no lang", "2 <h1>", "h1 to h3",
                     "without an alt", "'Click here'", "JSON-LD block 1 is invalid"):
            self.assertIn(text, done.stdout)

    def test_duplicates_across_a_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("a.html", "b.html"):
                (Path(tmp) / name).write_text(GOOD)
            done = run("page-check.py", tmp)
        self.assertIn("same title on 2 pages", done.stdout)

    def test_nothing_to_check_is_not_a_pass(self):
        self.assertEqual(run("page-check.py", "-", stdin="").returncode, 2)
        self.assertEqual(run("page-check.py", "/no/such/dir").returncode, 2)


class CompareProse(unittest.TestCase):
    def compare(self, before, after):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a.md", Path(tmp) / "b.md"
            a.write_text(before, encoding="utf-8")
            b.write_text(after, encoding="utf-8")
            done = run("compare-prose.py", a, b)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def test_lists_what_went_missing(self):
        out = self.compare('# Sync\n\nSynced 1,204 files in 42 seconds with `acme sync`, see [log](log.md).\n'
                           'He said "leave it alone".\n\n```sh\nacme sync\n```\n',
                           '# Sync\n\nSynced files in 43 seconds.\n')
        for text in ("lost  number: 1,204", "lost  number: 42", "added number: 43", "lost  inline code: acme sync",
                     "lost  link: log.md", "lost  quotation: leave it alone", "lost  code block:"):
            self.assertIn(text, out)

    def test_reworded_text_with_the_same_facts(self):
        self.assertIn("No numbers", self.compare("In order to sync 5 files, run `x`.\n", "To sync 5 files, run `x`.\n"))


if __name__ == "__main__":
    unittest.main()
