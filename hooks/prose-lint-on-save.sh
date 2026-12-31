#!/usr/bin/env bash
# Post-edit hook (Claude Code PostToolUse, Cursor postToolUse): lint the Markdown file the
# assistant just edited and hand the alerts back to the model.
#
# Advisory: it REPORTS, it never rewrites. Prose is not mechanically formattable the way
# source code is, so an auto-fixing hook would silently edit an author's voice. For the same
# reason suggestion-level alerts (dashes, staged contrasts) are left out: those are judgement
# calls, and a model handed one tends to "fix" the author's sentence.
#
# Opt-in: runs only when the repo carries its own Vale config (.vale.ini or _vale.ini).
# Scaffold one with /docs-lint-setup. Silent when Vale is not installed. ALWAYS exits 0, so it
# can never block an edit.
set -u

# shellcheck source=hooks/lib.sh
. "$(cd "$(dirname "$0")" && pwd)/lib.sh"

MAX_LINES=10   # keeps the hook's contribution to the context window bounded

[ -t 0 ] && exit 0             # both hosts pipe the event as JSON; run by hand, do nothing
payload="$(cat)"
f="$(printf '%s' "$payload" \
      | grep -oE '"file_?[Pp]ath"[[:space:]]*:[[:space:]]*"[^"]+"' \
      | head -n1 \
      | sed -E 's/.*"([^"]+)"$/\1/')"

case "$f" in *.md|*.mdx|*.markdown) ;; *) exit 0 ;; esac
case "$f" in /*) ;; *) f="${CURSOR_PROJECT_DIR:-${CLAUDE_PROJECT_DIR:-$PWD}}/$f" ;; esac
[ -f "$f" ] || exit 0
command -v vale >/dev/null 2>&1 || exit 0

# Find the config by walking up from the file, not from the current directory: a session can
# start in a subdirectory, and Cursor runs plugin hooks from the plugin's own folder. Stop at
# the repository root, so a config above it never opts a repo in.
root="$(cd "$(dirname "$f")" && pwd)" || exit 0
f="$root/$(basename "$f")"
while :; do
  { [ -f "$root/.vale.ini" ] || [ -f "$root/_vale.ini" ]; } && break
  { [ -e "$root/.git" ] || [ "$root" = / ]; } && exit 0
  root="$(dirname "$root")"
done
cd "$root" || exit 0
rel="${f#"$root"/}"

# Agent-instruction files address a model, not a reader: never prose-edited (doc-types.md §3).
# Match below the root only: Claude Code keeps its worktrees in .claude/worktrees/.
case "/$rel" in
  */AGENTS.md|*/CLAUDE.md|*/CLAUDE.local.md|*/GEMINI.md|*/SKILL.md) exit 0 ;;
  */copilot-instructions.md|*/.claude/*|*/.cursor/*) exit 0 ;;
  */agents/*)   # agent definitions sit beside a plugin manifest; docs/agents/ is documentation
    plugin="${f%/agents/*}"
    { [ -d "$plugin/.claude-plugin" ] || [ -d "$plugin/.cursor-plugin" ]; } && exit 0 ;;
esac

# Two runs, errors first. A single run with --filter on the level would ignore the levels
# .vale.ini sets itself. `ai-tells` is this plugin's style name before 0.5.0.
errors="$(vale --output=line --minAlertLevel=error "$rel" 2>&1)"
if [ $? -gt 1 ]; then
  emit_context PostToolUse "Vale could not lint $rel, so it is unchecked. Usually the style packages are missing: run \`vale sync\`, then \`vale $rel\` to see the error."
  exit 0
fi
tells="$(vale --output=line --minAlertLevel=warning \
         --filter='.Name matches "^(docs-editing|ai-tells)[.]"' "$rel" 2>/dev/null)"

all="$(printf '%s\n%s\n' "$errors" "$tells" | awk 'NF && !seen[$0]++')"
[ -n "$all" ] || exit 0
count="$(printf '%s\n' "$all" | wc -l)"; count=$((count))
shown="$(printf '%s\n' "$all" | head -n "$MAX_LINES")"
[ "$count" -gt "$MAX_LINES" ] && shown="$shown
(and $((count - MAX_LINES)) more: run vale $rel)"

emit_context PostToolUse "Prose lint for $rel (Vale errors and AI-tell warnings; advisory, nothing was rewritten):
$shown
Fix only wording you wrote in this edit. Leave the author's sentences, quotations and code alone, never drop a qualifier that makes a claim accurate, and let an alert stand when it is wrong."
exit 0
