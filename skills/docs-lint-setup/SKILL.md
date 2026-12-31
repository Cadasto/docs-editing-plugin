---
name: docs-lint-setup
description: Use when asked to "set up Vale", "add prose linting", "bootstrap the docs linter", "add a prose-lint CI job", "lint for AI tells", or "why is Vale so noisy?". Writes .vale.ini, seeds the vocabulary, adds the docs-editing style; never overwrites an existing config unprompted.
argument-hint: "[target dir] [--ci] [--force]"
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# docs-lint-setup: scaffold Vale

Scaffold prose linting into **$ARGUMENTS** (default: the repo root).

> **`references/…` and `scripts/…` paths resolve from the plugin root**, two levels up from this skill, not under it: `${CLAUDE_PLUGIN_ROOT}/references/…` on Claude Code, `../../references/…` relative, or Glob for the installed copy.

**[Vale](https://vale.sh)** is the enforcing tool for the mechanical half of `references/style-guide.md`: voice, hedges, weasel words, condescension, terminology. Config: `references/vale.ini` → `.vale.ini`.

Vale checks **prose**, not Markdown structure. Heading nesting, fence language tags, and trailing whitespace are conventions applied by judgment here (`references/style-guide.md` §6); this plugin ships no structural linter. Where a repo already runs one, respect its config and do not replace it.

## Procedure

1. **Look before writing.** Check for an existing `.vale.ini` or `_vale.ini`.
   - **Present** → do **not** overwrite. Read it, report what it already covers, and offer a diff of what the reference config would add, including the `docs-editing` style if it is missing. Apply only with `--force` or explicit confirmation. A repo's own config always wins.
   - **Present, with an `ai-tells` style copied from this plugin before 0.5.0** → offer the rename (see [Renaming an older setup](#renaming-an-older-setup)).
   - **Absent** → continue.

2. **Copy the reference config**, resolving it host-agnostically:

   ```bash
   cp "${CLAUDE_PLUGIN_ROOT}/references/vale.ini" .vale.ini
   ```

3. **Seed the vocabulary.** The directory name must match the config's `Vocab` value. The shipped default is `Project`; rename both together if the repo prefers its own name:

   ```bash
   VOCAB=Project   # must equal `Vocab =` in .vale.ini
   mkdir -p "styles/config/vocabularies/$VOCAB"
   cp "${CLAUDE_PLUGIN_ROOT}/references/vocab-accept.txt" "styles/config/vocabularies/$VOCAB/accept.txt"
   touch "styles/config/vocabularies/$VOCAB/reject.txt"
   ```

   A `Vocab` with no matching directory is a **hard error on the next lint**: `E100 [vocab] … vocabulary not found`, exit 2. `vale sync` does *not* catch it: it reports success and exits 0, so the config looks healthy until someone lints.

   **Copy the seed rather than creating an empty file.** `Vale.Spelling` uses a general dictionary, so an empty `accept.txt` buries every real style finding under jargon false positives: `repo`, `config`, `frontmatter`, `validator`. On this plugin's own tree that was 190 spelling alerts, against 11 once seeded. It does not need British and American spellings: Vale's dictionary accepts both.

   Then **append the repo's own terms** (product names, domain vocabulary, and cited proper nouns), taken from prose already in the repo; do not invent terms. This is also what keeps naming fixed per `references/style-guide.md` §3. `reject.txt` holds banned vocabulary, so the linter catches marketing words instead of a reviewer.

4. **Copy the `docs-editing` style.** It ships with the plugin, not as a downloadable package, so `vale sync` never fetches it (and leaves it in place):

   ```bash
   mkdir -p styles/docs-editing
   cp "${CLAUDE_PLUGIN_ROOT}/references/vale-styles/docs-editing/"*.yml styles/docs-editing/
   ```

   The reference config already lists it in `BasedOnStyles`; a style named there with no directory is a hard error on the next lint (`E100 [loadStyles]`, exit 2). What the rules flag and why the dash rule is only a suggestion: `references/ai-tells.md` and `references/claims-and-evidence.md`.

5. **Gitignore the downloaded styles.** `StylesPath = styles` holds downloadable packages, not source:

   ```gitignore
   styles/*
   !styles/config/
   !styles/docs-editing/
   ```

   The negations keep the vocabulary and the `docs-editing` style tracked, because both *are* source. Write `styles/*`, not `styles/`: git cannot re-include anything under a directory that is itself ignored, so with `styles/` the negations do nothing and a fresh clone fails to lint. Confirm it: `git add --dry-run styles` must list the vocabulary and the style. Change an existing `styles/` line too.

6. **Sync and run.** Report the real output; never claim a clean run that was not observed.

   ```bash
   vale sync                      # download the packages named in .vale.ini
   vale .                         # lint
   vale --minAlertLevel=error .   # errors only
   ```

   Vale exits `0` clean, `1` on findings, `2` on a config error. If Vale is not installed, say so and stop after writing the config; do not report a passing lint. Install via the release binary from <https://github.com/vale-cli/vale/releases> (`go install` fails to build).

7. **Expect a loud first run, and do not gut the config to quiet it.** Triage in order: `--minAlertLevel=error` for a shippable baseline, fix those, then step down to `warning` and `suggestion`. Disable a rule only when it is genuinely wrong for the repo, with a comment saying why, as the reference config does.

   The reference config already turns off the rules that contradict the house style or repeat another rule, `write-good.E-Prime` among them; an older or hand-written config may still have them on. Note that `Vale.Spelling` noise means the vocabulary is not seeded yet: fix it in step 3 rather than by disabling the rule, which is a genuine check.

8. **CI, with `--ci`.** Add a job running `vale --minAlertLevel=error` on pull requests. Match the repo's existing workflow style; pin the Vale version. Do not gate on the pre-existing backlog; scope to changed files, or land the baseline first.

## Renaming an older setup

Before 0.5.0 the style was called `ai-tells`, the name of an [unrelated package](https://github.com/tbhb/vale-ai-tells) in Vale's catalogue. An old setup keeps working until someone adds that package to `Packages`; `vale sync` then replaces the plugin's rules. To rename, with the user's agreement:

1. Check whose rules are there: this plugin's files are lowercase (`em-dash.yml`). If `Packages` lists `ai-tells`, the repo uses the other package on purpose; leave it and add `docs-editing` beside it.
2. `git mv styles/ai-tells styles/docs-editing`, or a plain `mv` if untracked, then copy the current rules over it (step 4).
3. In `.vale.ini`, change `ai-tells` to `docs-editing` in `BasedOnStyles` and in every `ai-tells.<rule>` line. Vale ignores an unknown rule name **silently**, so a missed line stops applying with no warning.
4. Change `<!-- vale ai-tells… -->` comments in the pages the same way, and any CI `--filter` that names the style.
5. Fix the `.gitignore` lines (step 5) and run `vale .`.

## Report

State: whether the config was written or skipped and why, whether the vocabulary directory was seeded, whether the `docs-editing` style was copied, whether `git add --dry-run styles` lists both, whether Vale is installed, the **actual** first-run alert counts by severity, and the recommended triage order.

## Hand off

What the rules mean and how to apply them → `copy-editing` (editing) or `technical-writing` (authoring); the rules themselves → `references/style-guide.md`.
