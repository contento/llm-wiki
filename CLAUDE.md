# llm-wiki — Claude Code Context

## Purpose

This project is an implementation of Andrej Karpathy's **LLM Wiki** pattern
(<https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f>).

Claude acts as a tireless knowledge worker that ingests source materials and maintains
a structured Obsidian wiki. The human takes the role of **Agent Technician** — curating
inputs and providing high-level guidance while the LLM handles the documentation
bookkeeping.

The key distinction from RAG: knowledge is **compiled once and kept current** through
maintenance, not re-derived on every query. Each new source makes the wiki richer.

## Architecture (Karpathy three-layer model)

| Layer | Role | This project |
| --- | --- | --- |
| **Raw sources** | Immutable inputs — never modified by the LLM | `raw/` + Obsidian vault |
| **Wiki** | LLM-maintained Markdown pages, summaries, cross-refs | `wiki/` |
| **Schema** | Conventions that govern LLM behaviour and output format | `CLAUDE.md` + `prompts/` |

### Three core operations

| Operation | Description | Implementation |
| --- | --- | --- |
| **Ingest** | Read new source → update multiple wiki pages → append to `wiki/log.md` | `pipeline.py` stages 1–4 |
| **Query** | Answer a question by synthesizing across wiki pages with citations | Claude Cowork / ad-hoc |
| **Lint** | Health-check: contradictions, stale claims, orphan pages, missing links | `prompts/lint.md` (planned) |

### Inputs
- **Obsidian vault**: Local `.md` notes — daily notes, meeting notes, project files
- **Marp presentations**: `.md` files with `marp: true` frontmatter
- **`raw/` staging area**: web clips, PDFs, HTML, images, docs

### Pipeline stages (in `src/`)

1. `ingestion.py` — walk vault + raw/, parse frontmatter, classify document type
2. `pipeline.py` — orchestrate LLM calls per stage
3. `writer.py` — write/update structured output wiki pages

### Special wiki files

- **`wiki/index.md`** — catalog of every wiki page with summaries, updated on each ingest
- **`wiki/log.md`** — append-only record of every ingest, query, and lint pass

### Output
Structured `.md` wiki files, Obsidian-compatible (frontmatter + `[[wikilinks]]`).

## File Structure

```
llm-wiki/
├── CLAUDE.md
├── README.md
├── TODO.md
├── config/
│   └── settings.yaml          # Vault paths, model, output directory
├── prompts/
│   ├── summarize.md           # System prompt: summarize a source document
│   ├── synthesize.md          # System prompt: cross-reference + connect topics
│   ├── task_extract.md        # System prompt: extract tasks / decisions / questions
│   └── wiki_update.md         # System prompt: write or update a wiki page
├── src/
│   ├── config.py              # Load and validate settings.yaml
│   ├── ingestion.py           # Vault walker, frontmatter parser, Marp detector
│   ├── pipeline.py            # Main LLM pipeline orchestration
│   └── writer.py              # Wiki page writer / updater
└── wiki/                      # Output knowledge base (gitignored or committed separately)
```

## Key Conventions

- All source and output files are `.md`
- Marp files are identified by `marp: true` in YAML frontmatter
- Obsidian `[[wikilink]]` syntax must be preserved in outputs
- Outputs use consistent YAML frontmatter: `tags`, `updated`, `source_files`
- The LLM never deletes existing wiki sections — it appends or updates within marked blocks

## Working with the Codebase

- **Model**: Claude (`claude-sonnet-4-6` default, configurable in `settings.yaml`)
- **SDK**: `anthropic` Python SDK with prompt caching enabled on large system prompts
- **Config**: all vault/output paths live in `config/settings.yaml`, never hardcoded
- **Prompts**: system prompts live in `prompts/` as `.md` files, loaded at runtime

## Agent Technician Workflow

The intended human workflow:
1. Take notes / build slides as normal in Obsidian / Marp
2. Run `python src/pipeline.py` (or a specific stage)
3. Review LLM-generated changes in the `wiki/` output directory
4. Accept, edit, or reject before committing

## Current Status

Project initialization — see TODO.md for active tasks.
