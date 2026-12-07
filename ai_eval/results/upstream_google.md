# Validation result: Upstream Google

Candidate file: `candidates/upstream_google.json`

## 1. Task constraint and exact validity

| Check | Result |
|---|---|
| Ticks | 4 (required: at most 7) |
| Interactions | 24 (required: 24) |
| Every interaction exactly once | PASS |
| No qubit used twice in a tick | PASS |
| Each ancilla reads its own stabilizer | FAIL |
| Stabilizers unchanged by the circuit | PASS |
| Logical operators unchanged | PASS |

**Valid schedule: NO.** **Meets the tick limit: YES.**

The schedule is not a valid syndrome measurement circuit, so it was not benchmarked.
