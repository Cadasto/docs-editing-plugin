# Discoverability Checklist: Search and AI Citability

Two audiences read a documentation site that neither writes nor reviews it: **search crawlers** and **AI retrieval systems**. Both need a page that states plainly what it is about, in one place, in the served HTML. Neither is served by keyword padding.

**For Google, AI search is ordinary search.** Google's [guide to its generative AI features](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide) says they need no new machine-readable files, no special markup and no particular way of writing. So §§1–3 are what matters for Google, AI Overviews included; §4 marks which items Google says it does not use.

Verify against the **published output**, not the source. A statically generated site can drop a tag, rewrite a link, or omit a page without any build warning.

## 1. On-page essentials

`scripts/page-check.py`, at the plugin root, checks the mechanical half of this table over a build directory or a fetched page.

| Item | Rule | Common failure |
|---|---|---|
| `<title>` | Unique per page, most specific term first, site name last. Google sets [no length limit](https://developers.google.com/search/docs/appearance/title-link) but truncates to fit the device, so put what matters in roughly the first 60 characters (a working figure, not a rule) | Every page inherits the site title |
| Meta description | Unique, describes *this* page, no keyword stuffing. Also [no length limit](https://developers.google.com/search/docs/appearance/snippet), also truncated: lead with the substance; one or two sentences is enough | Absent, or duplicated site-wide |
| One `<h1>` | Matches the page's actual subject; not the site name | Theme renders the site name as `h1` |
| Heading order | `h1` → `h2` → `h3`, no skipped levels | Levels chosen for font size |
| Canonical URL | Set, absolute, self-referencing; one canonical per piece of content | Missing, so `/page` and `/page/` compete |
| `lang` attribute | Set on `<html>` | Absent |
| Image `alt` | Describes function, empty (`alt=""`) for decorative | Filename as alt text |
| Descriptive link text | Link the noun | "click here", bare URLs |

## 2. Structure and crawlability

- **`robots.txt`**: present, does not block assets the page needs to render, references the sitemap, and takes a deliberate position on AI crawlers (below).
- **`noindex`**: only where intended. It can sit in a robots `<meta>` or in an [`X-Robots-Tag` response header](https://developers.google.com/search/docs/crawling-indexing/block-indexing), which the HTML does not show, so read the headers too (`curl -sIL`).
- **`sitemap.xml`**: generated, lists canonical URLs only, no redirects or `noindex` pages, referenced from `robots.txt`.
- **URLs**: stable, lowercase, hyphenated, no session or tracking parameters in canonical form. A URL is a permanent promise; renaming one costs every inbound link unless redirected.
- **Redirects**: every renamed or removed page has a `301`. Verify the chain resolves in one hop.
- **Internal links**: every page reachable from the nav or an in-body link; no orphans. Deep pages need inbound links from related pages, not only from the sitemap.
- **404 page**: useful, links back into the nav.
- **Pagination / faceted views**: must not multiply near-duplicate URLs.

### AI crawlers in `robots.txt`

Each vendor separates collecting training data from answering users, and each setting is independent. Blocking the first is a policy choice; blocking the second removes the site from that product's answers. Report which one a site blocks and whether that looks intended; never change it without asking.

| Purpose | User agents |
|---|---|
| Training data | `GPTBot`, `ClaudeBot`, `Google-Extended` (a robots.txt token, not a crawler; [no effect on Google Search](https://developers.google.com/crawling/docs/google-extended)) |
| Search and answers | `OAI-SearchBot`, `Claude-SearchBot`, `PerplexityBot` |
| A page a user asked for | `ChatGPT-User`, `Claude-User`, `Perplexity-User` (OpenAI says robots.txt may not apply to its fetcher; Perplexity says its own generally ignores it) |

Sources, consulted 2026-12-31: [OpenAI](https://developers.openai.com/api/docs/bots), [Anthropic](https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler), [Perplexity](https://docs.perplexity.ai/guides/bots). A firewall or CDN can block these agents whatever `robots.txt` says, so check the response they get, not only the file.

## 3. Content signals

- **One page per intent.** Two pages competing for the same query cannibalise each other; merge them and redirect.
- **Answer in the first paragraph.** Both search snippets and AI retrieval quote the opening. Put the definition there, not the history.
- **Self-contained sections.** A reader who lands on an anchor sees one section, and a retrieval system may return one; each `h2` section must make sense out of context. Resolve pronouns and expand acronyms per section, not only per page. Google states that content need not be broken into small pieces for its AI features, so do this for the reader and never split a page only to make chunks.
- **The question as the heading.** Where readers arrive with a question, make the heading the question.
- **Real terminology.** Use the words practitioners use, including the acronym and the expansion, once each, naturally. No synonym stuffing.
- **Dates.** Show a meaningful last-updated date where currency matters; do not fake freshness by touching timestamps.

## 4. AI citability

Content that can be extracted, attributed and checked is easier for a retrieval system to cite. How most of these systems choose is undocumented, so present the items below as low-cost measures, never as a promised effect.

> **Google Search ignores `llms.txt` and Markdown copies.** Its guide says they neither help nor harm visibility, and that structured data is not required for generative AI search. Recommend them for other readers (coding agents, documentation tools, a site's own assistant), and say so.

- **`llms.txt`**: a Markdown index at the site root summarising the site and linking its key pages with one-line descriptions. Emerging convention (<https://llmstxt.org>), with no guarantee that a given system reads it. Keep it in step with the nav; a stale `llms.txt` is worse than none. Link it from a page people reach, such as the footer.
- **Markdown twins**: where the site can serve a `.md` alongside each HTML page, do. Plain Markdown spares a reader or tool the theme chrome. Announce the twin with `<link rel="alternate" type="text/markdown">` and keep it out of the sitemap, which lists canonical URLs only (§2).
- **Structured data**: JSON-LD in `<head>`. `TechArticle` or `Article` for docs pages, `SoftwareSourceCode` / `SoftwareApplication` for a tool, `BreadcrumbList` for hierarchy. `FAQPage` is still a valid type for visible Q&A, but Google [stopped showing FAQ rich results](https://developers.google.com/search/updates) on 7 May 2026, so do not add it to gain one. Validate it; invalid JSON-LD is silently ignored. Never mark up content that is not on the page.
- **Attribution surface**: a clear canonical URL, an author or organisation, and a stable title give a system something to cite.
- **Tables and lists over prose** for parameters, comparisons, and steps.
- **Do not gate or JS-render the primary content.** What is not in the served HTML is, for most crawlers and many retrieval pipelines, not there.

## 5. What not to do

- Keyword density targets, synonym padding, hidden text, doorway pages.
- Marking up structured data that does not appear on the page.
- Inventing FAQs to win a rich result (also a claims violation; see [claims-and-evidence.md](claims-and-evidence.md)).
- Chasing a word count. Length is an output of scope, never a target.

## 6. Verification

Prefer checking the built artefact:

- Run `scripts/page-check.py` over the build output or a fetched page (`curl -fsSL`, so that an error page is not audited). It parses the HTML; line-based `grep` misreads minified pages.
- Fetch the published page and inspect the served HTML for the tags in §1.
- Fetch `robots.txt`, `sitemap.xml`, and `llms.txt` and confirm they exist and agree with the nav.
- Grep the build output for the assertions the build itself cannot make: a missing stylesheet target or a template-emitted link produces no warning in most generators.
- Report findings as **file · symptom · fix**, ranked by reader impact, not by how easy they are to fix.
