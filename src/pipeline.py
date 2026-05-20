"""Main LLM pipeline orchestrator. Run via: python src/pipeline.py [--stage STAGE]"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import anthropic

from config import load_settings
from ingestion import walk_vault, Document
from writer import write_wiki_page

PROMPT_DIR = Path(__file__).parent.parent / "prompts"


def _load_prompt(name: str) -> str:
    p = PROMPT_DIR / f"{name}.md"
    if not p.exists():
        raise FileNotFoundError(f"Prompt not found: {p}")
    return p.read_text(encoding="utf-8")


def _call_claude(
    client: anthropic.Anthropic,
    system: str,
    user: str,
    model_id: str,
    max_tokens: int,
    use_cache: bool,
) -> str:
    system_block: list = [{"type": "text", "text": system}]
    if use_cache:
        system_block[0]["cache_control"] = {"type": "ephemeral"}

    response = client.messages.create(
        model=model_id,
        max_tokens=max_tokens,
        system=system_block,
        messages=[{"role": "user", "content": user}],
    )
    return response.content[0].text


# ---------------------------------------------------------------------------
# Pipeline stages
# ---------------------------------------------------------------------------

def stage_summarize(docs: list[Document], client, settings) -> dict[str, str]:
    """Return {doc_title: summary_text} for each document."""
    system = _load_prompt("summarize")
    summaries: dict[str, str] = {}

    for doc in docs:
        user_msg = f"# {doc.title}\n\nDocument type: {doc.doc_type}\n\n{doc.body}"
        summary = _call_claude(
            client,
            system=system,
            user=user_msg,
            model_id=settings.model.id,
            max_tokens=settings.model.max_tokens,
            use_cache=settings.model.prompt_caching,
        )
        summaries[doc.title] = summary
        print(f"  ✓ Summarized: {doc.title}")

    return summaries


def stage_task_extract(docs: list[Document], client, settings) -> dict[str, str]:
    """Return {doc_title: extracted_tasks_text}."""
    system = _load_prompt("task_extract")
    tasks: dict[str, str] = {}

    for doc in docs:
        user_msg = doc.body
        result = _call_claude(
            client,
            system=system,
            user=user_msg,
            model_id=settings.model.id,
            max_tokens=settings.model.max_tokens,
            use_cache=settings.model.prompt_caching,
        )
        tasks[doc.title] = result
        print(f"  ✓ Tasks extracted: {doc.title}")

    return tasks


def stage_synthesize(summaries: dict[str, str], client, settings) -> str:
    """Synthesize all summaries into a single cross-document overview."""
    system = _load_prompt("synthesize")
    combined = "\n\n---\n\n".join(
        f"## {title}\n\n{summary}" for title, summary in summaries.items()
    )
    result = _call_claude(
        client,
        system=system,
        user=combined,
        model_id=settings.model.id,
        max_tokens=settings.model.max_tokens,
        use_cache=settings.model.prompt_caching,
    )
    print("  ✓ Synthesis complete")
    return result


def stage_wiki_update(synthesis: str, tasks: dict[str, str], settings) -> None:
    """Write output wiki pages."""
    wiki_path = settings.output.wiki_path
    wiki_path.mkdir(parents=True, exist_ok=True)

    # Write overview page
    write_wiki_page(
        path=wiki_path / "overview.md",
        content=synthesis,
        auto_write=settings.output.auto_write,
    )

    # Write tasks page
    tasks_content = "\n\n".join(
        f"## {title}\n\n{body}" for title, body in tasks.items()
    )
    write_wiki_page(
        path=wiki_path / "tasks.md",
        content=tasks_content,
        auto_write=settings.output.auto_write,
    )

    print("  ✓ Wiki pages written")


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="llm-wiki pipeline")
    parser.add_argument(
        "--stage",
        choices=["summarize", "task_extract", "synthesize", "wiki_update", "all"],
        default="all",
        help="Pipeline stage to run (default: all)",
    )
    parser.add_argument("--config", default="config/settings.yaml", help="Path to settings.yaml")
    args = parser.parse_args()

    settings = load_settings(args.config)
    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env

    print(f"Scanning vault: {settings.vault.path}")
    docs = list(walk_vault(settings.vault.path, settings.vault.exclude_dirs))
    print(f"Found {len(docs)} documents")

    if settings.pipeline.batch_limit > 0:
        docs = docs[: settings.pipeline.batch_limit]

    active_stages = (
        settings.pipeline.stages if args.stage == "all" else [args.stage]
    )

    summaries: dict[str, str] = {}
    tasks: dict[str, str] = {}
    synthesis: str = ""

    for stage in active_stages:
        print(f"\n── Stage: {stage}")
        if stage == "summarize":
            summaries = stage_summarize(docs, client, settings)
        elif stage == "task_extract":
            tasks = stage_task_extract(docs, client, settings)
        elif stage == "synthesize":
            if not summaries:
                print("  ⚠ No summaries available — run 'summarize' first")
            else:
                synthesis = stage_synthesize(summaries, client, settings)
        elif stage == "wiki_update":
            stage_wiki_update(synthesis, tasks, settings)

    print("\nDone.")


if __name__ == "__main__":
    main()
