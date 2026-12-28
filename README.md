# Memory Discipline

The write discipline for a curated, file-backed memory: every change is retrieved for first, decided once over explicit candidates, and committed — so memory edits are reviewable history instead of silent mutation.

## 🎯 TL;DR

- **Blocks are labelled and limited.** Memory lives in Markdown files with frontmatter: label, description, character limit, read-only flag, value. Edits that would exceed a limit or touch a read-only block are refused in the open, never truncated.
- **Git is the history.** The block directory must be a git repository; one applied batch is one commit.
- **One decision per batch.** A pipeline retrieves relevant blocks, makes a single decider call over integer-mapped candidates, and applies ADD / UPDATE / DELETE / NONE with per-event refusals recorded.
- **Integer mapping is the guardrail.** A decider that references a target by anything but a valid integer index voids the whole batch.

Status: public repo, built in November 2026 and not actively developed since. The decider is injected by the caller — this package holds no model call and no telemetry.

## 🧭 What it does and why

A memory that an automated process can rewrite freely will drift: facts get overwritten, duplicates accumulate, and nobody can reconstruct why. This package makes memory writes behave like code changes — proposed against retrieved context, decided explicitly, applied atomically, and committed where they can be read back.

## 🏗️ How it is put together

```text
  new facts
      |
      v
  +-------------------+     +-------------------+
  |  retrieve         | --> |  decide (one call)|
  |  relevant blocks  |     |  ADD / UPDATE /   |
  +-------------------+     |  DELETE / NONE    |
                            |  by integer index |
                            +-------------------+
                                     |
                                     v
  +-------------------+     +-------------------+
  |  mutations.jsonl  | <-- |  apply            |
  |  audit index      |     |  refusals recorded|
  +-------------------+     +-------------------+
                                     |
                                     v
                            git commit (one batch)
```

## ▶️ Where it runs

In-process, wherever Python 3 and git run. The store is a local directory of Markdown block files inside a git repository. Judgment and metering belong to the caller's decider; this package is the discipline around it.

## 🧪 Worked example (synthetic)

A block with a 40-character limit refuses an edit that would overflow it:

```python
from memory_discipline.block import Block

block = Block(label="prefs", value="User prefers tea.", limit=40)
block.append(" No sugar.")     # fits: 28 characters
block.append("x" * 40)
# raises BlockError: block 'prefs' would exceed its limit
# (69 > 40 chars) — refused, not truncated
```

Refusal instead of truncation is the point: the caller decides what to drop, explicitly.

## 🗂️ Folder map

```text
memory_discipline/   block.py (labelled, limited units),
                     store.py (git-backed block directory),
                     pipeline.py (retrieve, decide, apply)
tests/               unit tests
docs/                architecture, deployment, security notes
```

## 🚀 Run and test

```bash
python -m pytest -q
```

Import the package from your own curation code, supplying your own decider function.

## 📜 Version history

- **2026-11-29** — Blocks, git-backed store, and the retrieve-decide-apply pipeline land with tests.
- **2026-12-16** — Documentation standardized: this README, the `docs/` guides, and core repo files.

## 📄 License

Apache-2.0 — see `LICENSE`. Copyright (c) 2026 Saurabh Seshabhattar.
