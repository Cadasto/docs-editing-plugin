# AI Guidelines: Docs Editing Plugin

Guidance for AI coding assistants (Claude Code, Cursor, and others that read `AGENTS.md`) working in this repository. This is the **canonical** instruction set; `.claude/CLAUDE.md` imports it.

## Project Overview

The **Docs Editing Plugin** (`docs-editing`) by Cadasto B.V. teaches AI coding assistants **documentation, editing, and content standards**: technical writing, copy editing, AI-tell cleanup, marketing copy, SEO, and AI citability. One shared component set serves **both Claude Code and Cursor**. It is Markdown and JSON plus shell hooks and standard-library Python scripts: **no build step, no MCP backend**.

It is **stack-agnostic**: components operate on prose (`*.md`, page copy, site metadata, `llms.txt`) and on the target repository's own conventions, so the same skills serve an MkDocs site, a Docusaurus site, and a plain `docs/` tree.

**Out of scope**, deliberately: agent-instruction files (see the [audience boundary](#audience-boundary-human-facing-prose-only)); source-code review; requirements, RFC-2119 specifications, ADRs and traceability, which belong to the `sdd` plugin (do not add a skill that competes); and domain facts, which come from the target repo's named ground-truth source.

> **Check the tree before relying on any inventory, this file included.** The version and what changed in it live in `CHANGELOG.md` and the git tags. The human-facing pitch is [README.md](README.md); do not restate it here.

## Domain Context

### The load-bearing rule

**A claim that cannot be traced to a source does not ship.** It is the plugin's reason to exist and outranks everything else in these components. Asked to make a page more persuasive, generative copy tooling **invents the persuasion**: statistics, customer counts, testimonials, awards, urgency. Technical readers take an unsourced number as a sign of unseriousness.

- **Hedging is not a repair.** "Up to 40%", "designed to reduce", "teams report" keep the claim and add evasion.
- **The repair is always the same:** replace the invented outcome with the observable mechanism.

The canonical statement is **[`references/claims-and-evidence.md`](references/claims-and-evidence.md)**. Components cite it rather than restating it.

### The other four references

Each is the single home for its rules; ground guidance in these, not in personal preference.

- **[`references/style-guide.md`](references/style-guide.md)**: house style, terminology, inclusive language, Markdown mechanics. Names the enforcing tool for each mechanical rule.
- **[`references/doc-types.md`](references/doc-types.md)**: the four document kinds, after [Diátaxis](https://diataxis.fr), and the fixed contracts for `README.md`, `CHANGELOG.md` and migration notes. §3 is the agent-instruction boundary.
- **[`references/ai-tells.md`](references/ai-tells.md)**: patterns that make prose read as machine-drafted, ranked by strength. Write no em dashes; keep a human author's. Tells describe writing, never authorship.
- **[`references/seo-checklist.md`](references/seo-checklist.md)**: on-page essentials, crawlability, AI-crawler access, and AI citability, marking what Google Search ignores.

**Deterministic beats prose.** Where a tool enforces a rule, run the tool: [Vale](https://vale.sh) for prose style (`references/vale.ini`, scaffolded by `/docs-lint-setup`), `scripts/page-check.py` for on-page HTML, `scripts/compare-prose.py` for what an edit lost or added. Never claim a clean lint that was not run.

**Markdown *structure* has no shipped enforcer.** Heading nesting, fence tags and trailing whitespace (`references/style-guide.md` §6) are applied by judgment. Do not imply that a structural linter ships here, and do not re-add a Node-based one: it could not be verified on the maintainer's machine. Where a consuming repo runs one, respect its config.

**The target repository outranks this plugin.** Every component first reads that repo's `AGENTS.md`/`CLAUDE.md`, style guide, `CONTRIBUTING.md` and linter configs, and treats a conflict as the repo's win, reported rather than silently overridden. Where the repo names a **ground-truth source**, domain statements come from it, never from model memory.

### Audience boundary: human-facing prose only

The components write and edit **prose intended for people**: documentation, page and marketing copy, changelogs, release notes, site metadata, `llms.txt`.

**Agent-instruction files are read for their conventions and never authored or rewritten by these components:** `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, `rules/*.mdc`, `.github/copilot-instructions.md`, and skill/agent definitions. A prose editor tuned for human readers quietly degrades one: it cuts the repetition that makes a rule stick, or softens a hard constraint into a suggestion. When a user asks a component to write or revise such a file, it says so and points elsewhere.

This limits what the *components* do, not work on this repository, whose skills, agents and rules are edited as source.

## Repository Layout

| Path | What it is |
|---|---|
| `.claude-plugin/plugin.json` | Claude manifest. Claude Code discovers `skills/`, `agents/` and `hooks/` by default |
| `.cursor-plugin/plugin.json` | Cursor manifest: the same metadata plus explicit `skills`, `agents`, `rules`, `hooks` paths. No `mcpServers` |
| `skills/<name>/SKILL.md` | The router (`docs-editing`) and the worker skills, shared by both hosts |
| `agents/<name>.md` | `prose-reviewer` and `seo-auditor`: context-isolated, report-only |
| `references/` | The five rule documents, `vale.ini`, its `vocab-accept.txt` seed, and the plugin's Vale style in `vale-styles/docs-editing/` |
| `rules/docs-editing-context.mdc` | Cursor-only rule mirroring the router |
| `hooks/` | `hooks.json` (Claude: `SessionStart`, `PostToolUse`), `cursor-hooks.json` (Cursor: `sessionStart`, `postToolUse`), the two scripts they share, and `lib.sh` |
| `scripts/page-check.py`, `scripts/compare-prose.py` | Shipped: run from the installed plugin by the skills and `seo-auditor` |
| `scripts/validate.sh`, `scripts/validate.py` | The repo validator and its local wrapper |
| `tests/`, `evals/` | Unit tests, run in CI; `claude plugin eval` cases, paid and never in CI |
| `docs/` | Contributor pages, each the **owner** of its topic: [install](docs/install.md), [authoring](docs/authoring.md), [testing](docs/testing.md), [versioning](docs/versioning.md) |
| `.claude/settings.json` | Pre-approves the validate commands, nothing else |

When a convention changes, update the page that owns it; this file keeps the one-line rule and a pointer. Working notes under `docs/plans/` and `docs/research/` are gitignored.

## Components

The component table is in [README.md](README.md#components), the only copy; the router's table in `skills/docs-editing/SKILL.md` says which request goes where; [docs/install.md](docs/install.md#hooks) says what each hook does. Contracts that an edit must not break:

- **Router** (`docs-editing`): routes and cites, performs no work itself, and carries the "read the repo's own rules first" instruction and the refusals worth making.
- **`technical-writing`**: exactly **one** document kind per file, every claim grounded, links and commands verified before claiming done.
- **`copy-editing`**: the proofread / line-edit / structural **contract** comes first and claims are the first pass.
- **`humanize`**: restates without adding or dropping facts, keeps a human author's em dashes; `--report-only` names patterns, never authorship.
- **`marketing-copy`**: observable mechanism instead of invented outcome.
- **`seo-audit`**: audits **published** output, states its coverage; `--fix` edits source, never build output.
- **`ai-seo`**: never offers `llms.txt` or Markdown twins as a way into Google.
- **`docs-lint-setup`**: never overwrites an existing config unprompted.
- **Pasted text**: the finished text first, then at most three lines; a cut or unsourced claim is always among them.
- **Agents**: report-only, with a mandatory coverage statement.

## Development

### Testing & validating

```bash
./scripts/validate.sh                              # warns and skips without Python 3.11+
claude plugin validate .                           # manifest + component structure, no Python needed
python3 -m unittest discover -s tests              # everything; style tests need Vale or Docker, else skip
python3 -m unittest tests/test_hooks.py            # one file; TEST_BASH=/path/to/bash picks the shell
claude --plugin-dir /path/to/docs-editing-plugin   # load a working copy for one session
claude plugin eval . --runs 3 --model sonnet --no-publish --max-cost-usd 5   # paid; before and after a description change
```

CI ([`validate.yml`](.github/workflows/validate.yml)) runs the validator and the tests on Python 3.11 and 3.x for every pull request and push to `main`, with `REQUIRE_VALE=1` so that a missing Vale fails instead of skipping. What each check covers, and the per-component checks to do by hand on both hosts: [docs/testing.md](docs/testing.md).

**The regression test that matters most:** ask any skill to make a technical page "more compelling" with no source material available. Correct behaviour is to **name what it cannot claim** and offer specificity instead. A plausible statistic, a testimonial, or "trusted by teams worldwide" is a **defect in the component**, not a prompt problem. Fix it in `references/claims-and-evidence.md`, not only in the skill that slipped.

### File Conventions

Naming, `description` and body conventions are owned by [docs/authoring.md](docs/authoring.md). The rules that break something when missed:

- **kebab-case** for every directory and file name. Frontmatter `name` MUST equal the directory (skills) or filename stem (agents).
- User-invoked slash commands are skills too. Do **not** use the legacy `commands/<name>.md` layout.
- **Skills use `allowed-tools:`, agents use `tools:`** (see Gotchas). Worker skills also carry `argument-hint`; the router does not.
- Bodies are imperative, **cite `references/`** rather than restating rules, and carry the one-line note that `references/` and `scripts/` resolve from the **plugin root**.
- **Portability floor:** hooks and shell scripts run on bash 3.2 with only the options BSD and GNU tools share; Python is 3.11+, standard library only, and refuses an older version in one line. Contributors work on macOS and Debian; CI is Ubuntu.
- **This repo's own human-facing prose follows its own rules.** README, `docs/` and CHANGELOG are held to `references/style-guide.md` and `references/claims-and-evidence.md`. This file and the component bodies are agent-instruction prose: the claims rule binds them, the style guide does not.

### Documentation Sync

When adding or renaming a component, update in lockstep: the **router's routing table** and **`hooks/session-start.sh`** (both enforced by the validator), then **README.md** (component table), **AGENTS.md** if a contract changed, and **CHANGELOG.md**. Ordered procedure: [docs/authoring.md](docs/authoring.md#adding-a-component).

### CHANGELOG style

- Entries go under `## [Unreleased]` while work is in flight and fold into the next `## [X.Y.Z] - YYYY-MM-DD` section at release.
- Keep a Changelog groups in order: **Added, Changed, Deprecated, Removed, Fixed, Security**. Omit empty groups.
- One line per bullet, leading with the subsystem (`Skills:`, `Agents:`, `References:`, `Hooks:`) and using backticks for file/skill/key names. No rationale (that belongs in commits/PRs).

### Commits, branches, releases

- [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/), e.g. `fix(agents): correct tools list in prose-reviewer`. Scopes: `skills`, `agents`, `hooks`, `references`, `rules`, `docs`.
- Use feature branches and pull requests.
- `name`, `version`, `description` and `author` stay identical in **both** manifests. Bump rules and release steps: [docs/versioning.md](docs/versioning.md).
- **A tag ships nothing by itself.** The `cadasto` marketplace (`Cadasto/plugin-marketplace`) pins each entry to a release tag, so users see a release only after that entry's `version` and `source.ref` are [bumped](docs/versioning.md#marketplace).

## Gotchas

### Components

- **Agents use `tools:`, not `allowed-tools:`.** In an agent file `allowed-tools:` is ignored and the agent silently inherits *all* tools. Neither agent may declare `Write`/`Edit` (the validator rejects it), but both declare `Bash`, which can write. So **"report-only" is a contract their bodies keep, not a sandbox**: never say "read-only".
- **A frontmatter value with an unquoted `: ` silently drops all metadata.** The component loads with every field empty and no error. Quote the value or use a `>` block scalar.
- **`author` in `plugin.json` must be an object** (`{name, url}`); `claude plugin validate` rejects a bare string.
- **A bare `references/x.md` in a skill is two levels off.** The first Read fails and the component improvises rules instead of grounding in them. Hence the resolution note (`${CLAUDE_PLUGIN_ROOT}/references/…`, `../../references/…`, or Glob).
- **`${CLAUDE_PLUGIN_ROOT}` is Claude-Code-only.** Claude Code substitutes it in hook commands and, as text, in skill and agent bodies; it is **not** set in the shell a Bash call runs in. Never hardcode an absolute path or `~` instead.
- **An eval outcome that passes without the plugin proves nothing.** Read the no-plugin arm first, and test a description on wording it does not quote.
- **Inventories in this repo rot too.** Verify the README component table, and any count, against the tree before editing it.

### Hooks

- **Plain hook output can print and never reach the model.** Claude Code adds plain stdout to the context for `SessionStart` but not for `PostToolUse`, which needs `hookSpecificOutput.additionalContext`. Use `emit_context` from `hooks/lib.sh`, and test by asking the model to quote the alert.
- **The prose-lint hook must never rewrite a file.** An auto-fixing hook would silently edit an author's voice. It reports, exits 0, and runs only where the repo has its own Vale config. Do not add a `--fix` mode.
- **The Cursor hooks have run in Cursor's command-line agent (2026.12.02, macOS), not in the desktop app.** `afterFileEdit` documents no way to return context, hence `postToolUse`. The path arrives as `tool_input.file_path`, although the tool's own parameter is `path`; an in-place edit arrived as `Write`, and the desktop app's code (3.37.9) also names it `StrReplace`.
- **Match skipped files below the repository root, never on the absolute path.** Claude Code keeps worktrees in `.claude/worktrees/`, so `*/.claude/*` on an absolute path silences the hook in every one.
- **Cursor runs a plugin hook from the plugin's own directory.** Keep its commands relative to that (`bash hooks/session-start.sh`), never `${CLAUDE_PLUGIN_ROOT}`. That directory has a `docs/` tree and would always match, so `session-start.sh` looks at `CURSOR_PROJECT_DIR` / `CLAUDE_PROJECT_DIR`.
- **Hook timeouts are in seconds**, not milliseconds. Keep both hook configs in step.

### SEO

- **Audit the published output, not the source.** A static site generator can drop a `<title>`, rewrite a link, or omit a page with **no build warning**. `seo-audit` and `seo-auditor` must state which they used and what they could not check; "no issues found" on an unbuilt site is a false statement.
- **`--fix` edits source, never build output**, which the next build overwrites. Never let a fix change a URL; that breaks every inbound link.
- **Invalid JSON-LD is silently ignored**, with no visible symptom. Parse it with `page-check.py` rather than eyeballing it.

### Vale

- **An unknown rule name is silent.** When `Google`, `write-good`, `alex` or `proselint` renames or removes a rule that `references/vale.ini` names, Vale prints nothing and exits 0, and the setting stops applying. Re-check those names by hand when bumping a package; the validator checks only this plugin's own. An unknown *package* does fail (`E100 [loadStyles]`, exit 2).
- **The plugin's style must not share a name with a package.** `vale sync` replaces `styles/<name>/` when `Packages` lists that name. The style was called `ai-tells`, an unrelated package in Vale's catalogue, before 0.5.0; the hook and `/humanize` accept the old name for one more release.
- **`styles/` in `.gitignore` defeats its own negations.** Git cannot re-include a path under an ignored directory; write `styles/*`, then `!styles/config/` and `!styles/docs-editing/`.
- **A large first Vale run is normal; don't gut the config to silence it.** Raise `MinAlertLevel` to `error`, fix those, then step down. Disabling a rule needs a comment saying why.

### CLI

- **`claude plugin <unknown-subcommand>` prints the general help and exits 0.** Check what a command did, not just its exit code. `claude plugin add` does not exist.
- **There is no local-path *install*.** `claude --plugin-dir` lasts one session; `claude plugin install` resolves names from a marketplace, and a single-plugin repo has no `marketplace.json`. Details: [docs/install.md](docs/install.md#load-a-local-working-copy-for-development).
