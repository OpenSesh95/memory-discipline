# Rollback — memory-discipline

One command, one receipt. Undo by receipt id, never by hand-editing state.

## Procedure
1. Identify the receipt id of the bad promotion/change (ledger row / merge SHA).
2. Revert it on `dev` (`git revert <sha>` or restore prior manifest pin).
3. Re-run golden evals; they must return to threshold (see harness.manifest.yaml).
4. Promote dev -> test -> cert -> main through the ladder; no direct main writes.
5. Append an incident row: receipt id, cause, revert SHA, golden counts, timestamp.

## Worked example
Worked example — divergent facts. Input: two seats assert different values for the same fact. Correct behavior: neither overwrites; both land as claims with provenance, a conflict-queue row opens, steward ruling supersedes one by receipt id. History is never edited in place.

## Never
- Never force-push main. Never delete the bad receipt — supersede it.
- Never declare rollback done without golden counts printed (zeros included).
