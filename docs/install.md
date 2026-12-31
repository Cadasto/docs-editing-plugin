# Installing the Docs Editing Plugin

This page is for anyone installing, updating, or loading a working copy of the plugin on [Claude Code](https://docs.claude.com/en/docs/claude-code/plugins) (`.claude-plugin/`) or [Cursor](https://docs.grok.com/build/agents-window/plugins) (`.cursor-plugin/`), and for setting up the optional Vale toolchain. Both hosts share the skill, agent, and reference content; only the manifests, the hook configs, and the Cursor-only rule in `rules/` differ. The plugin is Markdown and JSON plus shell hooks and two Python scripts, with no build step and **no MCP server** to wire up.

## Claude Code

### Install (from the Cadasto marketplace)

```text
/plugin marketplace add Cadasto/plugin-marketplace
/plugin install docs-editing@cadasto
```

The marketplace name is `cadasto`, so the plugin is addressed as `docs-editing@cadasto`.

### Load a local working copy (for development)

```bash
claude --plugin-dir /path/to/docs-editing-plugin
```

`--plugin-dir` loads the plugin from disk for **that session only**, which makes it the right tool for dogfooding an unreleased working copy. It is repeatable (`--plugin-dir A --plugin-dir B`) and also accepts a `.zip`.

**`claude plugin add` does not exist.** `claude plugin install` resolves names from a configured marketplace, not filesystem paths, and `claude plugin marketplace add <path>` expects a marketplace manifest (`.claude-plugin/marketplace.json`), which a single-plugin repository like this one does not have. For a persistent install, use the marketplace.

Combine `--plugin-dir` with a subcommand to inspect a working copy without installing it:

```bash
claude --plugin-dir /path/to/docs-editing-plugin plugin details docs-editing
```

### Inspect / update

```bash
claude plugin validate .                # manifest + component structure
claude plugin details docs-editing      # component inventory + projected token cost
```

```text
/plugin marketplace update cadasto
/plugin update docs-editing
```

Restart the session for an update to take effect.

## Cursor

Add this repository as a plugin (Cursor **Settings → Plugins**, via Git URL or local path). The repo root contains `.cursor-plugin/plugin.json`, which declares the `skills`, `agents`, `rules`, and `hooks` paths. After changing content locally, reload or reinstall the plugin so Cursor picks it up.

> The Cursor hook wiring uses the `sessionStart` and `postToolUse` events, because [Cursor's hook documentation](https://docs.grok.com/build/agents-window/hooks) lets those two return `additional_context` to the model. Both hooks were run in the Cursor command-line agent 2026.12.02 on macOS, and the model quoted their output. They have **not been run in the Cursor desktop app**. If your version names its edit tool or the file path differently, adjust the `matcher` in `hooks/cursor-hooks.json` and the path extraction in `hooks/prose-lint-on-save.sh`.

## Host toolchain (optional but recommended)

The plugin installs and its skills work with no tooling at all. One prose linter, Vale, makes the mechanical half of the house style machine-enforced rather than a reviewer's problem:

| Tool | Owns | Install |
|---|---|---|
| **[Vale](https://vale.sh)** | Prose style: voice, hedges, weasel words, condescension, terminology | A [release binary](https://github.com/vale-cli/vale/releases) or `brew install vale` |

Vale checks **prose**, not Markdown structure. Heading nesting, fence language tags, and trailing whitespace are conventions applied by judgment (`references/style-guide.md` §6); this plugin ships no structural linter. Where a repo already runs one, the skills respect its config.

Run `/docs-lint-setup` in a repository to scaffold `.vale.ini` from the plugin's reference config, seed the Vale vocabulary, copy the `docs-editing` style, and gitignore the downloaded style packages. Then:

```bash
vale sync                      # download the style packages named in .vale.ini
vale .
vale --minAlertLevel=error .    # errors only -- the triage baseline
```

Vale exits `0` clean, `1` on findings, `2` on a config error. Prefer the [release binaries](https://github.com/vale-cli/vale/releases); `go install` currently fails to build.

If you set Vale up with a plugin version before 0.5.0, the style is called `ai-tells` in your repository. It keeps working, and the hook still reads it, but that name belongs to [another package](https://github.com/tbhb/vale-ai-tells) in Vale's catalogue. Run `/docs-lint-setup` to rename it.

Without Vale the skills still apply the standards by judgment, and the prose-lint hook stays silent.

The two scripts in `scripts/` (`page-check.py`, `compare-prose.py`) need **Python 3.11 or newer** and nothing else. macOS ships 3.9 as `/usr/bin/python3`, on which they stop with a one-line message; the skills then check by hand and say so.

`ai-seo` and `seo-audit` audit the **published** output, so they use `WebFetch` (or `curl`) against a deployed URL, or read a built output directory. Neither needs a network connection to give source-level findings, but both label such findings as unverified against the published output.

## Hooks

Two host-agnostic hooks ship (Claude `hooks/hooks.json`, Cursor `hooks/cursor-hooks.json`):

- **`session-start.sh`**: on session start, detects a docs/content workspace (a generated-site config, a prose-linter config, or a `docs/`, `pages/`, or `content/` tree containing Markdown) and gives the assistant one context line plus the available skill and agent surface. A bare `README.md` deliberately does not count, or the hook would fire in every repository.
- **`prose-lint-on-save.sh`**: after an edit to a `.md`, `.mdx`, or `.markdown` file (Claude `PostToolUse` on `Write`/`Edit`; Cursor `postToolUse` on `Write`/`StrReplace`), runs `vale` on that one file and gives the assistant the errors, plus the `docs-editing` style's warnings. Suggestions are left out, because an assistant told about every dash tends to edit the author's sentence.

  The hook is **advisory and never rewrites the file**: prose cannot be formatted mechanically the way source code can, so an auto-fixing save hook would silently edit an author's voice. It is also **opt-in**, running only when the repository carries its own `.vale.ini` (or `_vale.ini`), so a repo that has not asked for prose linting sees nothing. It skips agent-instruction files: `AGENTS.md`, `CLAUDE.md`, `SKILL.md`, anything in the repository's `.claude/` or `.cursor/`, and an `agents/` directory beside a plugin manifest. If Vale itself fails, usually because `vale sync` has not been run, it says so. Its output is capped at ten alerts, and it always exits 0, so it never blocks an edit.
