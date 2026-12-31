"""The docs-editing Vale style flags what it should and leaves ordinary prose alone.

Runs `vale` from PATH, else the pinned Docker image, else skips. CI sets REQUIRE_VALE=1 so a
missing Vale fails there instead of passing silently.
"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLE = ROOT / "references" / "vale-styles" / "docs-editing"
IMAGE = "jdkato/vale:v3.18.0"

FLAGGED = [
    ("chatbot-residue", "I hope this helps with the setup."),
    ("tool-markup", "The limit is 5 MB [Insert link here]."),
    ("signposting", "Let's dive into the configuration."),
    ("negation-contrast", "It's not a linter, it's a mindset."),
    ("em-dash", "The build \u2014 when it runs \u2014 is quick."),
    ("stock-vocabulary", "This release is a testament to the team."),
    ("stock-vocabulary", "The dashboard serves as a central hub for sync jobs."),
    ("vague-attribution", "Studies show that short pages win."),
    ("question-runup", "We cached the index. The result? Faster builds."),
    ("ing-rider", "Sync took 42 seconds, highlighting our commitment to speed."),
    ("unsourced-outcome", "Cut review time by 40%."),
    ("unsourced-outcome", "Trusted by teams worldwide."),
    ("unsourced-outcome", "Trusted by thousands of developers."),
    ("unsourced-outcome", "It runs up to 3x faster."),
    ("unsourced-outcome", "An industry-leading sync tool."),
    ("open-placeholder", "Restores finish in [NEED: measured restore time]."),
]
CLEAN = [
    "What does sync do? It copies files between two folders.",
    "The process serves as a proxy for the database.",
    "The flag sets a limit, ensuring that the queue never exceeds 100 items.",
    "Highlighting is off by default.",
    "The timeout increases by 10 seconds on each retry.",
    "The certificate is trusted by the operating system.",
    "Uploads of up to 5 files are accepted.",
    "The page covers 2020\u20132026.",
    "If it's not set, it is created.",
    "See the [install guide](install.md).",
    "The result is written to disk.",
]


def runner(workdir):
    if shutil.which("vale"):
        return ["vale"]
    if shutil.which("docker") and subprocess.run(["docker", "info"], capture_output=True).returncode == 0:
        return ["docker", "run", "--rm", "-v", f"{workdir}:/w", "-w", "/w", IMAGE]
    return None


class ValeStyle(unittest.TestCase):
    def lint(self, lines):
        """{line number: set of rule names} for one paragraph per entry."""
        with tempfile.TemporaryDirectory(dir=os.environ.get("VALE_TEST_TMP")) as tmp:
            tmp = Path(tmp).resolve()
            vale = runner(tmp)
            if vale is None:
                if os.environ.get("REQUIRE_VALE"):
                    self.fail("REQUIRE_VALE is set but neither vale nor docker is available")
                self.skipTest("neither vale nor docker is available")
            shutil.copytree(STYLE, tmp / "styles" / "docs-editing")
            (tmp / ".vale.ini").write_text("StylesPath = styles\nMinAlertLevel = suggestion\n"
                                           "[*.md]\nBasedOnStyles = docs-editing\n")
            (tmp / "page.md").write_text("\n\n".join(lines) + "\n", encoding="utf-8")
            done = subprocess.run([*vale, "--output=JSON", "page.md"], cwd=tmp, capture_output=True, text=True)
            self.assertIn(done.returncode, (0, 1), done.stderr or done.stdout)
            hits = {}
            for alert in json.loads(done.stdout or "{}").get("page.md", []):
                hits.setdefault(alert["Line"], set()).add(alert["Check"].split(".")[1])
            return hits

    def test_flags_each_tell(self):
        hits = self.lint([text for _, text in FLAGGED])
        for i, (rule, text) in enumerate(FLAGGED):
            with self.subTest(text=text):
                self.assertIn(rule, hits.get(2 * i + 1, set()))

    def test_leaves_ordinary_prose_alone(self):
        hits = self.lint(CLEAN)
        for i, text in enumerate(CLEAN):
            with self.subTest(text=text):
                self.assertEqual(hits.get(2 * i + 1, set()), set())

    def test_every_rule_has_an_example(self):
        self.assertEqual({p.stem for p in STYLE.glob("*.yml")}, {rule for rule, _ in FLAGGED})


if __name__ == "__main__":
    unittest.main()
