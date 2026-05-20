"""Write or update .md wiki pages. Preserves human-written sections."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path


_MANAGED_HEADER = "<!-- llm-wiki:managed -->"
_MANAGED_FOOTER = "<!-- /llm-wiki:managed -->"


def _wrap_managed(content: str) -> str:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return f"{_MANAGED_HEADER}\n<!-- updated: {ts} -->\n\n{content}\n\n{_MANAGED_FOOTER}"


def _merge(existing: str, new_managed: str) -> str:
    """Replace the managed block in an existing page, preserve everything else."""
    if _MANAGED_HEADER in existing:
        start = existing.index(_MANAGED_HEADER)
        end = existing.index(_MANAGED_FOOTER) + len(_MANAGED_FOOTER)
        return existing[:start] + new_managed + existing[end:]
    # No managed block yet — append
    return existing.rstrip() + "\n\n" + new_managed


def write_wiki_page(path: Path, content: str, auto_write: bool = False) -> None:
    managed_block = _wrap_managed(content)

    if path.exists():
        existing = path.read_text(encoding="utf-8")
        merged = _merge(existing, managed_block)
    else:
        merged = managed_block

    if not auto_write:
        print(f"\n--- Preview: {path} ---\n{merged[:500]}{'...' if len(merged) > 500 else ''}")
        answer = input("Write this page? [y/N] ").strip().lower()
        if answer != "y":
            print(f"  Skipped: {path}")
            return

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(merged, encoding="utf-8")
    print(f"  Written: {path}")
