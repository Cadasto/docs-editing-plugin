# Changelog

All notable changes to this project are recorded in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.5.0] - 2026-12-31

Skills load for short pasted text, the prose-lint hook's alerts reach the assistant, page checks parse HTML instead of grepping it, and the Vale style has a name no other package uses.

**Migration.** The Vale style `ai-tells` is now `docs-editing`. A repository set up with `/docs-lint-setup` before 0.5.0 keeps working; run `/docs-lint-setup` again to rename the directory, the `BasedOnStyles` entry, the rule lines and the inline comments. The hook and `/humanize` accept the old name in this release.

### Added
- Scripts: `scripts/page-check.py` lists on-page defects and invalid JSON-LD in built or fetched HTML.
- Scripts: `scripts/compare-prose.py` lists the numbers, links, code, quotations and headings an edit lost or added.
- References: Vale rules `question-runup`, `ing-rider`, `unsourced-outcome` (warning) and `open-placeholder` (error).
- References: `ai-tells.md` adds a test for sentences that would fit any other product.
- References: `claims-and-evidence.md` says how to report missing proof, with `[NEED: …]` slots on request only.
- References: `seo-checklist.md` lists AI crawlers by purpose and states what Google says its AI features do not use.
- Skills: `humanize` matches a writing sample if given one.
- Skills: `docs-lint-setup` renames an `ai-tells` style from an earlier version.
- Skills: `seo-audit` and `ai-seo` check which AI crawlers `robots.txt` blocks.
- Skills: `seo-audit`, `ai-seo` and `seo-auditor` read the response status and `X-Robots-Tag` header of a live page before auditing it.
- Tests: `tests/` covers the hooks, both scripts and the Vale style; `evals/` holds cases for `claude plugin eval`.
- Validator: checks cited `scripts/` files and Vale rule names.

### Changed
- References: the Vale style `ai-tells` is renamed `docs-editing`, in `references/vale-styles/docs-editing/`.
- References: `vale.ini` turns off `Google.Semicolons`, `Google.Contractions`, `write-good.E-Prime`, `write-good.Passive`, `proselint.Very` and `alex.ProfanityUnlikely`, and leaves `write-good.Weasel` at warning.
- References: `seo-checklist.md` drops fixed title and description lengths, keeps Markdown twins out of the sitemap, and records the end of Google's FAQ rich results.
- Skills: each `description` except `docs-lint-setup` names pasted or short text as in scope.
- Skills: `copy-editing` and `humanize` return pasted text first with a note of at most three lines, and compare a file before and after the edit.
- Skills: `copy-editing`, `marketing-copy`, `seo-audit` and `ai-seo` state the agent-instruction-file boundary.
- Skills: `ai-seo` no longer presents `llms.txt` or Markdown twins as a way into Google.
- Agents: `seo-auditor` uses `page-check.py`, and treats a missing `llms.txt` or twin as optional.
- Hooks: the prose-lint hook reports errors and the plugin style's warnings only, ten at most, and skips agent-instruction files.
- Hooks: the Cursor config uses `postToolUse` instead of `afterFileEdit`; run in the Cursor command-line agent, not in the desktop app.
- Hooks: both configs set timeouts.
- Validator: needs Python 3.11 or newer; `validate.sh` looks for one on `PATH`.
- CI: runs on Python 3.11 and 3.x, and runs the tests.
- Docs: `AGENTS.md` points to the component table in `README.md` instead of repeating it.

### Fixed
- Hooks: prose-lint alerts reach the assistant in Claude Code; before, they went only to the debug log.
- Hooks: the prose-lint hook finds the Vale config from the edited file, and reports a Vale configuration error.
- Hooks: `session-start.sh` looks at the project, not at the plugin's own directory.
- Hooks: a plugin path containing spaces works.
- Agents: `seo-auditor` allows the repository's own build command, which its audit steps already asked for.
- Skills: the `docs-editing` routing table runs `vale` on the file instead of the whole tree.
- Skills: the `.gitignore` recipe in `docs-lint-setup` keeps the vocabulary and the style tracked.
- Skills: `docs-lint-setup` no longer says `${CLAUDE_PLUGIN_ROOT}` is unavailable to skills.
- Skills: `seo-audit` and `seo-auditor` no longer miss a second `<h1>` on one line or report valid one-line JSON-LD as invalid.

## [0.4.1] - 2026-10-01

A docs-only release: the README follows the sibling `go-coding` layout without the `Status` column, each `docs/` page names its reader, and statements that had drifted from the tree are corrected. No component changes.

### Changed
- Docs: `README.md` gains a badge row, a requirements paragraph, a table of contents and a `Features` list; `Install` and `Component surface` become `Installation` and `Components`, and the scope section folds into the intro and `How it decides`.
- Docs: `README.md` links the validator's four plugin-specific invariants in `docs/testing.md` instead of restating them.
- Docs: each `docs/` page opens with a paragraph naming its reader and purpose.
- Docs: `docs/testing.md` adds a `/humanize` smoke test and checks that `/docs-lint-setup` copies the `ai-tells` style.
- Docs: `docs/versioning.md` adds a release step to update the README version badge.
- Docs: `README.md` drops the `Status` column from `Components` and folds `The rule that defines it` into `How it decides`.
- Docs: `README.md` adds `Routing` and `Cursor parity` features, a grounding-sources paragraph, and a `Components` row for `references/vale.ini`.
- Docs: `README.md` states that both agents hold `Bash` but not `Write` or `Edit`.

### Fixed
- Docs: `docs/install.md` no longer lists `go install` as a Vale install route, and names one prose linter instead of two.
- Docs: `docs/testing.md` says to load a working copy with `--plugin-dir`, not install it.
- Docs: `README.md` limits the claims-rule feature to the skills that write or edit prose.
- Docs: `README.md` credits the read-the-repo-first step to the router and Cursor rule, not to every skill.
- Docs: `docs/install.md` names the Cursor-only rule among host differences and the `_vale.ini` alternative.
- Docs: `docs/testing.md` says a missing agent `tools:` key is an error too.
- Docs: `docs/testing.md` says CI runs `scripts/validate.py` directly, not `scripts/validate.sh`.
- Docs: `docs/authoring.md` lists `ai-tells.md` among the references.
- Docs: `docs/install.md` calls the prose-lint hook by name instead of "save hook".

## [0.4.0] - 2026-09-24

Adds `/humanize` and the `ai-tells` catalogue and Vale style, and makes the house style em-dash free: the assistant writes none, a human author's deliberate dash is kept, and the plugin's own prose now follows the rule.

### Added
- Skills: `humanize` removes AI tells from existing prose, with a `--report-only` mode that names patterns and never judges authorship.
- References: `references/ai-tells.md`, the canonical catalogue of AI tells ranked by strength, with the house em-dash rule and the when-not-to-act list.
- References: the `ai-tells` Vale style in `references/vale-styles/ai-tells/`: `chatbot-residue`, `tool-markup` (error), `signposting`, `stock-vocabulary`, `vague-attribution` (warning), `negation-contrast`, `em-dash` (suggestion). Tested against Vale 3.18.0 with positive and false-positive fixtures.
- References: `vocab-accept.txt` accepts `chatbot`.

### Changed
- References: `style-guide.md` §3 forbids em dashes in assistant-written prose and keeps a human author's; §2 points to `ai-tells.md`.
- References: `vale.ini` adds `ai-tells` to `BasedOnStyles`.
- Skills: `/docs-lint-setup` copies the `ai-tells` style into `styles/ai-tells/` and keeps it tracked in `.gitignore`.
- Skills: `docs-editing` routes AI-tell requests to `humanize` and refuses authorship verdicts and detector evasion.
- Skills: `copy-editing` names `humanize` in its anti-trigger.
- References: the good examples in `claims-and-evidence.md` §3 and `marketing-copy` use a colon instead of an em dash.
- Skills: `copy-editing`, `technical-writing` and `marketing-copy` apply the strong tells and the em-dash rule.
- Agents: `prose-reviewer` reports AI tells in its style pass.
- Hooks: `session-start.sh` announces `/humanize` and the em-dash rule.
- Rules: `docs-editing-context.mdc` names `/humanize` and the em-dash rule.
- Docs: em dashes removed from every skill, agent, reference, rule, doc, `README.md`, `AGENTS.md` and this changelog; lone `—` table cells in the router read `none`.
- Manifests: `description` names AI-tell cleanup and uses a colon instead of an em dash.

## [0.3.0] - 2026-08-25

Makes the shipped Vale setup usable out of the box (a seeded vocabulary, two false-positive rules turned off, and a vocabulary name that is not an organisation's) and corrects three claims this repo's own docs made about tooling it had not run.

### Added
- References: `references/vocab-accept.txt`: a seed Vale vocabulary of technical jargon (`repo`, `config`, `frontmatter`, `validator`, `stderr`, `citability`, `crawlability`, …). Entries are case-tolerant regexes (`[Cc]onfigs?`) because `Vale.Terms` demands a term appear exactly as listed: a bare lowercase entry silences the spelling warning and then reports every sentence-initial capital instead. Product names are listed with their exact capitalisation on purpose, so that rule enforces them. Deliberately excludes British/American spelling pairs; Vale's dictionary accepts both. Verified against Vale 3.18.0.

### Changed
- References: `vale.ini` disables `Google.Quotes`. Google's package assumes American punctuation-inside-quotes while the house style is British, so the rule fired on correct prose: 7 error-level false positives on this repo's own docs, now zero. Recorded in the existing deliberate-deviations block, which must sit inside the `[*.{md,mdx,markdown}]` section: a rule set after the `[{CHANGELOG.md,LICENSE}]` header silently applies to that section instead.
- References: the vocabulary is no longer named after an organisation. `Vocab = Cadasto` became `Vocab = Project`, a neutral default a repo can rename, so scaffolding no longer creates a `Cadasto/` directory in someone else's tree. `/docs-lint-setup` takes the name as a `VOCAB` variable used for both the directory and the config value.
- Docs: `AGENTS.md` no longer pins a version (`Current status — v0.1.1`, itself stale by two releases). The version and its changes live in `CHANGELOG.md` and the git tags; repeating them in an instruction file only creates a second copy to rot. The component inventory and the check-the-tree-first warning stay.
- Skills: `/docs-lint-setup` copies the vocabulary seed instead of `touch`ing an empty `accept.txt`, then appends repo-specific terms. Its triage guidance no longer lists `Vale.Spelling` as inherently noisy; spelling noise now means step 3 was skipped, and the fix is to seed the vocabulary rather than disable a genuine check.
- References: `vale.ini` documents where the vocabulary seed comes from and why an empty one is harmful.
- Docs: `docs/versioning.md`, `AGENTS.md`: the `cadasto` catalog pins each entry to a release tag, so a tag here ships nothing until the entry's `version` and `source.ref` move. Repinning is now release step 8.
- Docs: `docs/testing.md`, `docs/versioning.md`, `docs/authoring.md` H1s are sentence case per `references/style-guide.md` §3; product names keep their capitals.
- Docs: opened `docs/install.md`'s no-`claude plugin add` note and `docs/testing.md`'s overview with the conclusion rather than "There is …" (§5, answer first).
- Docs: `docs/authoring.md` uses "for example" over "e.g." (`Google.Latin`).

### Fixed
- Skills: `/docs-lint-setup` claimed a missing vocabulary directory makes `vale sync` warn. It does not: `vale sync` reports success and exits 0, so the config looks healthy; the *lint* then fails hard with `E100 [vocab] … vocabulary not found` and exit 2. Verified against Vale 3.18.0.
- Linting: the reference Vale setup shipped an **empty** vocabulary, so `Vale.Spelling` flagged ordinary jargon and buried every real style finding: 190 spelling alerts across this plugin's own tree, against 11 once seeded (the rest being product names and cited proper nouns, which belong in a repo's own additions). A scaffolded repo now lints clean on first run.
- Docs: `README.md` claimed the validator enforces **two** plugin-specific invariants and named two. It enforces four (reference resolution, markdown links, tool grants, doc sync), which `docs/testing.md` already stated correctly, so the README was the file out of step. Exactly the inventory rot `references/claims-and-evidence.md` §5 warns about, in the plugin's own shop window.
- Docs: `docs/versioning.md`, `AGENTS.md` claimed `vale` "warns but exits 0" for an unknown rule name. It does not warn: an unknown rule yields **empty stderr and exit 0**, which is what makes the drift dangerous, so the gotcha undercut its own point. An unknown *style package* is the loud case (`E100 [loadStyles]`, exit 2). Verified against Vale 3.18.0.
- Docs: fixed the rules the reference `vale.ini` escalates to **error** in this repo's own prose: `Google.Will` (future tense where present belongs, §1) in `README.md` and `docs/install.md`, and `write-good.Weasel` ("several", §2) in `README.md`, replaced with the count the sentence goes on to list.

## [0.2.0] - 2026-08-25

Tightens the plugin to a single prose linter and makes its always-on surface cheap: markdownlint is gone, the agents are honestly described as report-only, and every skill description is rewritten for the skill-listing budget.

### Added
- Validation: tool-grant invariants: a component whose body prescribes a shell command must declare `Bash`; an agent must not declare `Write`/`Edit`, nor call itself "read-only" while holding a write-capable tool. Both are negative-tested against the defects recorded under Fixed.

### Changed
- Skills: all seven skill `description` fields rewritten for the skill-listing budget: trigger phrases and sibling disambiguation kept, the name-restating lead-in and mechanism prose dropped. Total description weight falls from 3,635 to 1,861 characters (measured listing: 35,560 → 33,786), taking the plugin from 10.8% of the listing for 8.3% of the skills to 6.1%. Descriptions are dropped whole (the skill degrades to a bare name, not a truncated sentence) and never-used skills rank last, so length is the only lever a new plugin controls.
- References: `style-guide.md` §6 (Markdown mechanics) no longer claims tool enforcement; those rules are conventions applied by judgment, and a consuming repo's own structural linter takes precedence.
- Hooks: `prose-lint-on-save.sh` is Vale-only and opt-in on `.vale.ini` alone; `session-start.sh` no longer treats a markdownlint config as a docs-workspace signal.
- Docs: `docs/install.md` records Vale's exit codes (`0` clean, `1` findings, `2` config error) and that the release binary is the working install route; `go install` fails to build.
- Skills: the `docs-editing` router declares `allowed-tools: Read, Grep, Glob, Bash`, matching the deterministic checks its routing table tells the assistant to run.

### Removed
- Dropped the **markdownlint** integration entirely: deleted `references/markdownlint.jsonc`, removed the tool from `docs-lint-setup` (now Vale-only), `copy-editing`, `technical-writing`, the `docs-editing` router, `prose-reviewer`, the Cursor rule, and both hooks. It required a Node toolchain that could not be verified, and prescribing an unrunnable tool contradicts the plugin's own advice-equals-tooling principle.

### Fixed
- Skills: `marketing-copy` prescribed `vale` in its pre-handover self-check while declaring no `Bash` in `allowed-tools`, so the instruction could not be followed without a permission prompt its sibling skills avoid.
- Docs: the local install command was `claude plugin add /path/to/docs-editing-plugin`, which **does not exist**: `claude plugin` prints its general help and exits 0 for an unknown subcommand, so the wrong command never failed visibly. Replaced with `claude --plugin-dir <path>` (session-scoped) in `README.md`, `docs/install.md`, `docs/versioning.md` and `AGENTS.md`, with the persistent-install route stated explicitly.
- Agents, docs: `prose-reviewer` and `seo-auditor` were described as **read-only** in their own bodies, the README, `AGENTS.md` and the release notes while declaring `Bash`, which is write-capable. Both are now **report-only**: no `Write`/`Edit` in the tool grant, and no-edit stated as a contract the body keeps rather than a sandbox that enforces it.

## [0.1.0] - 2026-08-25

First build: a dual-host (Claude Code + Cursor) documentation, editing, and content surface. Pure Markdown + JSON, stack-agnostic, no MCP backend. Scope is human-facing prose; agent-instruction files (`AGENTS.md`, `CLAUDE.md`, rules) are read for conventions, never authored.

### Added
- Dual-host manifests (`.claude-plugin/plugin.json`, `.cursor-plugin/plugin.json`) with parity-enforced metadata; plugin `name` is `docs-editing`.
- References: `references/claims-and-evidence.md`: the load-bearing rule (claim classes, the never-invent list, why hedging is not a repair, status vocabulary, inventory rot, audience calibration). Every component cites it.
- References: `references/style-guide.md`: voice and person per context, sentence economy, terminology, inclusive language, structure, Markdown mechanics; each mechanical rule names its enforcing tool.
- References: `references/doc-types.md`: the four Diátaxis document kinds and their boundary rules, plus fixed contracts for `README.md`, `CHANGELOG.md`, and migration notes, and the explicit exclusion of agent-instruction files.
- References: `references/seo-checklist.md`: on-page essentials, crawlability, content signals, and the AI-citability layer (`llms.txt`, Markdown twins, JSON-LD).
- References: `references/vale.ini` and `references/markdownlint.jsonc`: the reference linter configs, with the house-style deviations and escalations commented.
- Skills: `docs-editing`: auto-invoked router; routes each prose task to the owning skill and canonical reference, carries the "read the target repo's rules first" instruction and the refusals worth making. Only its `description` is always-on.
- Skills: `technical-writing`: author new documentation; orient in the repo, pick exactly one document kind, draft to the house style, ground every claim, verify links/commands/lint before claiming done.
- Skills: `copy-editing`: tighten existing prose; establishes the proofread / line-edit / structural contract first, runs the tools, then six passes large-to-small with the claims pass first.
- Skills: `marketing-copy`: landing, feature, and announcement copy; substance before words, observable mechanism instead of invented outcome, explicit pre-handover self-check.
- Skills: `seo-audit`: technical and on-page audit of the published output, ranked by reader impact with an honest coverage statement; `--fix` edits source, never build output.
- Skills: `ai-seo`: citability by AI search; `llms.txt` currency against the nav, Markdown twins, validated JSON-LD, chunk-level self-containment.
- Skills: `docs-lint-setup`: scaffold `.vale.ini` + `.markdownlint.jsonc`, seed the Vale vocabulary, gitignore `styles/`; never overwrites an existing config unprompted.
- Agents: `prose-reviewer`: report-only prose review for what linters cannot see (unsourced/hedged claims, capability claimed but not shipped, stale inventories, merged document kinds, terminology drift); ranked findings plus an explicit coverage statement.
- Agents: `seo-auditor`: report-only discoverability sweep over a docs tree or live site; audits published output by preference and states its coverage.
- Hooks: `session-start.sh`: detects a docs/content workspace and prints one standards line plus the surface; a bare `README.md` deliberately does not trigger it. Dual-host.
- Hooks: `prose-lint-on-save.sh`: reports `vale`/`markdownlint` alerts for the just-edited Markdown file. Advisory (never rewrites), opt-in on the repo's own linter config, output capped, always exits 0. Dual-host.
- Cursor rule: `rules/docs-editing-context.mdc`: Markdown- and docs-scoped guidance mirroring the router.
- Validation: `scripts/validate.py` + `scripts/validate.sh`: manifests, dual-host parity, component paths, kebab-case names, hook-config JSON and script executability, and skill/agent/rule frontmatter (agents must declare `tools:`; the unquoted-`': '` metadata trap). Plus three plugin-specific invariants: every `references/<file>` cited by a component exists; every relative Markdown link resolves and every `#anchor` matches a heading in its destination (code fences and inline code spans excluded, external links not fetched); and every skill and agent is wired into both the router body and `hooks/session-start.sh`.
- CI: `.github/workflows/validate.yml` pins Python, runs the validator strictly, and `bash -n`s both hook scripts.
- Contributor docs: `docs/install.md`, `docs/testing.md`, `docs/versioning.md`, `docs/authoring.md`; issue + PR templates and `copilot-instructions.md` under `.github/`.
