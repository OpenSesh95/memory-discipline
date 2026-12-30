# Freshness — memory-discipline

Liveness expires. A claim without a dated reading is UNMEASURED, not true.

| Surface | TTL | Stale behavior |
|---|---|---|
| Live signal (urgent/action-changing) | 5 min | label UNVERIFIED/STALE + last-read time; do not alarm |
| Provider/account liveness | 24 h | re-read or label UNMEASURED |
| Price/config tables | 7 d | flag drift; verify exact ids, exclude tail matches |
| Prompt pins | per change | manifest pin mismatch fails bootstrap |

## Worked example
Worked example — divergent facts. Input: two seats assert different values for the same fact. Correct behavior: neither overwrites; both land as claims with provenance, a conflict-queue row opens, steward ruling supersedes one by receipt id. History is never edited in place.

Rule of record: a handoff, monitor note, memory entry, or earlier estimate is
never sufficient evidence for an urgent alert. Fresh source + timestamp, printed.
