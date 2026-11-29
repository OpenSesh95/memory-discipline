"""Proofs for the memory-write discipline (shortlist item 10)."""
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from memory_discipline.block import Block, BlockError
from memory_discipline.pipeline import run_pipeline, PipelineError
from memory_discipline.store import GitBlockStore


@pytest.fixture()
def store(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.email", "t@t"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.name", "t"], check=True)
    s = GitBlockStore(tmp_path)
    s.put(Block(label="prefs", value="User prefers tea in the morning.", limit=200))
    s.put(Block(label="locked", value="A standing fact.", read_only=True))
    s.commit_batch("seed")
    return s


def test_integer_mapping_is_enforced(store):
    def bad_decider(facts, candidates):
        return [{"event": "UPDATE", "target_idx": "prefs", "text": "x"}]  # a label, not an index
    with pytest.raises(PipelineError):
        run_pipeline(store, ["tea preference changed"], bad_decider)
    assert store.get("prefs").value == "User prefers tea in the morning."  # nothing written


def test_retrieve_before_decide_and_lifecycle(store):
    seen = {}

    def decider(facts, candidates):
        seen["candidates"] = candidates
        assert candidates and candidates[0]["label"] == "prefs"  # retrieved by overlap
        return [
            {"event": "UPDATE", "target_idx": 0, "text": "User now prefers coffee."},
            {"event": "ADD", "label": "routine", "text": "Walks on Sunday mornings."},
            {"event": "NONE"},
        ]

    rec = run_pipeline(store, ["tea preference update", "sunday walks"], decider)
    assert "coffee" in store.get("prefs").value
    assert store.get("routine") is not None
    assert rec["commit"] and len(store.history()) == 2  # seed + exactly one batch commit


def test_read_only_and_limit_refusals_are_recorded(store):
    def decider(facts, candidates):
        idx = next(c["idx"] for c in candidates if c["label"] == "locked")
        return [{"event": "DELETE", "target_idx": idx}]
    rec = run_pipeline(store, ["standing fact removal"], decider)
    assert rec["refused"] and store.get("locked") is not None

    b = Block(label="x", value="12345", limit=6)
    with pytest.raises(BlockError):
        b.append("overflow")


def test_frontmatter_merge_preserves_fields():
    existing = Block(label="prefs", value="old", description="keep me", limit=200,
                     metadata={"source": "seed"})
    incoming = Block(label="prefs", value="new")
    merged = Block.merge_frontmatter(existing, incoming)
    assert merged.value == "new" and merged.description == "keep me"
    assert merged.limit == 200 and merged.metadata == {"source": "seed"}
    rt = Block.from_markdown(merged.to_markdown())
    assert rt.value == "new" and rt.description == "keep me" and rt.limit == 200
