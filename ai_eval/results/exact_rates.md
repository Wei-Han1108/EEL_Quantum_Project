# Exact logical failure probabilities (no sampling)

Computed by `ai_eval/exact.py`. Columns: Z and X basis at noise scale 1 and 2.

## Original noise
```
idle noise = 0.005243978963702009 | gate noise = 0.007432674432642006
schedule                           Z s1       X s1       Z s2       X s2
AlphaSyndrome (8 ticks)      2.1831e-04 2.8981e-04 8.6270e-04 1.1402e-03
Baseline (4 ticks)           2.5194e-04 9.9475e-03 9.9323e-04 1.9961e-02
claude_initial               2.1831e-04 2.8981e-04 8.6270e-04 1.1402e-03
claude_followup              2.1831e-04 2.8981e-04 8.6270e-04 1.1402e-03
chatgpt_initial              2.1831e-04 3.9025e-04 8.6270e-04 1.5284e-03
chatgpt_followup             2.1831e-04 2.8981e-04 8.6270e-04 1.1402e-03
```

## Idle noise equal to gate noise
```
idle noise = 0.007432674432642006 | gate noise = 0.007432674432642006
schedule                           Z s1       X s1       Z s2       X s2
AlphaSyndrome (8 ticks)      2.1831e-04 2.8981e-04 8.6270e-04 1.1402e-03
Baseline (4 ticks)           2.6598e-04 9.9805e-03 1.0477e-03 2.0088e-02
claude_initial               2.1831e-04 2.8981e-04 8.6270e-04 1.1402e-03
claude_followup              2.1831e-04 2.8981e-04 8.6270e-04 1.1402e-03
chatgpt_initial              2.1831e-04 4.3197e-04 8.6270e-04 1.6889e-03
chatgpt_followup             2.1831e-04 2.8981e-04 8.6270e-04 1.1402e-03
```
