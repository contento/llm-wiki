# raw/ — Source Material Staging Area

Drop source materials here before the pipeline processes them.
This folder is the intake point for **everything that is not a native Obsidian note** —
web clips, downloaded PDFs, saved HTML pages, screenshots, and exported documents.

The pipeline reads from `raw/` alongside your Obsidian vault. Each subfolder maps
to a different source type and a different ingestion strategy.

---

## Folder Structure

```
raw/
├── web/        ← Obsidian Web Clipper outputs (.md) and manually saved web content
├── pdf/        ← PDF documents (reports, papers, contracts, slide exports)
├── html/       ← Saved .html / .htm pages (full-page saves from browser)
├── images/     ← Screenshots, diagrams, whiteboard photos, scanned pages
├── docs/       ← Office documents converted to .md or .txt (Word, Excel, PowerPoint)
└── manual/     ← Anything that doesn't fit the above: paste dumps, quick captures
```

---

## web/ — Browser Clips

**Primary tool: Obsidian Web Clipper**
Install from: [Chrome][1] · [Firefox][2] · [Safari][3] · [Edge][4]

[1]: https://chrome.google.com/webstore/detail/obsidian-web-clipper/
[2]: https://addons.mozilla.org/en-US/firefox/addon/obsidian-web-clipper/
[3]: https://apps.apple.com/app/obsidian-web-clipper/
[4]: https://microsoftedge.microsoft.com/addons/detail/obsidian-web-clipper/

### What it does

The Web Clipper converts the current web page to Markdown and saves it directly to
your Obsidian vault. It preserves headings, links, code blocks, and tables.
You can attach tags, set the target folder, and apply a template at clip time.

### Configure the Clipper to save to raw/web/

In the Web Clipper settings:

| Setting | Value |
| --- | --- |
| **Vault** | Your Obsidian vault |
| **Default folder** | `raw/web` |
| **File name template** | `{{date:YYYY-MM-DD}} - {{title}}` |
| **Default tags** | `raw/web` |

This ensures every clip is dated, titled, and tagged so the pipeline can classify it.

### Suggested Obsidian Web Clipper template

Paste this into the Web Clipper template editor (gear icon → Templates → New):

```
---
tags: [raw, raw/web, {{#tags}}{{.}}, {{/tags}}]
source_url: {{url}}
clipped: {{date:YYYY-MM-DD}}
author: {{author}}
site: {{domain}}
---

# {{title}}

> Clipped from [{{domain}}]({{url}}) on {{date:MMMM D, YYYY}}

{{content}}
```

### Sub-folder conventions (optional)

For high-volume clipping, sub-organize by topic inside `raw/web/`:

```
raw/web/
├── research/     ← Academic papers, long reads
├── reference/    ← Docs, API references, how-tos
├── news/         ← Industry news, market updates
└── misc/         ← Everything else
```

---

## pdf/ — PDF Documents

Drop PDFs here: reports, contracts, research papers, exported slide decks.

**Pipeline behavior:** Text is extracted from PDF (via `pdfplumber` or `pymupdf`),
then passed through the summarize and task-extract stages like any other document.

**File naming convention:**
```
YYYY-MM-DD - Author or Source - Title.pdf
```

**Examples:**
```
raw/pdf/
├── 2025-05-15 - Acme Research - Q1 Market Report.pdf
├── 2025-04-01 - CBRE - Industrial Outlook 2025.pdf
└── 2025-03-20 - Internal - Investment Committee Deck.pdf
```

---

## html/ — Saved Web Pages

Full-page HTML saves (right-click → Save Page As in your browser). Useful when
the Web Clipper loses formatting or when you need the complete page structure.

**Pipeline behavior:** HTML is stripped to plain text (via `beautifulsoup4`), then
treated as a web clip.

**When to use `html/` instead of `web/`:**
- The page uses heavy JavaScript rendering (SPA, dashboards)
- You need to preserve tables or structured data exactly
- You want to keep the raw HTML for reference alongside the extracted text

---

## images/ — Screenshots and Diagrams

Screenshots, whiteboard photos, architecture diagrams, scanned documents.

**Pipeline behavior (planned):** Vision-capable Claude model extracts text and
describes the image. OCR output is saved alongside the original as `filename.md`.

**Sub-folder conventions:**
```
raw/images/
├── screenshots/   ← Screen captures, UI references
├── whiteboards/   ← Meeting whiteboard photos
├── diagrams/      ← Architecture, flow, org charts
└── scans/         ← Scanned documents, handwritten notes
```

**Supported formats:** `.png`, `.jpg`, `.jpeg`, `.webp`, `.gif`, `.svg`

---

## docs/ — Office Documents

Word documents, Excel spreadsheets, PowerPoint files that have been exported to
`.md` or `.txt` for pipeline processing.

**Recommended conversion tools:**
- **Word → Markdown**: [Pandoc](https://pandoc.org) — `pandoc input.docx -o output.md`
- **Excel → CSV/Markdown**: Save As CSV, or use Python `pandas`
- **PowerPoint → Markdown**: Export as PDF first, then put in `pdf/`

```bash
# Batch convert .docx files in docs/ to .md
for f in raw/docs/*.docx; do pandoc "$f" -o "${f%.docx}.md"; done
```

---

## manual/ — Manual Captures

Quick paste captures, email excerpts, Slack thread summaries — anything that
arrives through an ad-hoc channel. Create a `.md` file with a date prefix:

```
raw/manual/
├── 2025-05-20 - email - Vendor pricing thread.md
├── 2025-05-18 - slack - #deals channel summary.md
└── 2025-05-10 - note - Call with broker re site A.md
```

Minimal required frontmatter:
```yaml
---
tags: [raw, manual]
captured: 2025-05-20
source: email          # slack / email / call / meeting / other
---
```

---

## Pipeline Processing by Source Type

| Folder | Format | Ingestion Method | Pipeline Stages |
| --- | --- | --- | --- |
| `web/` | `.md` | Direct (already Markdown) | summarize, task_extract |
| `pdf/` | `.pdf` | Text extraction (`pdfplumber`) | summarize, task_extract |
| `html/` | `.html` | HTML → text (`beautifulsoup4`) | summarize, task_extract |
| `images/` | `.png/.jpg` | Vision API (Claude) | describe, summarize |
| `docs/` | `.md/.txt` | Direct | summarize, task_extract |
| `manual/` | `.md` | Direct | summarize, task_extract |

---

## File Naming Convention (all folders)

```
YYYY-MM-DD - Source - Short descriptive title.ext
```

- **Date first** — keeps folders sorted chronologically
- **Source second** — makes origin obvious at a glance
- **Short title** — enough to identify without opening the file

The pipeline uses the filename as the document title when frontmatter `title` is absent.

---

## .gitignore Notes

Large binary files in `raw/` are gitignored by default (PDFs, images).
Only `.md`, `.txt`, and `.gitkeep` files are tracked. See `/.gitignore`.

To share raw sources with your team, consider a shared network folder or
object storage (S3, Azure Blob, SharePoint) and sync locally before running the pipeline.
