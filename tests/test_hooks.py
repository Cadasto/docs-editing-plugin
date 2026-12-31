"""Both hooks hand the model valid JSON in the running host's shape, and stay quiet when they
should. A stub stands in for Vale, so these tests need only bash."""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parent.parent / "hooks"
BASH = os.environ.get("TEST_BASH", "/bin/bash")
STUB = r"""#!/bin/sh
# Stand-in for vale: errors on the plain run, plugin rules on the --filter run.
[ -n "$STUB_EXIT" ] && { echo "E100 [loadStyles] Runtime error"; exit "$STUB_EXIT"; }
[ -n "$STUB_QUIET" ] && exit 0
case "$*" in
  *--filter*) printf 'page.md:9:1:docs-editing.signposting:Signposting "Let'"'"'s dive in"\n' ;;
  *) if [ -n "$STUB_MANY" ]; then i=1; while [ $i -le 14 ]; do echo "page.md:$i:1:Google.Will:n$i"; i=$((i+1)); done
     else printf 'page.md:3:1:Google.Will:back\\slash, tab\t, "quote", caf\303\251\n'; fi ;;
esac
exit 1
"""


class Hooks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.repo = self.base / "my repo"               # a space, on purpose
        (self.repo / ".git").mkdir(parents=True)
        (self.repo / "docs").mkdir()
        self.page = self.repo / "docs" / "page.md"
        self.page.write_text("text\n")
        (self.repo / ".vale.ini").write_text("")
        stub = self.base / "bin" / "vale"
        stub.parent.mkdir()
        stub.write_text(STUB)
        stub.chmod(0o755)

    def run_hook(self, script, payload="", cwd=None, **env):
        full = {"PATH": f"{self.base / 'bin'}:/usr/bin:/bin", **env}
        done = subprocess.run([BASH, str(HOOKS / script)], input=payload, text=True, cwd=cwd or self.base,
                              env=full, capture_output=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stderr, "")
        return json.loads(done.stdout) if done.stdout.strip() else None

    def lint(self, path, **env):
        payload = json.dumps({"tool_name": "Write", "tool_input": {"file_path": str(path), "content": '"file_path":"/x.md"'}})
        return self.run_hook("prose-lint-on-save.sh", payload, **env)

    def test_lint_reaches_claude(self):
        out = self.lint(self.page)["hookSpecificOutput"]
        self.assertEqual(out["hookEventName"], "PostToolUse")
        text = out["additionalContext"]
        self.assertIn("docs/page.md", text)
        self.assertIn('back\\slash, tab\t, "quote", caf\u00e9', text)
        self.assertLess(text.index("Google.Will"), text.index("docs-editing.signposting"))

    def test_lint_reaches_cursor(self):
        out = self.lint(self.page, cwd=HOOKS.parent, CURSOR_PLUGIN_ROOT=str(HOOKS.parent), CURSOR_PROJECT_DIR=str(self.repo))
        self.assertEqual(list(out), ["additional_context"])

    def test_lint_is_capped(self):
        text = self.lint(self.page, STUB_MANY="1")["hookSpecificOutput"]["additionalContext"]
        self.assertIn("(and 5 more", text)
        self.assertNotIn("n11", text)

    def test_broken_config_is_reported_once(self):
        text = self.lint(self.page, STUB_EXIT="2")["hookSpecificOutput"]["additionalContext"]
        self.assertIn("could not lint", text)

    def test_lint_stays_quiet(self):
        self.assertIsNone(self.lint(self.page, STUB_QUIET="1"))
        self.assertIsNone(self.lint(self.repo / "docs" / "missing.md"))
        for name in ("AGENTS.md", "CLAUDE.md", "main.go"):
            (self.repo / name).write_text("text\n")
            self.assertIsNone(self.lint(self.repo / name), name)
        (self.repo / ".vale.ini").unlink()
        (self.base / ".vale.ini").write_text("")        # above the repo: not an opt-in
        self.assertIsNone(self.lint(self.page))

    def test_agent_instruction_files_are_skipped(self):
        skipped = ("AGENTS.md", "docs/CLAUDE.md", ".claude/notes.md", ".github/copilot-instructions.md",
                   "skills/x/SKILL.md", "agents/reviewer.md", "plugins/one/agents/reviewer.md")
        for manifest in (".claude-plugin", "plugins/one/.cursor-plugin"):
            (self.repo / manifest).mkdir(parents=True)
        for name in skipped + ("docs/agents/page.md",):
            page = self.repo / name
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_text("text\n")
            for path in (page, name):                   # absolute, then relative to the project
                out = self.lint(path, CLAUDE_PROJECT_DIR=str(self.repo))
                if name in skipped:
                    self.assertIsNone(out, path)
                else:                                   # pages about agents are documentation
                    self.assertIsNotNone(out, path)

    def test_a_worktree_under_dot_claude_is_linted(self):
        worktree = self.repo / ".claude" / "worktrees" / "wt"
        (worktree / "docs").mkdir(parents=True)
        (worktree / ".git").write_text("gitdir: elsewhere\n")
        (worktree / ".vale.ini").write_text("")
        for name, linted in (("docs/page.md", True), ("AGENTS.md", False), (".claude/notes.md", False)):
            page = worktree / name
            page.parent.mkdir(exist_ok=True)
            page.write_text("text\n")
            self.assertEqual(self.lint(page) is not None, linted, name)

    def test_cursor_matcher_covers_both_edit_tools(self):
        entry, = json.loads((HOOKS / "cursor-hooks.json").read_text())["hooks"]["postToolUse"]
        for tool in ("Write", "StrReplace"):
            self.assertRegex(tool, entry["matcher"])
        self.assertNotRegex("Read", entry["matcher"])

    def test_session_start_reads_the_project_not_the_plugin(self):
        empty = self.base / "empty"
        empty.mkdir()
        cursor = {"CURSOR_PLUGIN_ROOT": str(HOOKS.parent)}
        self.assertIsNone(self.run_hook("session-start.sh", cwd=HOOKS.parent, CURSOR_PROJECT_DIR=str(empty), **cursor))
        out = self.run_hook("session-start.sh", cwd=HOOKS.parent, CURSOR_PROJECT_DIR=str(self.repo), **cursor)
        self.assertIn("/copy-editing", out["additional_context"])
        out = self.run_hook("session-start.sh", cwd=self.repo)
        self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "SessionStart")


if __name__ == "__main__":
    unittest.main()
