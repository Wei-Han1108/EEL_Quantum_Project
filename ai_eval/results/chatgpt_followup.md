# Validation result: ChatGPT followup

Candidate file: `ai_eval\candidates\chatgpt_followup.json`

## 1. Task constraint and exact validity

| Check | Result |
|---|---|
| Ticks | 7 (required: at most 7) |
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
| ChatGPT followup | 168 | 0 | 0 | 0.000000 | 0.000000 |
| AlphaSyndrome | 192 | 0 | 0 | 0.000000 | 0.000000 |

Cross-check: 336 single-fault outcomes agree with a full Stim circuit simulation.

## 3. Sampled logical failure rate

1,000,000 shots per setting. Intervals are 95% Wilson intervals. The verdict compares the two intervals. p is a two-sided two-proportion z-test.

### Noise scale 1

| Basis | Candidate failures | Candidate rate [95% CI] | AlphaSyndrome failures | AlphaSyndrome rate [95% CI] | Verdict | p |
|---|---|---|---|---|---|---|
| Z_L | 213 | 0.000213 [0.000186, 0.000244] | 224 | 0.000224 [0.000197, 0.000255] | no significant difference | 0.599 |
| X_L | 311 | 0.000311 [0.000278, 0.000348] | 308 | 0.000308 [0.000275, 0.000344] | no significant difference | 0.904 |

### Noise scale 2

| Basis | Candidate failures | Candidate rate [95% CI] | AlphaSyndrome failures | AlphaSyndrome rate [95% CI] | Verdict | p |
|---|---|---|---|---|---|---|
| Z_L | 914 | 0.000914 [0.000857, 0.000975] | 865 | 0.000865 [0.000809, 0.000925] | no significant difference | 0.245 |
| X_L | 1,134 | 0.001134 [0.001070, 0.001202] | 1,167 | 0.001167 [0.001102, 0.001236] | no significant difference | 0.491 |

## Overall

The schedule is valid with 7 ticks. No setting shows a significant difference from AlphaSyndrome at this sample size.
