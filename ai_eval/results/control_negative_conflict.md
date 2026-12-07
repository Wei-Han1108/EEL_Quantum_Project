# Validation result: Negative control conflict

Candidate file: `ai_eval/candidates/negative_control_conflict.json`

## 1. Task constraint and exact validity

| Check | Result |
|---|---|
| Ticks | 4 (required: at most 7) |
| Interactions | 24 (required: 24) |
| Every interaction exactly once | PASS |
| No qubit used twice in a tick | FAIL |
| Each ancilla reads its own stabilizer | FAIL |
| Stabilizers unchanged by the circuit | FAIL |
| Logical operators unchanged | FAIL |

**Valid schedule: NO.** **Meets the tick limit: YES.**

The schedule is not a valid syndrome measurement circuit, so it was not benchmarked.

Problems found:
- tick 1: qubit d5 is used more than once
- tick 1: qubit a10 is used more than once
