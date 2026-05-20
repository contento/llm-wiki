# Diagrams

Source files (`.mmd`) are the single source of truth.
Exported SVG/PNG assets live in `dist/` (gitignored — regenerate with `generate.sh` / `generate.ps1`).

> GitHub renders the Mermaid blocks below natively.
> VS Code: install [Markdown Preview Mermaid Support](https://marketplace.visualstudio.com/items?itemName=bierner.markdown-mermaid).
> Obsidian: built-in, no plugin needed.

---

## Pipeline ([pipeline.mmd](pipeline.mmd))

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

---

## Content Intake ([intake.mmd](intake.mmd))

```mermaid
flowchart LR
    subgraph VAULT["Obsidian Vault"]
        DN["Daily Notes"]
        MN["Meeting Notes"]
        PB["Project Briefs"]
        MS["Marp Slides"]
    end

    subgraph RAW["raw/ Staging"]
        WC["web/\nWeb Clipper .md"]
        PD["pdf/\nPDF documents"]
        HT["html/\nSaved pages"]
        IM["images/\nScreenshots · diagrams"]
        DC["docs/\nOffice → .md"]
        MAN["manual/\nPaste dumps"]
    end

    subgraph BROWSER["Browser"]
        EXT["Obsidian\nWeb Clipper\nextension"]
    end

    PAGE["Any web page"] --> EXT
    EXT -->|"saves as .md"| WC
    VAULT --> INGEST["ingestion.py"]
    RAW   --> INGEST
```

---

## Daily Workflow ([daily-workflow.mmd](daily-workflow.mmd))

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

---

## Automation ([automation.mmd](automation.mmd))

```mermaid
flowchart TD
    subgraph TRIGGERS["Triggers"]
        SCHED["Schedule\n18:00 daily"]
        WEBHOOK["Webhook\nvault sync event"]
    end

    subgraph RUNNER["Runner — choose one"]
        N8N["n8n workflow"]
        CRON["cron / Task Scheduler"]
        COWORK["Claude Cowork\nscheduled prompt"]
    end

    subgraph ACTIONS["Actions"]
        PIPE["python src/pipeline.py"]
        GIT["git commit wiki/"]
        NOTIFY["Notify team\nSlack · Teams · Email"]
    end

    SCHED   --> N8N
    WEBHOOK --> N8N
    SCHED   --> CRON
    SCHED   --> COWORK

    N8N    --> PIPE
    CRON   --> PIPE
    COWORK --> PIPE

    PIPE --> GIT --> NOTIFY
```

---

## Exporting to SVG / PNG

Requires [`mmdc`](https://github.com/mermaid-js/mermaid-cli):

```bash
npm install -g @mermaid-js/mermaid-cli
```

```bash
# Linux / macOS — all diagrams
./diagrams/generate.sh

# Linux / macOS — single diagram
./diagrams/generate.sh pipeline

# Windows PowerShell — all diagrams
.\diagrams\generate.ps1

# Windows PowerShell — single diagram
.\diagrams\generate.ps1 -Name pipeline
```

Outputs land in `diagrams/dist/` as both `.svg` and `.png`.
Use SVGs in Marp slides: `![Pipeline](../diagrams/dist/pipeline.svg)`
