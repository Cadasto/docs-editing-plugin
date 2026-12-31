---
name: ai-seo
description: Load before making content citable by AI systems, HTML or JSON-LD pasted into the chat included ("add or update llms.txt", "add JSON-LD or schema.org markup", "serve Markdown twins", "optimise for AI search or RAG retrieval", "why does the AI summarise our docs wrongly?"). Not classic search SEO (seo-audit).
argument-hint: "<site URL, built output dir, or docs tree> [llms.txt | structured-data | twins]"
allowed-tools: Read, Write, Edit, Glob, Grep, Bash, WebFetch
---

# ai-seo: citability by AI search and retrieval

Work on **$ARGUMENTS**.

> **`references/…` and `scripts/…` paths resolve from the plugin root**, two levels up from this skill, not under it: `${CLAUDE_PLUGIN_ROOT}/references/…` on Claude Code, `../../references/…` relative, or Glob for the installed copy.

The checklist is `references/seo-checklist.md` §4 (with §3 for content signals). This skill is the procedure.

## The model to hold

A retrieval system may read only part of a page, out of context, and must then attribute it. What follows from that:

- **Sections must stand alone.** An `h2` section that says "this" or "the above" is unclear once extracted. Resolve pronouns and expand acronyms **per section**, not once per page.
- **The opening sentence carries the answer.** Put the definition there. History and motivation come after.
- **Plain structure travels; page chrome may not.** Tables, lists and fenced code are easier to extract than nested theme markup, tabbed panes and JS-rendered content.
- **Attribution needs a stable surface**: a canonical URL, a title, an organisation.

**Say what is established and what is not.** Google states that its AI features need no `llms.txt`, no Markdown copies, no special markup and no content split into small pieces, and that Google Search ignores such files (`references/seo-checklist.md` §4, with the source). So never offer them as a way into Google or AI Overviews; that work belongs to `seo-audit`. They can still serve other readers, such as coding agents and documentation tools. `llms.txt` is an **emerging convention** (<https://llmstxt.org>) with no guarantee that a given system reads it, and most retrieval pipelines are undocumented. Do not claim an effect you cannot cite (`references/claims-and-evidence.md`).

**Check access before content.** A page an agent cannot fetch cannot be cited. Read `robots.txt` for the search and user-request agents in `references/seo-checklist.md` §2, and fetch a page without JavaScript. Report a block; changing it is the owner's decision.

## 1 · `llms.txt`

A Markdown index at the site root: what the site is, then curated links with a one-line description each.

Audit: does it exist at `/llms.txt`? Is it served as `text/plain` or `text/markdown` and reachable? **Does it still match the nav?** A stale `llms.txt` is worse than none: it confidently points at pages that moved.

Shape:

```markdown
# <Project name>

> One or two sentences: what this is, who it is for, what it does.

## Documentation
- [Install](https://example.org/install/): install on both supported hosts
- [Reference](https://example.org/reference/): every parameter and default

## Optional
- [Changelog](https://example.org/changelog/): release history
```

Rules: absolute URLs; canonical URLs only; one line per link, describing the page rather than repeating its title; group by reader intent; put lower-value material under `## Optional` so a fetcher can skip it. Keep it generated from, or checked against, the nav. Name it in the repo's documentation-sync rule so it moves in lockstep.

## 2 · Markdown twins

Where the generator can serve a `.md` alongside each HTML page, offer it: plain Markdown spares other tools the theme chrome. It does nothing for Google Search.

Check: is the twin reachable at a predictable URL (`/page/` → `/page.md` or `/page/index.md`)? Does it carry the **body** content and not just front matter? Is it linked from the HTML page (`<link rel="alternate" type="text/markdown">`) and kept out of the sitemap, which lists canonical URLs only?

Caveat worth stating when you recommend it: a Markdown twin drops per-class tables and other content that only the HTML rendering produces. Where the source of truth is richer than the Markdown, say so rather than presenting the twin as complete.

## 3 · Structured data (JSON-LD)

JSON-LD in `<head>`. Pick the type from what the page actually is:

| Page | Type |
|---|---|
| Documentation / guide | `TechArticle` |
| Blog / announcement | `Article` or `BlogPosting` |
| A tool or library | `SoftwareSourceCode` / `SoftwareApplication` |
| Nav hierarchy | `BreadcrumbList` |
| Visible Q&A that genuinely exists | `FAQPage` (Google no longer shows a rich result for it) |

Hard rules:

- **Never mark up content that is not visible on the page.** It is a policy violation, and an invented FAQ is also a claims violation (`claims-and-evidence.md`).
- **Validate it.** Invalid JSON-LD is silently ignored: a syntax error produces no visible symptom at all. `scripts/page-check.py` parses every block on a page (§5).
- Include `@context`, `@type`, `name`/`headline`, `description`, `url` (canonical), and a `publisher`/`author` so attribution has somewhere to land.
- One primary entity per page. Do not stack unrelated types.

## 4 · Content shape for retrieval

Apply while auditing or editing (`seo-checklist.md` §3):

- Each `h2` self-contained; acronyms expanded within the section.
- Definition in the opening sentence of the page and of each major section.
- The reader's question as the heading where they arrive with one.
- Tables and lists for parameters, comparisons, and steps.
- **Primary content in the served HTML**: not gated, not JS-rendered. Content that needs JavaScript is missing for any reader that does not run it.

## 5 · Verify and report

Fetch the published artefacts rather than trusting the source:

```bash
curl -sI  https://example.org/llms.txt          # exists? content type?
curl -s   https://example.org/llms.txt          # still matches the nav?
curl -s   https://example.org/robots.txt        # which AI agents are blocked?
curl -sIL https://example.org/page/             # status, redirects, X-Robots-Tag
curl -fsSL https://example.org/page/ | python3 "${CLAUDE_PLUGIN_ROOT}/scripts/page-check.py" -   # JSON-LD, title, canonical
```

Report as **artefact · symptom · fix**, in this order: **page not reachable** (blocked agent, gated, JS-only) → **content hard to extract** → **no attribution surface** → **invalid structured data** → **stale `llms.txt`** → **sections that do not stand alone** → **optional additions** (`llms.txt`, twins). State what you fetched, what you could not check, and, for each recommendation, whether it is established practice or an emerging convention.

## 6 · Hand off

Agent-instruction files (`AGENTS.md`, `CLAUDE.md`, rules) are not site content; never edit them here (`references/doc-types.md` §3).

Titles, canonicals, sitemap, crawlability, orphans → `seo-audit` · rewriting a section so it stands alone → `copy-editing` · a missing page → `technical-writing` · a full context-isolated sweep → the `seo-auditor` agent.
