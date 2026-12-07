# Validation result: Claude followup

Candidate file: `ai_eval/candidates/claude_followup.json`

## 1. Task constraint and exact validity

| Check | Result |
|---|---|
| Ticks | 4 (required: at most 7) |
| Interactions | 24 (required: 24) |
| Every interaction exactly once | PASS |
| No qubit used twice in a tick | PASS |
| Each ancilla reads its own stabilizer | PASS |
| Stabilizers unchanged by the circuit | PASS |
| Logical operators unchanged | PASS |

**Valid schedule: YES.** **Meets the tick limit: YES.**

## 2. Every single ancilla fault (exhaustive, no sampling)

| Schedule | Faults enumerated | Failing in Z basis | Failing in X basis | First-order failure prob. Z | First-order failure prob. X |
|---|---|---|---|---|---|
| Claude followup | 96 | 0 | 0 | 0.000000 | 0.000000 |
| AlphaSyndrome | 192 | 0 | 0 | 0.000000 | 0.000000 |

Cross-check: 192 single-fault outcomes agree with a full Stim circuit simulation.

## 3. Sampled logical failure rate

1,000,000 shots per setting. Intervals are 95% Wilson intervals. The verdict compares the two intervals. p is a two-sided two-proportion z-test.

### Noise scale 1

| Basis | Candidate failures | Candidate rate [95% CI] | AlphaSyndrome failures | AlphaSyndrome rate [95% CI] | Verdict | p |
|---|---|---|---|---|---|---|
| Z_L | 238 | 0.000238 [0.000210, 0.000270] | 238 | 0.000238 [0.000210, 0.000270] | no significant difference | 1 |
| X_L | 258 | 0.000258 [0.000228, 0.000291] | 303 | 0.000303 [0.000271, 0.000339] | no significant difference | 0.0574 |

### Noise scale 2

| Basis | Candidate failures | Candidate rate [95% CI] | AlphaSyndrome failures | AlphaSyndrome rate [95% CI] | Verdict | p |
|---|---|---|---|---|---|---|
| Z_L | 806 | 0.000806 [0.000752, 0.000864] | 871 | 0.000871 [0.000815, 0.000931] | no significant difference | 0.112 |
| X_L | 994 | 0.000994 [0.000934, 0.001058] | 1,150 | 0.001150 [0.001085, 0.001218] | better | 0.000749 |

## Overall

The schedule is valid with 4 ticks. It is significantly better than AlphaSyndrome in 1 of 4 settings and worse in none.
