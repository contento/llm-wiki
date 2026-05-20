# TODO — llm-wiki

Track active work here. Move items to DONE when complete; archive by sprint.

---

## Phase 1 — Foundation

- [ ] Decide Python version and create `pyproject.toml` / `requirements.txt`
- [ ] Write `config/settings.example.yaml` with all supported keys documented
- [ ] Implement `src/config.py` — load, validate, and expose settings
- [ ] Set up `.gitignore` (vault paths, local config, `wiki/` if not committed)
- [ ] Initialize git repo

## Phase 2 — Ingestion

- [ ] `src/ingestion.py`: recursive vault walker (respects `exclude_dirs`)
- [ ] YAML frontmatter parser (use `python-frontmatter` or `pyyaml`)
- [ ] Document type classifier: `note | meeting | project | marp | unknown`
- [ ] Marp detection: `marp: true` in frontmatter → type = `marp`
- [ ] Obsidian `[[wikilink]]` extractor (for building a local graph)
- [ ] Incremental mode: track file mtimes, only process changed files

## Phase 3 — Prompts

- [ ] `prompts/summarize.md` — summarize a single document; preserve key terms
- [ ] `prompts/task_extract.md` — extract action items, decisions, open questions
- [ ] `prompts/synthesize.md` — cross-reference multiple summaries into a topic page
- [ ] `prompts/wiki_update.md` — write or update a structured wiki page

## Phase 4 — LLM Pipeline

- [ ] `src/pipeline.py`: CLI entrypoint with `--stage` flag
- [ ] Stage: **summarize** — call Claude per document, cache system prompt
- [ ] Stage: **task_extract** — pull tasks/decisions from summaries
- [ ] Stage: **synthesize** — group by topic, generate cross-doc synthesis
- [ ] Stage: **wiki_update** — write output to `wiki/` via `writer.py`
- [ ] Prompt caching: use `cache_control` on large static system prompts

## Phase 5 — Output Writer

- [ ] `src/writer.py`: create or update `.md` wiki pages
- [ ] Preserve existing human-written sections (marked blocks)
- [ ] Generate `[[wikilinks]]` between related pages
- [ ] Auto-generate index pages per top-level topic
- [ ] `wiki/index.md` — catalog of every wiki page with summaries; updated on each ingest (Karpathy pattern)
- [ ] `wiki/log.md` — append-only record of every ingest, query, and lint pass with ISO timestamp (Karpathy pattern)

## Phase 6 — Lint Operation (Karpathy)

See: <https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f>

- [ ] `prompts/lint.md` — system prompt for wiki health-check
- [ ] Lint checks: contradictions between pages, stale claims, orphan pages (no inbound wikilinks), missing cross-references
- [ ] `src/pipeline.py --stage lint` — run lint pass, append findings to `wiki/log.md`
- [ ] Output: `wiki/lint-report.md` with categorised issues and suggested fixes

## Phase 7 — UX / Workflow Polish

- [ ] Dry-run mode: print proposed changes without writing
- [ ] Review mode: show diff of proposed wiki updates
- [ ] Obsidian plugin hook (optional stretch goal)

---

## Done

_(move completed items here)_
