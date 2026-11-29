"""The git-backed block store — git is the mutation history.

Blocks live as Markdown files in a directory that MUST be a
git repository (the store refuses otherwise, fail-closed:
a memory whose history is not recorded is not this store's
memory). Writes go to the files first, then ONE commit per
applied decision batch — the write-through ordering of the
memfs shape (durable store first; any index is a cache that
can be rebuilt from the files + git log).
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from .block import Block, BlockError


class StoreError(RuntimeError):
    pass


class GitBlockStore:
    def __init__(self, root: str | Path):
        self.root = Path(root)
        if not (self.root / ".git").exists():
            raise StoreError(f"{self.root} is not a git repository — the store requires git history")
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, label: str) -> Path:
        return self.root / f"{label}.md"

    def _git(self, *args: str) -> str:
        r = subprocess.run(["git", "-C", str(self.root), *args],
                           capture_output=True, text=True)
        if r.returncode != 0:
            raise StoreError(f"git {' '.join(args)} failed: {r.stderr.strip()}")
        return r.stdout

    def get(self, label: str) -> Block | None:
        p = self._path(label)
        return Block.from_markdown(p.read_text()) if p.exists() else None

    def all(self) -> list[Block]:
        return [Block.from_markdown(p.read_text())
                for p in sorted(self.root.glob("*.md"))]

    def put(self, block: Block) -> None:
        self._path(block.label).write_text(block.to_markdown())

    def delete(self, label: str) -> None:
        p = self._path(label)
        if not p.exists():
            raise BlockError(f"no such block: {label!r}")
        p.unlink()

    def commit_batch(self, message: str) -> str:
        """Stage everything and commit as one batch; returns the sha."""
        self._git("add", "-A")
        self._git("commit", "-q", "-m", message)
        return self._git("rev-parse", "HEAD").strip()

    def history(self) -> list[str]:
        out = self._git("log", "--format=%H %s")
        return [line for line in out.splitlines() if line]
