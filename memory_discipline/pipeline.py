"""The phased write pipeline — Mem0's discipline, file-scale.

Phase 1 RETRIEVE: before any decision, the existing blocks a
new fact may touch are gathered (deterministic lexical overlap
— at file scale the estate's memory has not outgrown it; the
hybrid-search machinery is a held item, not this one's).

Phase 2 DECIDE: ONE decider call. The decider (injected; the
curation pass supplies its own) sees the new facts and the
candidates referenced by INTEGER INDEX ONLY — never by label
or id. It returns events: ADD / UPDATE / DELETE / NONE. An
event naming a target by anything but a valid integer index
refuses the WHOLE batch: the integer mapping is the
anti-hallucination device, and a decider that invents a
reference has voided its other judgments too.

Phase 3 APPLY: events execute against the blocks (ADD creates
· UPDATE appends via the block verbs · DELETE removes the
block · NONE records and moves on), enforcing read_only and
char limits per event — a refused event is recorded with its
reason and does not silently pass. The batch lands as ONE
git commit, and every event (applied or refused) is appended
to the mutation index (mutations.jsonl) — git is the history
of record; the index is the event-level audit trail.
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

from .block import Block, BlockError
from .store import GitBlockStore

EVENTS = ("ADD", "UPDATE", "DELETE", "NONE")
_TOKEN = re.compile(r"[a-z0-9]{3,}")


class PipelineError(ValueError):
    pass


def _tokens(text: str) -> set[str]:
    return set(_TOKEN.findall(text.lower()))


def retrieve(store: GitBlockStore, facts: list[str], limit: int = 10) -> list[Block]:
    """Phase 1: candidate blocks sharing vocabulary with the facts."""
    wanted = set()
    for f in facts:
        wanted |= _tokens(f)
    scored = []
    for block in store.all():
        overlap = len(wanted & _tokens(block.label + " " + block.value))
        if overlap:
            scored.append((overlap, block.label, block))
    scored.sort(key=lambda t: (-t[0], t[1]))
    return [b for _, _, b in scored[:limit]]


def run_pipeline(store: GitBlockStore, facts: list[str], decider, *,
                 new_block_limit: int = 5000) -> dict:
    """Run one curation batch. decider(facts, candidates) -> events,
    where candidates are dicts {idx, label, value} and each event is
    {event, target_idx|None, label (ADD), text}."""
    candidates = retrieve(store, facts)
    view = [{"idx": i, "label": b.label, "value": b.value}
            for i, b in enumerate(candidates)]
    events = decider(list(facts), view)

    # Validate the whole batch BEFORE applying anything.
    if not isinstance(events, list):
        raise PipelineError("decider must return a list of events")
    for ev in events:
        if not isinstance(ev, dict) or ev.get("event") not in EVENTS:
            raise PipelineError(f"bad event: {ev!r}")
        if ev["event"] in ("UPDATE", "DELETE"):
            idx = ev.get("target_idx")
            if not isinstance(idx, int) or isinstance(idx, bool) or not (0 <= idx < len(candidates)):
                raise PipelineError(
                    f"{ev['event']} target must be an integer index into the "
                    f"candidate list (got {idx!r}) — the batch is refused whole")

    applied, refused = [], []
    for ev in events:
        try:
            if ev["event"] == "ADD":
                label = ev.get("label") or ""
                if not label or store.get(label) is not None:
                    raise BlockError(f"ADD needs a fresh label, got {label!r}")
                store.put(Block(label=label, value=ev.get("text", ""), limit=new_block_limit))
                applied.append({"event": "ADD", "label": label})
            elif ev["event"] == "UPDATE":
                block = candidates[ev["target_idx"]]
                live = store.get(block.label)
                live.append(ev.get("text", ""))
                store.put(live)
                applied.append({"event": "UPDATE", "label": block.label})
            elif ev["event"] == "DELETE":
                block = candidates[ev["target_idx"]]
                if block.read_only:
                    raise BlockError(f"block {block.label!r} is read-only")
                store.delete(block.label)
                applied.append({"event": "DELETE", "label": block.label})
            else:  # NONE
                applied.append({"event": "NONE", "label": None})
        except BlockError as e:
            refused.append({"event": ev["event"], "reason": str(e)})

    sha = None
    if applied:
        summary = ", ".join(f"{a['event']}:{a['label'] or '-'}" for a in applied)
        sha = store.commit_batch(f"memory batch: {summary}"[:200])
    record = {"ts": time.time(), "facts": len(facts), "applied": applied,
              "refused": refused, "commit": sha}
    with open(Path(store.root) / "mutations.jsonl", "a") as fh:
        fh.write(json.dumps(record) + "\n")
    return record
