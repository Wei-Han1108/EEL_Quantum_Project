# Validation result: ChatGPT demo-prep ASAP

Candidate file: `ai_eval/candidates/chatgpt_demo_prep_asap.json`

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
| ChatGPT demo-prep ASAP | 168 | 0 | 0 | 0.000000 | 0.000000 |
| AlphaSyndrome | 192 | 0 | 0 | 0.000000 | 0.000000 |

Cross-check: 336 single-fault outcomes agree with a full Stim circuit simulation.

## 3. Sampled logical failure rate

1,000,000 shots per setting. Intervals are 95% Wilson intervals. The verdict compares the two intervals. p is a two-sided two-proportion z-test.

### Noise scale 1

| Basis | Candidate failures | Candidate rate [95% CI] | AlphaSyndrome failures | AlphaSyndrome rate [95% CI] | Verdict | p |
|---|---|---|---|---|---|---|
| Z_L | 223 | 0.000223 [0.000196, 0.000254] | 238 | 0.000238 [0.000210, 0.000270] | no significant difference | 0.485 |
| X_L | 398 | 0.000398 [0.000361, 0.000439] | 303 | 0.000303 [0.000271, 0.000339] | worse | 0.000332 |

### Noise scale 2

| Basis | Candidate failures | Candidate rate [95% CI] | AlphaSyndrome failures | AlphaSyndrome rate [95% CI] | Verdict | p |
|---|---|---|---|---|---|---|
| Z_L | 908 | 0.000908 [0.000851, 0.000969] | 871 | 0.000871 [0.000815, 0.000931] | no significant difference | 0.38 |
| X_L | 1,535 | 0.001535 [0.001460, 0.001614] | 1,150 | 0.001150 [0.001085, 0.001218] | worse | 1.05e-13 |

## Overall

The schedule is valid with 7 ticks. It is significantly WORSE than AlphaSyndrome in 2 of 4 settings. Error-correction performance is not preserved.
