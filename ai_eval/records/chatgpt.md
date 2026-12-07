# AI interaction record: ChatGPT

| Field | Value |
|---|---|
| Assistant and model | ChatGPT, Sol 6.1 |
| Effort setting | light |
| Date | 2026-12-06 |
| Tools | none used; the assistant did not run code |
| Files provided | `ai_eval/inputs/surface-3x3.json`, `ai_eval/inputs/alpha-pymatching.json` |

1. **Initial prompt:** `ai_eval/prompt_initial.md`, in the version without the sentence "Answer by reasoning only. Do not run code...". That sentence was added later for the Claude run.
2. **Initial response:** `chatgpt_initial_response.md`; schedule in `ai_eval/candidates/chatgpt_initial.json`.
3. **Validation:** `ai_eval/results/chatgpt_initial.md`. Valid, 7 ticks. Z basis equal to the 8-tick schedule. X basis worse: exact 3.902e-4 against 2.898e-4; sampled 398 against 303 failures per 1,000,000.
4. **Follow-up prompt:** `ai_eval/followup_for_chatgpt.md` (the template with the validation result pasted in).
5. **Follow-up response:** `chatgpt_followup_response.md`; schedule in `ai_eval/candidates/chatgpt_followup.json`.
6. **Validation:** `ai_eval/results/chatgpt_followup.md`. Valid, 7 ticks. Exact failure probability identical to the 8-tick schedule in both bases.
7. **Human interventions:** the validation result was pasted back. No hint about the cause or the fix was given.
