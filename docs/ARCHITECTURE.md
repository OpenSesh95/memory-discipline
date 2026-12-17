# Architecture — memory-discipline

## 🎯 TL;DR

Three modules: blocks, a git-backed store, and a retrieve-decide-apply pipeline. Judgment is injected; discipline is local.

## 🧩 Parts

- **`block.py`** — labelled, character-limited memory units as Markdown with YAML frontmatter. Edit verbs (append, replace, rethink) enforce the limit and read-only flag by refusal.
- **`store.py`** — the block directory, which must be a git repository. One applied batch is one commit.
- **`pipeline.py`** — retrieve relevant blocks, one decider call over integer-mapped candidates emitting ADD / UPDATE / DELETE / NONE, then apply with per-event refusals recorded in `mutations.jsonl`.

## 🔁 Flow

Facts arrive → relevant blocks retrieved → one decision over indexed candidates → applied atomically → committed, with an audit line per event.
