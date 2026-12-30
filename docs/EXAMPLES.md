# Worked examples — memory-discipline

Real operating patterns (sanitized; no secrets, PII, or employer code).
Each example: input, correct behavior, receipt shape.

## 1. Category pattern
Worked example — divergent facts. Input: two seats assert different values for the same fact. Correct behavior: neither overwrites; both land as claims with provenance, a conflict-queue row opens, steward ruling supersedes one by receipt id. History is never edited in place.

## 2. Proof-or-stall report
Input: a commissioned task finishes. Correct: report proof (counts, hashes,
read-back) or STALLED with blocker + age. A relay is not movement;
commissioning is not execution. Zeros are printed, not omitted.

## 3. Verifier-never-builder
Input: author asks to self-approve. Correct: refuse; route to a verifier that
did not build it. Verdict record names builder, verifier, evidence, date.

## 4. Nightly distillation write-back
Input: the day's raw output. Correct: bronze to the raw archive with provenance header;
silver only on verifier + freshness + conflict pass; gold owner-only.
Rollback = revert promotion by receipt id, re-run goldens, print counts.
