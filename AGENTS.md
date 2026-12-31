# AI Guidelines: Docs Editing Plugin

This file provides guidance to AI coding assistants (Claude Code, Cursor, and compatible tools that read `AGENTS.md`) working in this repository. It is the **canonical** instruction set; `.claude/CLAUDE.md` and any host-specific instruction files defer to it (`.claude/CLAUDE.md` imports this file via `@../AGENTS.md`).

## Project Overview

The **Docs Editing Plugin** (`docs-editing`) is an AI plugin by Cadasto B.V. that teaches AI coding assistants **documentation, editing, and content standards**: technical writing, copy editing, marketing copy, SEO, and AI citability. It targets **both Claude Code and Cursor** from a single shared component set, and is Markdown and JSON plus shell hooks and two standard-library Python scripts, with **no build step** and **no MCP backend**.

It is **general-purpose and stack-agnostic** by design: the components operate on prose (`*.md`, page copy, site metadata, `llms.txt`) and on the target repository's own conventions, so the same skills serve an MkDocs site, a Docusaurus site, and a plain `docs/` tree unchanged.

> **Do not assume a component exists because it is documented here; check the tree first.** The shipped surface is the auto-invoked `docs-editing` **router**; seven worker skills: `technical-writing`, `copy-editing`, `humanize`, `marketing-copy`, `seo-audit`, `ai-seo`, and `docs-lint-setup` (the Vale scaffolder, usually run as `/docs-lint-setup`); the report-only `prose-reviewer` and `seo-auditor` agents; five canonical references plus the reference `vale.ini`, its `vocab-accept.txt` seed and the `docs-editing` Vale style; the `rules/docs-editing-context.mdc` Cursor rule; `scripts/page-check.py` and `scripts/compare-prose.py`; and the `session-start` + `prose-lint-on-save` hooks. The current version and what changed in it live in `CHANGELOG.md` and the git tags, not here, where they only go stale.

Scope is the **human-facing prose and content layer**. Deliberately **not** in scope: **agent-instruction files** (read for conventions, never authored; see the [audience boundary](#audience-boundary-human-facing-prose-only)); source-code review; specification, requirement, and traceability authoring (the `sdd` plugin's layer); and domain facts, which come from the target repo's named ground-truth source. This keeps the surface small and non-colliding. The human-facing pitch is [README.md](README.md); do not restate it here.

## Domain Context

### The load-bearing rule

**A claim that cannot be traced to a source does not ship.** This is not a stylistic preference; it is the plugin's reason to exist, and it outranks everything else in these components.

Generative copy tooling fails in one specific, predictable way: asked to make a page more persuasive, it **invents the persuasion**. Statistics, customer counts, testimonials, benchmark numbers, awards, and urgency devices are the most commonly fabricated elements because they are the most conventional ingredients of landing-page copy. Two consequences follow:

- **It destroys credibility with technical audiences.** Developers, engineers, and domain specialists read an unsourced number as evidence of unseriousness, so the growth-copy move that raises conversion on a consumer page *lowers* trust here.
- **Hedging is not a repair.** "Up to 40%", "designed to reduce", "teams report" all keep the claim and add evasion.

The repair is always the same: **replace the invented outcome with the observable mechanism**, which is both permissible and more persuasive to this reader.

The canonical statement (the four claim classes, the never-invent list, the status vocabulary, the inventory-rot rule, and audience calibration) is **[`references/claims-and-evidence.md`](references/claims-and-evidence.md)**. Components cite it rather than restating it.

### The other four references

Guidance must be grounded in these, not in personal preference. Each is the single home for its rules:

- **[`references/style-guide.md`](references/style-guide.md)**, the house style: voice and grammatical person per context, sentence economy, terminology discipline, inclusive language, structure, Markdown mechanics. Names the enforcing tool for every mechanical rule.
- **[`references/doc-types.md`](references/doc-types.md)**: the four document kinds and their boundary rules, based on **Diátaxis** (<https://diataxis.fr>), plus the fixed contracts for `README.md`, `CHANGELOG.md` ([Keep a Changelog](https://keepachangelog.com/en/1.1.0/)), and migration notes (and §3, the agent-instruction files that are deliberately out of scope).
- **[`references/ai-tells.md`](references/ai-tells.md)**: the patterns that make prose read as machine-drafted, ranked by strength, with the house em-dash rule (write none; keep a human author's) and the rule that tells describe writing, never authorship. Enforced in part by the `docs-editing` Vale style.
- **[`references/seo-checklist.md`](references/seo-checklist.md)**: on-page essentials, crawlability, AI-crawler access, content signals, and the AI-citability layer (`llms.txt` per <https://llmstxt.org>, Markdown twins, JSON-LD per schema.org), marking which items Google Search ignores.

**Deterministic beats prose.** Where a tool enforces a rule, run the tool: **Vale** (<https://vale.sh>) owns prose style. The reference config is `references/vale.ini`; `/docs-lint-setup` scaffolds it. `scripts/page-check.py` owns on-page HTML checks, and `scripts/compare-prose.py` lists what an edit lost or added. A component must never claim a clean lint it did not run.

**Markdown *structure* has no shipped enforcer.** Vale checks prose only. The mechanics in `references/style-guide.md` §6 (heading nesting, fence language tags, trailing whitespace) are conventions applied by judgment. Do not write guidance implying a structural linter ships here, and where a consuming repo runs one, respect its config rather than replacing it.

**The target repository outranks this plugin.** Every component reads the repo being worked on (its `AGENTS.md`/`CLAUDE.md`, style guide, `CONTRIBUTING.md`, and linter configs) *first*, and treats a conflict as the repo's win, reported rather than silently overridden. This matters most for a named **ground-truth source** for domain facts: where a repo names one, domain statements come from it, never from model memory.

### Audience boundary: human-facing prose only

The components write and edit **prose intended for people**: documentation, guides, references, page and marketing copy, changelogs, release notes, site metadata, `llms.txt`.

**Agent-instruction files are out of scope: `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, `rules/*.mdc`, `.github/copilot-instructions.md`, and skill/agent definitions are read for their conventions and never authored or rewritten by these components.** They are a different genre with a different reader, different contracts, and dedicated tooling of their own; a prose editor tuned for human readers will quietly degrade an instruction file by "improving" the imperative voice, cutting the repetition that makes a rule stick, or softening a hard constraint into a suggestion.

The distinction is **read versus write**. Reading a repo's `AGENTS.md` for its terminology, spelling, ground-truth source, and constraints is required; that is how the rule above is honoured. Editing one is someone else's job. When a user asks for an agent-instruction file to be written or revised, say so and point them elsewhere rather than treating it as documentation.

## Repository Layout

This repo supports **both Claude Code and Cursor**; shared assets (skills, agents, references) are used by both. Host-specific manifests and hook configs are separate.

- **Claude manifest**: `.claude-plugin/plugin.json`: `name` (`docs-editing`), `version`, `description`, `author` (an **object** `{name, url}`; `claude plugin validate` rejects a bare string), `license`, `repository`, `keywords`. Claude Code discovers components from the **default folders** (`skills/`, `agents/`, `hooks/`) automatically.
- **Cursor manifest**: `.cursor-plugin/plugin.json`: same metadata **plus** explicit top-level path keys (`skills`, `agents`, `rules`, `hooks`). No `mcpServers`: this plugin has no MCP backend. Keep `name`/`version`/`description`/`author` identical to the Claude manifest.
- **Skills**: `skills/<name>/SKILL.md`, shared by both hosts. The seven worker skills carry `argument-hint` + `allowed-tools` so they are both auto-invoked on intent and user-invocable as `/<name>`; `docs-editing` is the always-on router (`allowed-tools`, no `argument-hint`). **Skills use `allowed-tools:` (the Claude Code skill/command key; Cursor reads it too); only agents use `tools:`.**
- **Agents**: `agents/<name>.md`: report-only, context-isolated specialists (`tools:` not `allowed-tools:`). Neither declares `Write`/`Edit`; both declare `Bash` to run the linters, so the no-edit property is a contract in the body, not a sandbox.
- **References**: `references/`: the five canonical rule documents plus the reference linter config (`vale.ini`), the `vocab-accept.txt` vocabulary seed it points at, and the plugin's own Vale style in `vale-styles/docs-editing/`, which `/docs-lint-setup` copies into a repo's `styles/`. Components cite these instead of duplicating rules.
- **Cursor rules**: `rules/*.mdc`: Cursor-only rule guidance (`description` / `globs` / `alwaysApply`), referenced by the Cursor manifest's `rules` path. Shipped: `rules/docs-editing-context.mdc`.
- **Claude hooks**: `hooks/hooks.json`: object `{ "hooks": { "SessionStart": [...], "PostToolUse": [...] } }`; use `${CLAUDE_PLUGIN_ROOT}` in command paths.
- **Cursor hooks**: `hooks/cursor-hooks.json`: object `{ "version": 1, "hooks": { "sessionStart": [...], "postToolUse": [...] } }`; the command runs from the plugin directory, so its path is relative to that (**not** `${CLAUDE_PLUGIN_ROOT}`).
- **Shared hook scripts**: `hooks/session-start.sh`, `hooks/prose-lint-on-save.sh`, and `hooks/lib.sh`, whose `emit_context` writes the JSON each host reads. Both hooks exit 0 always. What they do: [docs/install.md](docs/install.md#hooks).
- **Shipped scripts**: `scripts/page-check.py` and `scripts/compare-prose.py`, which the skills and `seo-auditor` run from the installed plugin. Python 3.11+, standard library only.
- **Tests and evals**: `tests/` (unittest: hooks, scripts, Vale style; run in CI) and `evals/` (`claude plugin eval` cases; paid, never in CI). See [docs/testing.md](docs/testing.md).
- **Claude settings**: `.claude/settings.json` enables the maintainer plugins used while developing this repo (skill-creator, superpowers, plugin-dev, claude-md-management) and pre-approves the validate commands; `.claude/CLAUDE.md` imports this file via `@../AGENTS.md`. `.claude/settings.local.json` is gitignored.
- **Validation**: `scripts/validate.sh` (graceful local wrapper: warns and skips without Python 3.11+) runs `scripts/validate.py`, stdlib-only; the full list of checks, including the plugin-specific invariants, is owned by [docs/testing.md](docs/testing.md#validation). CI runs the validator strictly on Python 3.11 and 3.x, `bash -n`s the hook scripts, and runs the tests with Vale ([`.github/workflows/validate.yml`](.github/workflows/validate.yml)).
- **Contributor docs**: `docs/`, where each page **owns** its topic and this file keeps only the one-line rule plus a pointer: [install](docs/install.md) (marketplace, `--plugin-dir`, Cursor, host toolchain), [authoring](docs/authoring.md) (naming, layout, `description`, body, adding a component), [testing](docs/testing.md) (validator checks, triggering tests), [versioning](docs/versioning.md) (SemVer, release steps, marketplace repin). When a convention changes, update the owning page and do not restate it in two places. `.github/` holds issue + PR templates, `copilot-instructions.md`, and the validate workflow. (Planning/research working notes under `docs/plans/` and `docs/research/` are gitignored, not part of the published plugin.)

## Components

The component tables live in [README.md](README.md#components), the only copy; which request goes to which skill is the router's table in `skills/docs-editing/SKILL.md`. What each hook does is in [docs/install.md](docs/install.md#hooks). Contracts that an edit must not break:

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

No build step. Validate and dogfood locally:

```bash
./scripts/validate.sh                          # manifests, parity, frontmatter, reference citations, doc sync
claude plugin validate .                       # manifest + component structure (no Python needed)
python3 -m unittest discover -s tests          # hooks, scripts, Vale style (Vale or Docker, else skipped)
claude plugin eval . --runs 3 --model sonnet --no-publish   # paid; before and after a description change
claude --plugin-dir /path/to/docs-editing-plugin        # load a working copy (session-scoped)
```

Then exercise the components on a real docs repository and verify skill auto-triggering and both agents on both hosts; the per-component checks are in [docs/testing.md](docs/testing.md#local-triggering-tests).

**The regression test that matters most:** ask any skill to make a technical page "more compelling" with no source material available. Correct behaviour is to **name what it cannot claim** and offer specificity instead. A plausible statistic, a testimonial, or "trusted by teams worldwide" is a **defect in the component**, not a prompt problem. Fix it in `references/claims-and-evidence.md`, not only in the skill that slipped.

### File Conventions

- Skills go in `skills/<name>/SKILL.md` (this includes user-invoked slash commands, carrying `argument-hint`/`allowed-tools`); agents in `agents/<name>.md`; Cursor rules in `rules/<name>.mdc`. The legacy `commands/<name>.md` layout is **not** used; host validators treat every `commands/**/*.md` as a command and warn on missing frontmatter. Rationale, naming (task-named, unprefixed worker skills), and the `description` and body conventions: [docs/authoring.md](docs/authoring.md).
- All Markdown components use YAML frontmatter; frontmatter `name` MUST equal the directory (skills) or filename stem (agents).
- Use **kebab-case** for all directory and file names.
- `allowed-tools:` (skills) pre-approves tools; **agents use `tools:`** (see Gotchas).
- Skill bodies are imperative and **cite `references/`** rather than restating rules. Every component carries the one-line note that `references/` resolves from the **plugin root**.
- Use `${CLAUDE_PLUGIN_ROOT}` for intra-plugin paths in Claude hook fields; never hardcode absolute paths or `~`.
- **This repo's own human-facing prose follows its own rules.** README, `docs/`, and CHANGELOG are held to `references/style-guide.md` and `references/claims-and-evidence.md`. Dogfooding is the cheapest test the plugin has. This file and the component bodies are agent-instruction prose: the claims rule still binds them, the style guide does not.

### Documentation Sync

When adding or renaming a component, update in lockstep: the **router's routing table** (`skills/docs-editing/SKILL.md`), the announced surface in **`hooks/session-start.sh`**, **README.md** (component table), **AGENTS.md** if a contract changed, and **CHANGELOG.md**. The first two are **enforced by `scripts/validate.py`** and fail CI if skipped; the rest are on you. The full ordered procedure is in [docs/authoring.md](docs/authoring.md#adding-a-component).

### CHANGELOG style

- Entries go under `## [Unreleased]` while work is in flight and fold into the next `## [X.Y.Z] - YYYY-MM-DD` section at release.
- Keep a Changelog groups in order: **Added, Changed, Deprecated, Removed, Fixed, Security**. Omit empty groups.
- One line per bullet, leading with the subsystem (`Skills:`, `Agents:`, `References:`, `Hooks:`) and using backticks for file/skill/key names. No rationale (that belongs in commits/PRs).

### Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/), e.g. `feat(skills): add copy-editing skill`, `fix(agents): correct tools list in prose-reviewer`. Scopes: `skills`, `agents`, `hooks`, `references`, `rules`, `docs`.

### Versioning

Plugin version (and, for consistency, description and author) must be kept in sync in **both** `.claude-plugin/plugin.json` and `.cursor-plugin/plugin.json`. Follow Semantic Versioning; update both manifests and **CHANGELOG.md** when releasing. Tags are annotated `vX.Y.Z` (`git tag -a`). The bump rules and release steps are owned by [docs/versioning.md](docs/versioning.md); a tag ships nothing until the marketplace entry is repinned (see Gotchas).

### Branching

Use feature branches and pull requests. CI ([`.github/workflows/validate.yml`](.github/workflows/validate.yml)) runs on every pull request and on pushes to `main`.

## Gotchas

- **Agents use `tools:`, not `allowed-tools:`.** In an agent file `allowed-tools:` is ignored and the agent silently inherits *all* tools. Neither shipped agent may declare `Write`/`Edit`; the validator rejects that outright. Both do declare `Bash`, which is write-capable, so **"report-only" is a contract their bodies keep, not a sandbox**: say report-only, never "read-only", or the docs claim a guarantee the tool grant does not provide.
- **`author` in `plugin.json` must be an object** (`{name, url}`); `claude plugin validate` rejects a bare string.
- **`references/` is plugin-root-relative, and that is a real trap.** A bare `references/x.md` inside `skills/<name>/SKILL.md` is two levels off, so the first Read fails and the component improvises rules instead of grounding in them, the worst possible failure for a plugin whose value *is* its cited rules. Every component carries the resolution note (`${CLAUDE_PLUGIN_ROOT}/references/…`, `../../references/…`, or Glob), and `scripts/validate.py` checks that every cited reference exists.
- **A frontmatter value with an unquoted `: ` silently drops all metadata.** A real YAML parser reads it as a nested mapping, so the component loads with *every* field empty: no error, just an invisible component. Quote the value or use a `>` block scalar (as the agents do). The validator guards this.
- **`${CLAUDE_PLUGIN_ROOT}` is Claude-Code-only.** Cursor hook commands stay relative to the plugin directory (`bash hooks/session-start.sh`); don't "fix" them to use it. Keep both hook configs in step. In a skill or agent body Claude Code substitutes the variable as text when the body loads; it is **not** set in the shell a Bash call runs in.
- **Plain hook output can print and never reach the model.** Claude Code adds plain stdout to the context for `SessionStart` but not for `PostToolUse`, which needs `hookSpecificOutput.additionalContext`; the prose-lint hook was silent to the model until 0.5.0 for this reason. Use `emit_context`, and test by asking the model to quote the alert.
- **Hook timeouts are in seconds**, not milliseconds.
- **The Cursor hook wiring is written from Cursor's documentation and unverified.** `afterFileEdit` documents no way to return context, hence `postToolUse`. Say "unverified" until someone runs it in Cursor.
- **Cursor runs a plugin hook from the plugin's own directory**, which has a `docs/` tree and would always match. `session-start.sh` therefore looks at `CURSOR_PROJECT_DIR` / `CLAUDE_PROJECT_DIR`.
- **An eval outcome that passes without the plugin proves nothing.** Read the no-plugin arm first, and test a description on wording it does not quote.
- **The prose-lint hook must never rewrite a file.** Prose is not mechanically formattable the way source code is; an auto-fixing save hook would silently edit an author's voice. It reports and exits 0. Do not "improve" it into `--fix` mode. It is also opt-in on the repo's own linter config, which is what keeps it from firing noisily in every repo with a README.
- **Audit the published output, not the source.** A static site generator can drop a `<title>`, rewrite a link, absorb a heading into a theme partial, or omit a page entirely with **no build warning**. Source Markdown shows intent; only served HTML shows what a crawler sees. `seo-audit` and `seo-auditor` must state which they used and what they could not check; "no issues found" on an unbuilt site is a false statement.
- **`--fix` edits source, never build output.** A fix applied in `site/` disappears on the next build. And never let a fix change a URL; that breaks every inbound link.
- **Invalid JSON-LD is silently ignored.** A syntax error in structured data produces no visible symptom at all, so `ai-seo` parses it rather than eyeballing it.
- **Vale is the only shipped linter.** Markdown structure is unenforced by design (see Domain Context). Resist re-adding a Node-based structural linter: it could not be verified on the maintainer's machine, and a tool this plugin cannot run is a tool it should not prescribe.
- **Vale style-package rules drift.** `references/vale.ini` names rules from the `Google`, `write-good`, `alex`, and `proselint` packages. When a package renames or removes one, `vale` says **nothing at all**: an unknown rule name yields empty stderr and exit 0, so the escalation or suppression quietly stops applying and the config still looks healthy. An unknown *style package* is the loud case (`E100 [loadStyles]`, exit 2), so a broken `Packages =` line fails visibly while a broken rule line does not. Re-check the named rules by hand when bumping a package. The validator checks only this plugin's own rule names.
- **The Vale style must not share a name with a package.** `vale sync` replaces `styles/<name>/` when `Packages` lists that name. The style was called `ai-tells` before 0.5.0, which is an unrelated package in Vale's catalogue; hence `docs-editing`. The hook and `/humanize` accept the old name for one more release.
- **`styles/` in `.gitignore` defeats its own negations.** Git cannot re-include a path under an ignored directory; write `styles/*`, then `!styles/config/` and `!styles/docs-editing/`.
- **A large first Vale run is normal; don't gut the config to silence it.** Triage by raising `MinAlertLevel` to `error`, fixing those, then stepping down. Disabling a rule needs a comment saying why, as the reference configs do.
- **Inventories in this repo rot too.** The component table in README.md, and any count, must be verified against the tree before being edited. The plugin's own rule applies to the plugin's own docs.
- **Don't duplicate the `sdd` plugin.** This plugin owns prose and content; requirements, RFC-2119 specifications, ADRs, and traceability belong to `sdd`. When extending, resist adding a spec-authoring or traceability skill that competes.
- **`claude plugin <unknown-subcommand>` prints the general help and exits 0.** It does not error, so a non-existent command reads as working in a script or a doc review. `claude plugin add` does not exist and never did; the real subcommands are `details disable enable eval init install list marketplace prune tag uninstall update validate`. Verify a CLI invocation by running it and checking behaviour, not just the exit code.
- **There is no local-path *install*.** `claude --plugin-dir <path>` loads a working copy for **one session** (repeatable; also takes a `.zip`), and is the dogfooding path. `claude plugin install` resolves names from a configured marketplace, and `claude plugin marketplace add <path>` needs a `.claude-plugin/marketplace.json`, which a single-plugin repo does not have. A persistent install therefore goes through the marketplace.
- **Register in the marketplace separately, and repin it on every release.** Public availability requires an entry in the `cadasto` marketplace, maintained in `Cadasto/plugin-marketplace`. That entry is pinned to a release tag, so tagging here ships nothing until the entry's `version` and `source.ref` are bumped; see [docs/versioning.md](docs/versioning.md#marketplace).
