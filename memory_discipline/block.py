"""Memory blocks — Letta's block discipline on Markdown files.

A Block is a labelled, char-limited unit of curated memory
(label · description · limit · read_only · value), stored as a
Markdown file with YAML frontmatter — the memfs shape: the
file is the source of truth, the frontmatter carries the
schema (description / read_only / limit / metadata), the body
is the value.

Edit verbs (Letta's trio): append · replace (exact-match;
replacing with "" deletes the span) · rethink (full rewrite).
Every verb enforces the block's char limit and its read_only
flag — a block that refuses an edit refuses it in the open,
with the reason, never by silent truncation.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field


class BlockError(ValueError):
    pass


@dataclass
class Block:
    label: str
    value: str = ""
    description: str = ""
    limit: int = 5000
    read_only: bool = False
    metadata: dict = field(default_factory=dict)

    def _check_writable(self, new_value: str) -> None:
        if self.read_only:
            raise BlockError(f"block {self.label!r} is read-only")
        if len(new_value) > self.limit:
            raise BlockError(
                f"block {self.label!r} would exceed its limit "
                f"({len(new_value)} > {self.limit} chars) — refused, not truncated")

    def append(self, text: str) -> None:
        new = (self.value + ("\n" if self.value and text else "") + text) if text else self.value
        self._check_writable(new)
        self.value = new

    def replace(self, old: str, new: str) -> None:
        if old not in self.value:
            raise BlockError(f"replace target not found in block {self.label!r}")
        out = self.value.replace(old, new, 1)
        self._check_writable(out)
        self.value = out

    def rethink(self, new_value: str) -> None:
        self._check_writable(new_value)
        self.value = new_value

    # -- Markdown + frontmatter -------------------------------------
    def to_markdown(self) -> str:
        fm = [f"label: {self.label}", f"description: {self.description}",
              f"limit: {self.limit}", f"read_only: {str(self.read_only).lower()}"]
        for k in sorted(self.metadata):
            fm.append(f"{k}: {self.metadata[k]}")
        return "---\n" + "\n".join(fm) + "\n---\n\n" + self.value + "\n"

    @staticmethod
    def from_markdown(text: str) -> "Block":
        m = re.match(r"^---\n(.*?)\n---\n\n?(.*)$", text, re.S)
        if not m:
            raise BlockError("block file has no frontmatter")
        meta = {}
        for line in m.group(1).splitlines():
            if ": " in line:
                k, v = line.split(": ", 1)
                meta[k.strip()] = v.strip()
        known = {"label", "description", "limit", "read_only"}
        return Block(
            label=meta.get("label", ""),
            value=m.group(2).rstrip("\n"),
            description=meta.get("description", ""),
            limit=int(meta.get("limit", 5000)),
            read_only=meta.get("read_only", "false") == "true",
            metadata={k: v for k, v in meta.items() if k not in known},
        )

    @staticmethod
    def merge_frontmatter(existing: "Block", incoming: "Block") -> "Block":
        """Frontmatter merge: incoming wins per-field, but fields
        the incoming block does not carry are preserved from the
        existing one — a rewrite of the value must not silently
        drop the block's description, limit, or metadata."""
        return Block(
            label=incoming.label or existing.label,
            value=incoming.value,
            description=incoming.description or existing.description,
            limit=incoming.limit if incoming.limit != 5000 else existing.limit,
            read_only=incoming.read_only or existing.read_only,
            metadata={**existing.metadata, **incoming.metadata},
        )
