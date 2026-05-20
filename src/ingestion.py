"""Walk an Obsidian vault, parse .md files, classify document type."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator, Optional

import frontmatter  # python-frontmatter


DOC_TYPES = {"note", "meeting", "project", "marp", "unknown"}

_WIKILINK_RE = re.compile(r"\[\[([^\[\]|]+)(?:\|[^\[\]]+)?\]\]")


@dataclass
class Document:
    path: Path
    doc_type: str  # one of DOC_TYPES
    frontmatter: dict = field(default_factory=dict)
    body: str = ""
    wikilinks: list[str] = field(default_factory=list)

    @property
    def title(self) -> str:
        return self.frontmatter.get("title") or self.path.stem

    @property
    def relative_path(self) -> str:
        return str(self.path)


def _classify(fm: dict, body: str) -> str:
    """Infer document type from frontmatter and body heuristics."""
    if fm.get("marp"):
        return "marp"
    tags = fm.get("tags", [])
    if isinstance(tags, str):
        tags = [tags]
    tags_lower = [t.lower() for t in tags]
    if "meeting" in tags_lower or "meeting-notes" in tags_lower:
        return "meeting"
    if "project" in tags_lower:
        return "project"
    # Heading heuristic: "Meeting Notes" in first 200 chars
    snippet = body[:200].lower()
    if "meeting notes" in snippet or "meeting minutes" in snippet:
        return "meeting"
    return "note"


def _extract_wikilinks(text: str) -> list[str]:
    return _WIKILINK_RE.findall(text)


def load_document(path: Path) -> Optional[Document]:
    """Parse a single .md file. Returns None on read error."""
    try:
        post = frontmatter.load(str(path))
    except Exception:
        return None

    fm = dict(post.metadata)
    body = post.content
    doc_type = _classify(fm, body)
    links = _extract_wikilinks(body)

    return Document(path=path, doc_type=doc_type, frontmatter=fm, body=body, wikilinks=links)


def walk_vault(vault_path: Path, exclude_dirs: list[str]) -> Iterator[Document]:
    """Yield Document objects for every .md file in the vault."""
    exclude = set(exclude_dirs)

    for md_file in vault_path.rglob("*.md"):
        # Skip excluded directories
        if any(part in exclude for part in md_file.parts):
            continue

        doc = load_document(md_file)
        if doc is not None:
            yield doc
