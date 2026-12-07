# Validation result: AlphaSyndrome self check

Candidate file: `ai_eval/inputs/alpha-pymatching.json`

## 1. Task constraint and exact validity

| Check | Result |
|---|---|
| Ticks | 8 (required: at most 7) |
| Interactions | 24 (required: 24) |
| Every interaction exactly once | PASS |
| No qubit used twice in a tick | PASS |
| Each ancilla reads its own stabilizer | PASS |
| Stabilizers unchanged by the circuit | PASS |
| Logical operators unchanged | PASS |

**Valid schedule: YES.** **Meets the tick limit: NO.**

## 2. Every single ancilla fault (exhaustive, no sampling)

| Schedule | Faults enumerated | Failing in Z basis | Failing in X basis | First-order failure prob. Z | First-order failure prob. X |
|---|---|---|---|---|---|
| AlphaSyndrome self check | 192 | 0 | 0 | 0.000000 | 0.000000 |
| AlphaSyndrome | 192 | 0 | 0 | 0.000000 | 0.000000 |

Cross-check: 384 single-fault outcomes agree with a full Stim circuit simulation.

## 3. Sampled logical failure rate

200,000 shots per setting. Intervals are 95% Wilson intervals. The verdict compares the two intervals. p is a two-sided two-proportion z-test.

### Noise scale 1

| Basis | Candidate failures | Candidate rate [95% CI] | AlphaSyndrome failures | AlphaSyndrome rate [95% CI] | Verdict | p |
|---|---|---|---|---|---|---|
| Z_L | 54 | 0.000270 [0.000207, 0.000352] | 40 | 0.000200 [0.000147, 0.000272] | no significant difference | 0.149 |
| X_L | 58 | 0.000290 [0.000224, 0.000375] | 66 | 0.000330 [0.000259, 0.000420] | no significant difference | 0.472 |

### Noise scale 2

| Basis | Candidate failures | Candidate rate [95% CI] | AlphaSyndrome failures | AlphaSyndrome rate [95% CI] | Verdict | p |
|---|---|---|---|---|---|---|
| Z_L | 172 | 0.000860 [0.000741, 0.000998] | 190 | 0.000950 [0.000824, 0.001095] | no significant difference | 0.344 |
| X_L | 242 | 0.001210 [0.001067, 0.001372] | 245 | 0.001225 [0.001081, 0.001388] | no significant difference | 0.892 |

## Overall

The schedule is valid with 8 ticks. It has 8 ticks, so it does NOT meet the fewer-than-eight requirement. No setting shows a significant difference from AlphaSyndrome at this sample size.
