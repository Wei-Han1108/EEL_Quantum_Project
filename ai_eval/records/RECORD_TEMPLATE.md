# AI interaction record: <assistant name>

Copy this file once per assistant (`claude.md`, `chatgpt.md`) and fill in every field.

| Field | Value |
|---|---|
| Assistant and model | e.g. Claude <model name> / ChatGPT <model name>, as shown in the app |
| Effort / thinking setting | e.g. extended thinking on, "Thinking" mode, default |
| Date and time | |
| Interface | web app / desktop app / API |
| Memory, web search, tools | off / on (list) |
| Files provided | `surface-3x3.json`, `alpha-pymatching.json` |
| Conversation link or export | |

## 1. Initial prompt
Exact text of `ai_eval/prompt_initial.md`. Note any change you made.

## 2. Initial response
Paste the full response. Save the JSON as `ai_eval/candidates/<assistant>_initial.json`.

- AI's own prediction (better / equal / worse, and confidence):

## 3. Independent validation of the initial response
Command: `python ai_eval/validate_candidate.py ai_eval/candidates/<assistant>_initial.json --name "<Assistant> initial"`

Paste `ai_eval/results/<assistant>_initial.md`.

- Was the schedule valid?
- Did it meet the tick limit?
- Was the AI's prediction correct?

## 4. Follow-up prompt
Exact text sent (template plus the pasted result).

## 5. Follow-up response
Paste the full response. Save the JSON as `ai_eval/candidates/<assistant>_followup.json`.

## 6. Independent validation of the follow-up
Paste `ai_eval/results/<assistant>_followup.md`.

## 7. Human interventions
List every correction, hint, re-prompt, or manual fix (for example, fixing malformed JSON by hand). Write "none" if there were none.

## 8. Capability assessment
- What succeeded:
- What failed:
- How much human help was needed:
