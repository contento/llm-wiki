# llm-wiki

An LLM-centric documentation workflow for Obsidian-based knowledge bases and Marp presentations.

---

## Table of Contents

1. [Concept](#concept)
2. [Prerequisites](#prerequisites)
3. [Installation by OS](#installation-by-os)
4. [Recommended Toolchain](#recommended-toolchain)
5. [How the Pipeline Works](#how-the-pipeline-works)
6. [Capturing Content — Web Clipper & raw/](#capturing-content)
7. [Presentation Generation (Marp → PDF / PPTX)](#presentation-generation)
8. [Workflow Guide — Start to Daily Use](#workflow-guide)
9. [Automation — Daily Runs with n8n or Claude](#automation)
10. [Claude Cowork & VS Code Integration](#claude-cowork--vs-code-integration)
11. [Project Structure](#project-structure)
12. [Configuration Reference](#configuration-reference)
13. [References](#references)

---

## Concept

This project is an implementation of Andrej Karpathy's **LLM Wiki** pattern
([gist, 2026](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)),
adapted for Obsidian vaults and Marp presentations.

The core idea: instead of re-deriving knowledge on every query (RAG), an LLM
**compiles knowledge once** into a persistent, interlinked wiki and **keeps it
current** through incremental maintenance. Each new source makes the wiki richer.

### Three-layer architecture

| Layer | What it is | This project |
| --- | --- | --- |
| **Raw sources** | Immutable input documents — never modified | `raw/` + Obsidian vault |
| **Wiki** | LLM-maintained Markdown files, summaries, cross-refs | `wiki/` |
| **Schema** | Conventions and workflows that govern the LLM | `CLAUDE.md` + `prompts/` |

### Three core operations

| Operation | What happens | Status |
| --- | --- | --- |
| **Ingest** | New source → update multiple wiki pages, append to log | `pipeline.py` stages 1–4 |
| **Query** | Ask a question → Claude synthesizes from wiki with citations | Claude Cowork sessions |
| **Lint** | Health-check wiki for contradictions, gaps, orphan pages | Planned — see `TODO.md` |

### Human vs. LLM division

| Role | Responsibility |
| --- | --- |
| **You (Agent Technician)** | Take notes, clip content, curate sources, review outputs |
| **Claude (Knowledge Worker)** | Summarize, cross-reference, maintain the wiki, flag gaps |

You focus on **analysis, decisions, and domain knowledge**.
Claude handles the bookkeeping that makes humans abandon wikis.

---

## Prerequisites

Install these tools before setting up the project.

### Required

| Tool | Purpose | Minimum Version |
| --- | --- | --- |
| **Python** | Runs the pipeline | 3.11+ |
| **Git** | Version control for vault + wiki | 2.x |
| **Obsidian** | Primary note-taking environment | Latest |
| **Marp CLI** | Render `.md` slides → PDF / PPTX | 3.x |
| **Node.js** | Required by Marp CLI | 18 LTS+ |

### Recommended (not required)

| Tool | Purpose |
| --- | --- |
| **VS Code** | Edit `.md` files, preview Marp slides, run Git |
| **Claude Code** | AI-assisted pipeline development and prompt tuning |
| **n8n** | Automate daily pipeline runs and notifications |
| **Chromium / Chrome** | Required by Marp for PDF export |

---

## Installation by OS

### Windows

```powershell
# 1. Python — download from python.org or use winget
winget install Python.Python.3.11

# 2. Git
winget install Git.Git

# 3. Node.js (LTS)
winget install OpenJS.NodeJS.LTS

# 4. Marp CLI
npm install -g @marp-team/marp-cli

# 5. Obsidian — download installer from obsidian.md

# 6. (Optional) VS Code
winget install Microsoft.VisualStudioCode

# 7. Clone this repo and install Python deps
git clone <repo-url> llm-wiki
cd llm-wiki
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# 8. Set your Anthropic API key (add to your user environment or .env)
setx ANTHROPIC_API_KEY "sk-ant-..."
```

> **PDF export on Windows**: Marp uses Chrome for PDF rendering. Install Chrome or
> Chromium, or pass `--allow-local-files` and point `--chrome-path` to your browser.

### macOS

```bash
# 1. Homebrew (if not installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 2. Python, Git, Node
brew install python@3.11 git node

# 3. Marp CLI
npm install -g @marp-team/marp-cli

# 4. Obsidian — download from obsidian.md (or brew install --cask obsidian)
brew install --cask obsidian

# 5. (Optional) VS Code
brew install --cask visual-studio-code

# 6. Clone and set up
git clone <repo-url> llm-wiki
cd llm-wiki
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 7. API key — add to ~/.zshrc or ~/.bash_profile
export ANTHROPIC_API_KEY="sk-ant-..."
```

### Linux (Ubuntu/Debian)

```bash
# 1. System packages
sudo apt update
sudo apt install -y python3.11 python3.11-venv python3-pip git curl

# 2. Node.js (via NodeSource)
curl -fsSL https://deb.nodesource.com/setup_lts.x | sudo -E bash -
sudo apt install -y nodejs

# 3. Marp CLI
npm install -g @marp-team/marp-cli

# 4. Chromium (for PDF export)
sudo apt install -y chromium-browser

# 5. Obsidian — download AppImage from obsidian.md
chmod +x Obsidian-*.AppImage && ./Obsidian-*.AppImage

# 6. Clone and set up
git clone <repo-url> llm-wiki
cd llm-wiki
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 7. API key
echo 'export ANTHROPIC_API_KEY="sk-ant-..."' >> ~/.bashrc && source ~/.bashrc
```

---

## Recommended Toolchain

### VS Code Extensions

Install these from the VS Code Extensions panel (`Ctrl+Shift+X` / `Cmd+Shift+X`):

| Extension | ID | Why |
| --- | --- | --- |
| **Marp for VS Code** | `marp-team.marp-vscode` | Live slide preview, export PDF/PPTX from the editor |
| **Foam** | `foam.foam-vscode` | Obsidian-like `[[wikilinks]]` and graph view in VS Code |
| **Python** | `ms-python.python` | Linting and running the pipeline scripts |
| **GitLens** | `eamodio.gitlens` | Inline git blame, history for vault files |
| **YAML** | `redhat.vscode-yaml` | Validate `settings.yaml` and frontmatter |
| **Markdown All in One** | `yzhang.markdown-all-in-one` | TOC, formatting, keyboard shortcuts |

### VS Code Workspace Setup

Open the repo folder (`File → Open Folder`). A `.vscode/settings.json` is recommended:

```json
{
  "markdown.marp.enableHtml": true,
  "files.associations": { "*.md": "markdown" },
  "editor.wordWrap": "on",
  "[markdown]": {
    "editor.defaultFormatter": "yzhang.markdown-all-in-one"
  },
  "python.defaultInterpreterPath": ".venv/Scripts/python"
}
```

---

## How the Pipeline Works

> **Diagram rendering:** Mermaid renders natively in Obsidian, GitHub, and VS Code
> (install [Markdown Preview Mermaid Support](https://marketplace.visualstudio.com/items?itemName=bierner.markdown-mermaid)).
> To export as SVG/PNG: `./diagrams/generate.sh` (see [Project Structure](#project-structure)).

```mermaid
flowchart TD
    VAULT["Obsidian Vault\ndaily notes · meeting notes · project briefs · marp slides"]
    RAW["raw/ staging area\nweb · pdf · html · images · docs"]

    VAULT --> INGEST
    RAW   --> INGEST

    INGEST["ingestion.py\nwalk vault · parse frontmatter · classify"]

    INGEST --> SUM

    subgraph PIPELINE["LLM Pipeline  ·  Claude API  ·  prompts/*.md"]
        SUM["Summarize\nprompts/summarize.md"]
        TASK["Extract Tasks & Decisions\nprompts/task_extract.md"]
        SYN["Synthesize\nprompts/synthesize.md"]
        WRITE["Wiki Update\nsrc/writer.py"]
        SUM --> TASK --> SYN --> WRITE
    end

    WRITE --> OVR["wiki/overview.md"]
    WRITE --> TSK["wiki/tasks.md"]
    WRITE --> TOPIC["wiki/topic.md\n[[wikilinks]] · YAML frontmatter"]
```

The human reviews `wiki/` diffs before anything is committed to the vault.

---

## Capturing Content

Everything that enters the pipeline must first land somewhere readable. Two intake paths
exist: your **Obsidian vault** (for notes you write) and the **`raw/` staging folder**
(for content that arrives from outside — web pages, PDFs, images, Office files).

### Obsidian Web Clipper

The official browser extension clips any web page to Markdown and saves it directly
into your vault — no copy-paste required.

**Install:** [Chrome](https://chromewebstore.google.com/detail/obsidian-web-clipper/mphkdfmipddgfobjhphabphmpdckgfhb) ·
[Firefox](https://addons.mozilla.org/en-US/firefox/addon/obsidian-web-clipper/) ·
[Safari](https://apps.apple.com/app/obsidian-web-clipper/id6720708363) ·
[Edge](https://microsoftedge.microsoft.com/addons/detail/obsidian-web-clipper/afoiifhgebpbigmmccfhgbjagaenmlpe)

**Configure the clipper to save to `raw/web/` inside your vault:**

| Setting | Recommended value |
| --- | --- |
| Vault | Your Obsidian vault |
| Default folder | `raw/web` |
| File name template | `{{date:YYYY-MM-DD}} - {{title}}` |
| Default tags | `raw, raw/web` |

**Suggested clip template** (paste into Web Clipper → Templates):

```
---
tags: [raw, raw/web]
source_url: {{url}}
clipped: {{date:YYYY-MM-DD}}
site: {{domain}}
---

# {{title}}

> Clipped from [{{domain}}]({{url}}) on {{date:MMMM D, YYYY}}

{{content}}
```

The `raw` tag tells the pipeline this document came from outside the vault and
needs to be summarised before it can influence the wiki.

### The raw/ Staging Folder

For source material that doesn't come through the Web Clipper, drop files into the
matching subfolder in `raw/`:

```
raw/
├── web/        ← Web Clipper .md outputs and manual web saves
├── pdf/        ← Downloaded PDFs (reports, papers, contracts)
├── html/       ← Full-page browser saves (.html / .htm)
├── images/     ← Screenshots, diagrams, whiteboard photos
│   ├── screenshots/
│   ├── whiteboards/
│   ├── diagrams/
│   └── scans/
├── docs/       ← Office files converted to .md or .txt (via Pandoc)
└── manual/     ← Ad-hoc paste dumps, email excerpts, call notes
```

**File naming convention (all folders):**

```
YYYY-MM-DD - Source - Short descriptive title.ext
```

**How each type is processed:**

| Folder | Format | How the pipeline reads it |
| --- | --- | --- |
| `web/` | `.md` | Direct — already Markdown |
| `pdf/` | `.pdf` | Text extraction via `pdfplumber` |
| `html/` | `.html` | Stripped to plain text via `beautifulsoup4` |
| `images/` | `.png/.jpg` | Vision model describes + OCRs (planned) |
| `docs/` | `.md/.txt` | Direct after Pandoc conversion |
| `manual/` | `.md` | Direct |

**Converting Office files before dropping into `docs/`:**

```bash
# Single file
pandoc report.docx -o report.md

# Batch — all .docx in a folder
for f in raw/docs/*.docx; do pandoc "$f" -o "${f%.docx}.md"; done
```

> **git note:** Binary files (`.pdf`, `.html`, `.png`, `.docx`, …) in `raw/` are
> gitignored. Only `.md`, `.txt`, and `.gitkeep` are tracked. See [raw/README.md](raw/README.md)
> for the full reference.

---

## Presentation Generation

Marp converts `.md` slide files to PDF and PPTX. Use it directly or let the pipeline drive it.

### Marp Slide File Format

```markdown
---
marp: true
theme: default
paginate: true
---

# Slide Title

Content here

---

## Second Slide

- Bullet
- Another bullet
```

### Exporting from VS Code

With **Marp for VS Code** installed:
1. Open a `marp: true` `.md` file
2. Click the **Marp icon** in the top-right toolbar
3. Choose **Export Slide Deck** → PDF or PPTX

### Exporting from the Command Line

```bash
# PDF (requires Chrome/Chromium)
marp slides.md --pdf --output slides.pdf

# PPTX (no browser required)
marp slides.md --pptx --output slides.pptx

# HTML (self-contained, shareable)
marp slides.md --html --output slides.html

# Batch export an entire folder
marp "presentations/**/*.md" --pdf --output-dir exports/

# Use a custom theme
marp slides.md --theme custom-theme.css --pdf
```

### Pipeline Integration

The pipeline detects Marp files (`marp: true` frontmatter) and treats them differently
during ingestion — summarizing by section rather than as a flat document. After a pipeline
run you can immediately export:

```bash
# Run pipeline, then export all Marp files in the vault
python src/pipeline.py
marp "$(grep -rl 'marp: true' /path/to/vault)" --pptx --output-dir exports/
```

### Custom Themes

Place `.css` theme files in `themes/` and reference them in frontmatter:

```markdown
---
marp: true
theme: company
---
```

```bash
marp slides.md --theme themes/company.css --pdf
```

---

## Workflow Guide

### First-Time Setup (30 minutes)

```
1. Install prerequisites  →  see Installation by OS above
2. Clone this repo        →  git clone <repo-url> llm-wiki
3. Install Python deps    →  pip install -r requirements.txt
4. Copy config            →  cp config/settings.example.yaml config/settings.yaml
5. Edit settings.yaml     →  set vault.path to your Obsidian vault
6. Set API key            →  export ANTHROPIC_API_KEY="sk-ant-..."
7. First run (dry-run)    →  python src/pipeline.py --stage summarize
8. Review output          →  check wiki/ directory
```

### Starting a New Topic or Project

1. **Create a note in Obsidian** — daily note, meeting note, or project brief.
   Use tags in frontmatter to help classification:
   ```yaml
   ---
   tags: [project, q2-2025, real-estate]
   ---
   ```

2. **Create slides if needed** — new `.md` file with `marp: true`. Edit in VS Code
   with live preview from the Marp extension.

3. **Run the pipeline** — process new/changed files:
   ```bash
   python src/pipeline.py --stage summarize
   python src/pipeline.py --stage task_extract
   ```

4. **Review and approve** — check `wiki/` output, edit if needed, then commit.

### Daily Maintenance Workflow

```mermaid
flowchart LR
    CAPTURE["Capture\nObsidian notes\nWeb Clipper\nMarp slides"]
    RUN["Run pipeline\npython src/pipeline.py"]
    REVIEW["Review\ngit diff · VS Code"]
    COMMIT["Commit\ngit add wiki/\ngit commit"]
    SHARE["Export\nmarp --pptx\nmarp --pdf"]

    CAPTURE -->|"new .md files"| RUN
    RUN     -->|"wiki/ changes"| REVIEW
    REVIEW  -->|"approved"| COMMIT
    REVIEW  -->|"presentations ready"| SHARE
    COMMIT  -->|"next session"| CAPTURE
```

### Maintaining Presentations

Marp decks live alongside notes in the vault. The pipeline tracks them as a separate
document type and extracts key points into the wiki. To keep presentations current:

1. Edit the `.md` deck in Obsidian or VS Code.
2. Run `marp slides.md --pptx` to generate the latest export.
3. Run the pipeline — the wiki's topic page for that presentation updates automatically.
4. Distribute the PPTX or share the PDF.

### Keeping the Wiki Clean

- **Human-written sections** (outside `<!-- llm-wiki:managed -->` blocks) are never
  touched by the pipeline. Use those blocks for your own analysis and commentary.
- **Outdated topics** — archive by moving wiki pages to `wiki/archive/`.
- **Prompt tuning** — if summaries are off, edit the relevant file in `prompts/` and
  re-run. No code changes needed.

---

## Automation

### Option A — Scheduled Shell Script (simplest)

A cron job (Linux/macOS) or Task Scheduler task (Windows) runs the pipeline daily:

**Linux / macOS cron** (runs at 6 PM every weekday):
```bash
# crontab -e
0 18 * * 1-5 /path/to/llm-wiki/.venv/bin/python /path/to/llm-wiki/src/pipeline.py >> /path/to/llm-wiki/logs/pipeline.log 2>&1
```

**Windows Task Scheduler** — create a basic task:
- Trigger: Daily at 18:00
- Action: `C:\path\to\llm-wiki\.venv\Scripts\python.exe C:\path\to\llm-wiki\src\pipeline.py`

---

### Option B — n8n Workflow (recommended for teams)

[n8n](https://n8n.io) is an open-source workflow automation tool. Self-host it or use
n8n Cloud. Below is the recommended daily automation workflow.

**Install n8n (self-hosted):**
```bash
npm install -g n8n
n8n start
# Open http://localhost:5678
```

**Daily Wiki Update Workflow:**

```mermaid
flowchart TD
    SCHED["Schedule Trigger\n18:00 daily"]

    SCHED --> EXEC["Execute Command\npython src/pipeline.py"]

    EXEC -->|success| GIT["Git node\ngit add wiki/ · git commit"]
    EXEC -->|failure| ALERT["Send Alert\nSlack · Email · Teams\nPipeline failed — check logs"]

    GIT --> NOTIFY["Send Notification\nWiki updated — N pages changed"]
```

**Useful n8n nodes for this project:**

| Node | Use |
| --- | --- |
| `Schedule Trigger` | Daily / weekly pipeline runs |
| `Execute Command` | Run `python src/pipeline.py` |
| `Read/Write File` | Inspect or patch wiki pages |
| `Git` | Auto-commit approved wiki changes |
| `Microsoft Teams` / `Slack` | Post daily digest to a channel |
| `Webhook` | Trigger pipeline on Obsidian vault sync |
| `HTTP Request` | Call Anthropic API directly for lightweight tasks |

**n8n + Obsidian Sync Trigger:**
If your vault syncs via a cloud provider (Dropbox, iCloud, OneDrive), n8n can watch for
file changes and trigger the pipeline automatically — no manual runs needed.

---

### Option C — Claude Cowork + Scheduled Prompts

Claude Cowork (Claude for Teams / Projects) lets you run scheduled or event-driven
Claude sessions with shared project context. Use it to:

- **Run a daily digest prompt** — Claude reads yesterday's notes and posts a summary
  to your team channel.
- **Review wiki diffs** — paste a `git diff` into a Cowork session; Claude identifies
  which changes need human review.
- **Collaborative prompt tuning** — share the `prompts/` folder in a Claude Project so
  the whole team can refine how Claude summarizes your domain content.

See [Claude Cowork & VS Code Integration](#claude-cowork--vs-code-integration) below.

---

## Claude Cowork & VS Code Integration

### Claude Projects (Shared Context)

Claude Projects let your team share a persistent system prompt and reference files
across all Claude conversations. Set it up once:

1. Create a **Claude Project** named `llm-wiki` or `[Team] Knowledge Base`.
2. Upload (or paste) `CLAUDE.md` as the project's **system instructions**.
3. Upload the contents of `prompts/` as reference files.
4. Add your `config/settings.example.yaml` for context.

Now every team member working in that Project has the same shared context — Claude
knows the vault structure, document taxonomy, and output conventions without being
re-briefed each session.

### Suggested Claude Cowork Workflows

**1. Daily Digest Session**
Start a session in the shared Project every morning:
```
Review the following git diff from last night's pipeline run and give me:
1. A 3-sentence summary of what changed in the wiki
2. Any pages that need human review (flag contradictions or low-confidence summaries)
3. Any action items that appear in multiple documents (cross-doc task overlap)

<paste git diff here>
```

**2. Prompt Refinement**
When summaries are off, open a Project session and iterate on the prompt:
```
The current summarize.md prompt produces summaries that are too generic for our
real-estate domain. Here is a bad example output: [paste]. Here is what I want
instead: [paste]. Rewrite the prompt.
```
Paste the improved prompt back into `prompts/summarize.md`.

**3. New Presentation Kickoff**
```
I need to create a Marp presentation on [topic]. Based on the wiki pages in
wiki/[topic-folder]/, suggest a slide structure with section headings and
key bullets for each slide. Output as a Marp .md template.
```

**4. Wiki Health Check (weekly)**
```
Here are all the wiki pages modified this week: [paste list].
Identify: (a) pages that are stale and should be archived,
(b) topics that appear in multiple pages and should be merged,
(c) gaps — topics mentioned in wikilinks that don't have their own page yet.
```

### Claude Code (CLI)

Claude Code (`claude` CLI) is ideal for pipeline development and prompt engineering:

```bash
# Install
npm install -g @anthropic-ai/claude-code

# Start a session in the project root
cd llm-wiki
claude

# Common tasks to ask Claude Code:
# - "Add incremental processing to ingestion.py — only process files changed in the last 24h"
# - "Write a test for the frontmatter parser in ingestion.py"
# - "The synthesize stage is timing out on large vaults — add batching"
# - "Generate a new prompt for extracting glossary terms from meeting notes"
```

Claude Code reads `CLAUDE.md` automatically, so it has full project context from the
first message.

---

## Project Structure

```
llm-wiki/
├── CLAUDE.md                      # Claude Code context (auto-loaded)
├── README.md                      # This file
├── TODO.md                        # Phased task tracker
├── requirements.txt               # Python dependencies
├── .gitignore
│
├── config/
│   ├── settings.example.yaml      # Template — copy to settings.yaml
│   └── settings.yaml              # Your local config (gitignored)
│
├── prompts/                       # System prompts — edit to tune behavior
│   ├── summarize.md
│   ├── task_extract.md
│   ├── synthesize.md
│   └── wiki_update.md
│
├── src/                           # Python pipeline
│   ├── config.py                  # Settings loader
│   ├── ingestion.py               # Vault walker, classifier, wikilink extractor
│   ├── pipeline.py                # CLI entrypoint (--stage flag)
│   └── writer.py                  # Wiki page writer (managed-block preservation)
│
├── diagrams/                      # Mermaid source files (.mmd) + export scripts
│   ├── pipeline.mmd               # Main pipeline flow
│   ├── intake.mmd                 # Content intake sources
│   ├── daily-workflow.mmd         # Daily cycle diagram
│   ├── automation.mmd             # n8n / cron / Cowork automation
│   ├── generate.sh                # Export SVG + PNG (Linux / macOS)
│   ├── generate.ps1               # Export SVG + PNG (Windows PowerShell)
│   └── dist/                      # Generated SVG / PNG outputs (gitignored)
│
├── raw/                           # Source material staging area
│   ├── README.md                  # Full intake reference
│   ├── web/                       # Obsidian Web Clipper .md outputs
│   ├── pdf/                       # PDF documents
│   ├── html/                      # Saved HTML pages
│   ├── images/                    # Screenshots, diagrams, photos
│   ├── docs/                      # Office docs converted to .md
│   └── manual/                    # Ad-hoc paste captures
│
├── themes/                        # Custom Marp CSS themes (optional)
│
└── wiki/                          # Generated output (gitignored or separate repo)
```

---

## Configuration Reference

```yaml
# config/settings.yaml

vault:
  path: /absolute/path/to/obsidian/vault   # Required
  exclude_dirs:
    - .obsidian       # Obsidian internals
    - .trash          # Deleted notes
    - templates       # Template files — not source content
    - archive         # Old content you don't want re-processed
  incremental_days: 1 # Only process files modified in last N days (0 = all)

output:
  wiki_path: ./wiki   # Relative to repo root, or absolute
  auto_write: false   # true = write without prompting (use in automation)

model:
  id: claude-sonnet-4-6   # Or claude-opus-4-7 for higher quality
  max_tokens: 4096
  prompt_caching: true    # Reduces cost on large system prompts

pipeline:
  stages:
    - summarize
    - task_extract
    - synthesize
    - wiki_update
  batch_limit: 0          # 0 = no limit; set to 10 for testing
```

### Environment Variables

| Variable | Required | Description |
| --- | --- | --- |
| `ANTHROPIC_API_KEY` | Yes | Your Anthropic API key |
| `WIKI_LLM_CONFIG` | No | Override config path (default: `config/settings.yaml`) |

---

## References

### Foundational reading

**Andrej Karpathy — "LLM Wiki" (2026)**
[https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)

The direct conceptual foundation for this project. Karpathy describes a pattern in
which an LLM incrementally builds and maintains a persistent, interlinked collection
of Markdown files — the *wiki* — rather than re-deriving knowledge on every query
(as in standard RAG). Key ideas adopted here:

| Karpathy's concept | How it maps to this project |
| --- | --- |
| **Three-layer architecture** — raw sources / wiki / schema | `raw/` · `wiki/` · `CLAUDE.md` |
| **Ingest operation** — read source, update multiple wiki pages | `pipeline.py` stages 1–4 |
| **Query operation** — synthesize answers with citations | Claude Cowork sessions against `wiki/` |
| **Lint operation** — health-check for contradictions, gaps, orphan pages | Planned — see `TODO.md` |
| **index.md** — catalog of every wiki page with summaries | Planned — `wiki/index.md` |
| **log.md** — append-only record of every ingest and lint pass | Planned — `wiki/log.md` |
| **Schema document** — governs LLM conventions and workflows | `CLAUDE.md` + `prompts/*.md` |

> *"The tedious bookkeeping — updating cross-references, maintaining consistency,
> flagging contradictions — falls to the LLM, which doesn't get bored or forget.
> Humans curate sources and direct analysis; agents handle everything else."*
> — Andrej Karpathy

The core distinction from RAG: knowledge is **compiled once and kept current** through
maintenance rather than re-discovered per query. Each new source makes the wiki
richer, not just the raw corpus larger.

### Related tools & concepts

| Resource | Relevance |
| --- | --- |
| [Obsidian](https://obsidian.md) | Vault IDE and graph view for the wiki layer |
| [Obsidian Web Clipper](https://obsidian.md/clipper) | Browser extension — converts web pages to Markdown |
| [Marp](https://marp.app) | Markdown-based presentation generation (PDF / PPTX) |
| [Mermaid](https://mermaid.js.org) | Diagram-as-code, rendered natively in Obsidian and GitHub |
| [n8n](https://n8n.io) | Workflow automation for scheduled pipeline runs |
| [Agric & Daniel — "Claude + Obsidian: AI Second Brain"](https://agricidaniel.com/blog/claude-obsidian-ai-second-brain) | Alternative implementation using a more complex harness — useful reference for advanced automation patterns |
| [Vannevar Bush — "As We May Think" (1945)](https://www.theatlantic.com/magazine/archive/1945/07/as-we-may-think/303881/) | Original Memex concept — the philosophical ancestor of the LLM wiki |
