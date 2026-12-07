"""Exact logical failure probability of a schedule, with no sampling.

The circuit's detector error model lists independent error mechanisms. Each
flips a fixed set of the 8 detectors and possibly the observable. There are
only 2**8 * 2 joint outcomes, so the full outcome distribution is obtained by
folding in one mechanism at a time. The failure probability is the total
probability of outcomes where the MWPM prediction differs from the observable.

Usage::

    python ai_eval/exact.py ai_eval/candidates/claude_initial.json [more.json ...] [--idle-equals-gate]
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from alphasyndrome_support import UPSTREAM, decoder_for, load_code, load_schedule, load_upstream  # noqa: E402
from alphasyndrome_support import simulation  # noqa: E402


def exact_rate(schedule, code, ns, basis, scale=1.):
    circuit = simulation.make_circuit(schedule, code, ns, basis, scale=scale)
    nd = circuit.num_detectors
    assert circuit.num_observables == 1
    dist = np.zeros(1 << (nd + 1))
    dist[0] = 1.0
    states = np.arange(dist.size)
    mechanisms = 0
    for inst in circuit.detector_error_model().flattened():
        if inst.type != 'error':
            continue
        mask = 0
        for t in inst.targets_copy():
            if t.is_relative_detector_id():
                mask ^= 1 << t.val
            elif t.is_logical_observable_id():
                mask ^= 1 << nd
        q = inst.args_copy()[0]
        dist = (1 - q) * dist + q * dist[states ^ mask]
        mechanisms += 1
    syndromes = ((np.arange(1 << nd)[:, None] >> np.arange(nd)) & 1).astype(np.uint8)
    predicted = decoder_for(circuit).decode_batch(syndromes)[:, 0].astype(np.int64)
    wrong = (np.arange(1 << nd) | ((1 - predicted) << nd))  # outcome with the other observable value
    return float(dist[wrong].sum()), mechanisms


def exact_rates(schedule, code, ns, scales=(1., 2.)):
    return {f'{s:g}': {b: exact_rate(schedule, code, ns, b, s)[0] for b in 'ZX'} for s in scales}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('candidates', nargs='*', type=Path)
    ap.add_argument('--idle-equals-gate', action='store_true',
                    help='changed input: idle noise set equal to gate noise')
    a = ap.parse_args()
    if a.idle_equals_gate:
        simulation.IDLE_P = simulation.ACTIVE_P
    ns = load_upstream(UPSTREAM)
    code = load_code(ns)
    rows = {'AlphaSyndrome (8 ticks)': load_schedule(ns, 'alpha-pymatching'),
            'Baseline (4 ticks)': load_schedule(ns, 'baseline')}
    for f in a.candidates:
        rows[f.stem] = ns['Schedule'].from_serializable(json.loads(f.read_text()))
    print('idle noise =', simulation.IDLE_P, '| gate noise =', simulation.ACTIVE_P)
    print(f"{'schedule':28s} {'Z s1':>10s} {'X s1':>10s} {'Z s2':>10s} {'X s2':>10s}")
    for name, s in rows.items():
        r = exact_rates(s, code, ns)
        print(f"{name:28s} {r['1']['Z']:10.4e} {r['1']['X']:10.4e} {r['2']['Z']:10.4e} {r['2']['X']:10.4e}")
