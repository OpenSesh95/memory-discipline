# memory-discipline

The write discipline for a curated, file-backed memory:
every change is retrieved-for, decided once, and committed.

- **Blocks** (`memory_discipline/block.py`): labelled,
  char-limited units (label · description · limit ·
  read_only · value) as Markdown files with YAML
  frontmatter. Edit verbs: append · replace · rethink —
  each enforces the limit and the read-only flag, refusing
  in the open rather than truncating.
- **The store** (`memory_discipline/store.py`): the block
  directory must be a git repository. Git is the mutation
  history; one applied batch is one commit.
- **The pipeline** (`memory_discipline/pipeline.py`):
  retrieve-before-decide → ONE decider call over
  integer-mapped candidates emitting ADD / UPDATE /
  DELETE / NONE → apply with per-event refusals recorded.
  A decider that references a target by anything but a
  valid integer index voids the whole batch — the mapping
  is the anti-hallucination device. Every event, applied
  or refused, lands in `mutations.jsonl`, the event-level
  audit index beside git's history.

The decider is injected — the curation pass supplies its
own judgment and metering; this package holds no model
call and no telemetry. Patterns: Mem0's phased pipeline +
Letta's block/memfs discipline (PROVENANCE.md).
