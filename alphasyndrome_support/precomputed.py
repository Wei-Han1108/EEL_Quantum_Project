"""Saved results generated for this demo (not copied from the paper).

``CONFIRMATION``: 1,000,000 shots per schedule and basis, base seed 271828,
noise scale 1, generated on 13 November 2026 with Stim 1.16.0 and
PyMatching 2.4.0. Regenerate with::

    benchmark(ALL_SCHEDULES, QEC, ns, shots=1_000_000, seed=271828)
"""

CONFIRMATION = [
    {'schedule': 'Baseline', 'basis': 'Z', 'ticks': 4, 'shots': 1000000,
     'failures': 239, 'rate': 0.000239,
     'lo': 0.00021056241024302872, 'hi': 0.00027127719761065375,
     'build_s': 0.002100724000001719, 'sample_s': 0.20724043899997469,
     'decode_s': 0.027357015999996293, 'scale': 1.0, 'seed': 271828},
    {'schedule': 'Baseline', 'basis': 'X', 'ticks': 4, 'shots': 1000000,
     'failures': 9992, 'rate': 0.009992,
     'lo': 0.009798936904256574, 'hi': 0.010188827772389199,
     'build_s': 0.0023996429999897373, 'sample_s': 0.058199091000005865,
     'decode_s': 0.021879431000002114, 'scale': 1.0, 'seed': 271829},
    {'schedule': 'AlphaSyndrome', 'basis': 'Z', 'ticks': 8, 'shots': 1000000,
     'failures': 204, 'rate': 0.000204,
     'lo': 0.00017786319432392007, 'hi': 0.00023397668243084686,
     'build_s': 0.0025194830000145885, 'sample_s': 0.04471088900004361,
     'decode_s': 0.02359723799997937, 'scale': 1.0, 'seed': 271838},
    {'schedule': 'AlphaSyndrome', 'basis': 'X', 'ticks': 8, 'shots': 1000000,
     'failures': 314, 'rate': 0.000314,
     'lo': 0.00028114137288310357, 'hi': 0.0003506976587539692,
     'build_s': 0.00251791100004084, 'sample_s': 0.04201828700001897,
     'decode_s': 0.023340082999993683, 'scale': 1.0, 'seed': 271839},
    {'schedule': 'AI compact', 'basis': 'Z', 'ticks': 7, 'shots': 1000000,
     'failures': 214, 'rate': 0.000214,
     'lo': 0.00018718700726520746, 'hi': 0.00024465279266067813,
     'build_s': 0.002620054000090022, 'sample_s': 0.042689404000043396,
     'decode_s': 0.02705677400001605, 'scale': 1.0, 'seed': 271848},
    {'schedule': 'AI compact', 'basis': 'X', 'ticks': 7, 'shots': 1000000,
     'failures': 393, 'rate': 0.000393,
     'lo': 0.0003560247707626658, 'hi': 0.00043381365392624493,
     'build_s': 0.002556679000008444, 'sample_s': 0.041608941999925264,
     'decode_s': 0.028675183000018478, 'scale': 1.0, 'seed': 271849},
]
