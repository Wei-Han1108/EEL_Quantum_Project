# AI interaction record: Claude

| Field | Value |
|---|---|
| Assistant and model | Claude, Fable 5.2 |
| Effort setting | medium |
| Date | 2026-12-06 |
| Tools | none used; the prompt forbade running code |
| Files provided | `ai_eval/inputs/surface-3x3.json`, `ai_eval/inputs/alpha-pymatching.json` |

1. **Initial prompt:** `ai_eval/prompt_initial.md` (current version, with the no-code sentence).
2. **Initial response:** `claude_initial_response.md`; schedule in `ai_eval/candidates/claude_initial.json`.
3. **Validation:** `ai_eval/results/claude_initial.md`. Valid, 7 ticks. Exact failure probability identical to the 8-tick schedule in both bases. The schedule is the same as ChatGPT's follow-up schedule.
4. **Follow-up prompt:** `ai_eval/followup_for_claude.md`. Because the first schedule passed, the follow-up was a changed input, not a repair: explain the absence of any improvement, find a schedule with fewer than seven ticks, and predict the effect of setting idle noise equal to gate noise.
5. **Follow-up response:** `claude_followup_response.md`; schedule in `ai_eval/candidates/claude_followup.json`.
6. **Validation:** `ai_eval/results/claude_followup.md` and `ai_eval/results/exact_rates.md`. Valid, 6 ticks. Exact failure probability identical to the 8-tick schedule in both bases. The idle-noise prediction (no change) is exactly correct.
7. **Human interventions:** the validation result was pasted back. The follow-up also stated one fact that the first prompt had not given: the decoder does not use the ancilla measurement outcomes.

## Runs that are not part of the comparison

- One conversation received the follow-up template by mistake as its first message. It asked for the missing schedule and was abandoned.
- `ai_eval/discarded_fable_code_run/`: Fable 5.2 with the first prompt version. It ran its own simulation, so it was repeated with the no-code instruction.
- `ai_eval/discarded_opus_tools_run/`: Opus 5.5 inside the project folder with code execution and access to the validator and the ChatGPT candidate.
