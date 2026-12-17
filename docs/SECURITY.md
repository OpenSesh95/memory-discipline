# Security — memory-discipline

## 🎯 TL;DR

Memory writes are treated like code changes: explicit, bounded, and reversible.

## 🛡️ Rules

- **Refuse, never truncate.** Over-limit and read-only edits fail loudly.
- **Integer-mapped targets.** A decision referencing a block by label or any invalid index voids the batch.
- **One batch, one commit.** Applied changes are atomic in git history; refusals are recorded in the audit index, not dropped.
- **No hidden calls.** The package contains no model call and no telemetry.
