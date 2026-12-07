# AlphaSyndrome paper project: code demo and AI evaluation

Course final project on *AlphaSyndrome: Tackling the Syndrome Measurement Circuit Scheduling Problem for QEC Codes* (Yuhao Liu et al., ASPLOS 2026, DOI 10.1145/3779212.3790123).

Upstream repository: https://github.com/acasta-yhliu/asyndrome, pinned at commit `f20c4de55eb34028bcbede87f24d16d68d916549` (MIT license). The needed upstream files are bundled unmodified in `alphasyndrome_support/upstream_bundle.json` and checked against their Git blob hashes at load time.

## Contents

| Path | What it is |
|---|---|
| `AlphaSyndrome_Demo.ipynb` | The five-minute demo: two schedules for the [[9,1,3]] rotated surface code, one hook-error example, sampled logical failure rates |
| `alphasyndrome_support/` | Support code: upstream loader, validity checks, noise model, fault propagation, decoding, plots |
| `ai_eval/prompt_initial.md`, `ai_eval/prompt_followup.md` | The two prompts given to both assistants |
| `ai_eval/inputs/` | The two files given to both assistants (unmodified upstream files) |
| `ai_eval/candidates/` | Schedules returned by the assistants, plus controls |
| `ai_eval/followup_for_claude.md`, `ai_eval/followup_for_chatgpt.md` | The follow-up prompts as sent, with the validation results pasted in |
| `ai_eval/validate_candidate.py` | Independent validation of a candidate schedule: exact validity, single-fault enumeration, sampling |
| `ai_eval/exact.py` | Exact logical failure probability, no sampling |
| `ai_eval/results/` | Validator output for each candidate |
| `ai_eval/records/` | Interaction records (`claude.md`, `chatgpt.md`) and the full responses |
| `ai_eval/discarded_*/` | Two Claude runs that are not part of the comparison, kept for completeness, each with a note on why |
| `color_code_table2/` | Precomputed reproduction of Table 2 for the hexagonal [[7,1,3]] color code (script, output, setup) |
| `report/` | Final report and its figures |

## Setup

```
pip install -r requirements.txt
```

Tested with Python 3.12, Stim 1.16.0, PyMatching 2.4.0. No GPU and no internet are needed after installation.

## Reproduce the demo

```
jupyter nbconvert --to notebook --execute AlphaSyndrome_Demo.ipynb --output executed.ipynb
```

This takes a few seconds. Every number in sections 1–4 of the notebook is computed when the cells run. Only the two schedules are precomputed: they are the authors' released schedules, and the tree search that produced them is not run here.

Sampled counts depend on the machine and the Stim build, even with a fixed seed. Expect counts that agree within the reported 95% intervals, not identical counts.

## Experiment definition

| Item | Setting |
|---|---|
| Code | `surface-3x3`, rotated surface code [[9,1,3]] |
| Circuit | Ideal stabilizer measurement, one scheduled extraction round, ideal stabilizer measurement |
| Noise | `DEPOLARIZE1` on every ancilla after every tick: p = 0.007433 after a gate, p = 0.005244 when idle (upstream `Brisbane`). Data qubits, H, preparation and measurement are noiseless |
| Decoder | PyMatching (MWPM), one detector error model per schedule |
| Metric | Logical failure probability per basis, 95% Wilson interval |

## AI evaluation

Task: propose a schedule with fewer than eight ticks for `surface-3x3` that is valid and not worse than the authors' 8-tick schedule. Both assistants answered by reasoning only, on 6 December 2026.

| Schedule | Assistant | Ticks | Valid | Z basis, exact | X basis, exact |
|---|---|---|---|---|---|
| AlphaSyndrome (reference) | | 8 | yes | 2.183e-4 | 2.898e-4 |
| `chatgpt_initial.json` | ChatGPT, Sol 6.1, light | 7 | yes | 2.183e-4 | 3.902e-4 (worse) |
| `chatgpt_followup.json` | same | 7 | yes | 2.183e-4 | 2.898e-4 |
| `claude_initial.json` | Claude, Fable 5.2, medium | 7 | yes | 2.183e-4 | 2.898e-4 |
| `claude_followup.json` | same | 6 | yes | 2.183e-4 | 2.898e-4 |

Re-run the validation (a few seconds each):

```
python ai_eval/validate_candidate.py ai_eval/candidates/chatgpt_initial.json --name "ChatGPT initial"
python ai_eval/validate_candidate.py ai_eval/candidates/chatgpt_followup.json --name "ChatGPT followup"
python ai_eval/validate_candidate.py ai_eval/candidates/claude_initial.json --name "Claude initial"
python ai_eval/validate_candidate.py ai_eval/candidates/claude_followup.json --name "Claude followup"
python ai_eval/exact.py ai_eval/candidates/chatgpt_initial.json ai_eval/candidates/chatgpt_followup.json ai_eval/candidates/claude_initial.json ai_eval/candidates/claude_followup.json
python ai_eval/exact.py ai_eval/candidates/chatgpt_initial.json ai_eval/candidates/chatgpt_followup.json ai_eval/candidates/claude_initial.json ai_eval/candidates/claude_followup.json --idle-equals-gate
```

Each `validate_candidate.py` run uses 1,000,000 shots per setting and writes `ai_eval/results/<name>.md` and `.json`. Exact probabilities are saved in `ai_eval/results/exact_rates.md`.

The validator does not use anything the assistant says about its own schedule. It checks, in order: the tick limit; exact validity (coverage, conflicts, readout of each stabilizer, preservation of stabilizers and logicals); every single ancilla fault; and the sampled failure rate at noise scale 1 and 2 against the authors' schedule on fresh shots. `exact.py` folds the independent error mechanisms of the detector error model into the full distribution over the 2^9 detector and observable outcomes, so its result has no sampling error.

To evaluate another assistant: send `ai_eval/prompt_initial.md` with the two files in `ai_eval/inputs/` in a new conversation, save the returned schedule in `ai_eval/candidates/`, validate it, paste the result into `ai_eval/prompt_followup.md`, and send that in the same conversation.

### Controls already in `ai_eval/results/`

| File | Purpose | Outcome |
|---|---|---|
| `control_negative_conflict.md` | A schedule with a deliberate qubit collision | Rejected, not benchmarked |
| `control_alphasyndrome_self_check.md` | The authors' schedule compared with itself (200,000 shots) | No significant difference in any setting |
| `chatgpt_demo_prep_asap.md` | The 7-tick compaction ChatGPT wrote while preparing the demo notebook (not produced from the prompts above) | Valid, but significantly worse in the X basis at both noise scales |
| `upstream_google.md` | The repository's own `qecc/surface-3x3/google.json` at the pinned commit | Fails the exact readout check: six ancillas read their stabilizer times an X on another ancilla, so their outcomes are random. The upstream evaluator does not use ancilla outcomes, so it does not detect this |

## Color-code reproduction

`color_code_table2/` holds a precomputed reproduction of the paper's Table 2 for the hexagonal [[7,1,3]] color code with the BP-OSD and Union-Find decoders. It needs the full upstream repository and a separate environment; see `color_code_table2/README.md`.
