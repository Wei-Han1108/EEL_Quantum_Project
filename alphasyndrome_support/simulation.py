"""Noisy boundary experiment: circuits, fault propagation, decoding and statistics."""
import itertools
import math
import time

import numpy as np
import pymatching
import stim

from .schedules import tick_circuit

# The repository's ``Brisbane`` ancilla depolarization constants.
ACTIVE_P = 0.007432674432642006
IDLE_P = 0.005243978963702009
BASES = ('Z', 'X')


def logicals_for(code, basis):
    return code.logical_zs if basis == 'Z' else code.logical_xs


def pauli_flips(error, operators):
    """1 where ``error`` anticommutes with the operator, else 0."""
    return np.array([not error.commutes(stim.PauliString(s)) for s in operators], dtype=np.uint8)


def syndrome_of(error, code):
    return pauli_flips(error, code.x_stabilizers + code.z_stabilizers)


def faults_for(schedule, code):
    """Every (zero-based tick, ancilla, Pauli) single-fault location."""
    return itertools.product(range(len(schedule.checks)),
                             range(code.n, code.n + code.ancillas), 'XYZ')


def make_circuit(schedule, code, ns, logical_basis='Z', scale=1., fault=None):
    """Same upstream boundary experiment. fault=(zero-based tick, ancilla, Pauli)."""
    class Model(ns['ErrorModel']):
        calls = 0

        def put(self, target, c, p):
            tick = self.calls // code.ancillas
            if fault is not None and (tick, target) == fault[:2]:
                # Use a probability-one noise gate: detector reference samples omit noise.
                c.gate(fault[2] + '_ERROR', target, 1.)
            elif fault is None and scale:
                c.gate('DEPOLARIZE1', target, p * scale)
            self.calls += 1

        def idling(self, target, c):
            self.put(target, c, IDLE_P)

        def cnot(self, target, c):
            self.put(target, c, ACTIVE_P)

    return ns['evaluate_circuit'](code, schedule, code.x_stabilizers + code.z_stabilizers,
                                  logicals_for(code, logical_basis), Model())._circuit


def fault_trajectory(schedule, code, fault):
    """[(one-based tick, Pauli error)] from the fault to the end of the round."""
    t0, a, p = fault
    e = stim.PauliString(code.n + code.ancillas)
    e[a] = p
    rows = [(t0 + 1, e.copy())]
    for t in range(t0 + 1, len(schedule.checks)):
        # Binary symplectic propagation, independently checked against Stim below.
        x, z = (v.copy() for v in e.to_numpy())
        for g in schedule.checks[t]:
            a, d = g.ancilla, g.data
            if g.pauli == 'X':
                x[a], z[a] = z[a], x[a]  # H
                x[d] ^= x[a]             # CX(a, d)
                z[a] ^= z[d]
                x[a], z[a] = z[a], x[a]  # H
            else:
                x[a] ^= x[d]             # CX(d, a)
                z[d] ^= z[a]
        next_e = stim.PauliString.from_numpy(xs=x, zs=z)
        reference = e.after(tick_circuit(schedule.checks[t]))
        assert next_e.to_numpy()[0].tolist() == reference.to_numpy()[0].tolist()
        assert next_e.to_numpy()[1].tolist() == reference.to_numpy()[1].tolist()
        e = next_e  # global Pauli phase is irrelevant to syndrome and logical flips
        rows.append((t + 1, e.copy()))
    return rows


def final_data_error(schedule, code, fault):
    """Data-qubit part of the error at the end of the round."""
    return fault_trajectory(schedule, code, fault)[-1][1][:code.n]


def decoder_for(circuit):
    """Schedule-specific detector error model -> PyMatching MWPM."""
    # Fail loudly if graph decomposition is unsupported; no ignored errors.
    dem = circuit.detector_error_model(decompose_errors=True)
    return pymatching.Matching.from_detector_error_model(dem)


def wilson(k, n):
    """95% Wilson score interval for ``k`` failures in ``n`` shots."""
    z = 1.959963984540054
    p = k / n
    c = (p + z*z/(2*n)) / (1 + z*z/n)
    h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    return max(0, c-h), min(1, c+h)


def benchmark(schedules, code, ns, shots=100000, seed=20261113, scale=1.):
    """Sample and decode every schedule in both logical bases; one record per setting."""
    results = []
    for i, (name, schedule) in enumerate(schedules.items()):
        for j, basis in enumerate(BASES):
            run_seed = seed + 10*i + j
            t0 = time.perf_counter()
            c = make_circuit(schedule, code, ns, basis, scale=scale)
            m = decoder_for(c)
            build_s = time.perf_counter() - t0
            t1 = time.perf_counter()
            dets, obs = c.compile_detector_sampler(seed=run_seed).sample(
                shots, separate_observables=True)
            sample_s = time.perf_counter() - t1
            t2 = time.perf_counter()
            pred = m.decode_batch(dets)
            decode_s = time.perf_counter() - t2
            k = int(np.count_nonzero(np.any(pred != obs, axis=1)))
            lo, hi = wilson(k, shots)
            results.append(dict(schedule=name, basis=basis, ticks=len(schedule.checks),
                                shots=shots, failures=k, rate=k/shots, lo=lo, hi=hi,
                                build_s=build_s, sample_s=sample_s, decode_s=decode_s,
                                scale=scale, seed=run_seed))
    return results


def hook_example(schedules, code, ns, ancilla=14, pauli='Z', after_interaction=2):
    """Inject one fault just after the ancilla's n-th interaction, all other noise off.

    Returns ``(faults, rows)``: the fault used per schedule, and one table row
    per schedule with the final data error, syndrome, and the actual versus
    decoder-predicted flip of the logical observable that the fault can affect.
    """
    basis = 'Z' if pauli == 'X' else 'X'
    logical = stim.PauliString(logicals_for(code, basis)[0])
    faults, rows = {}, []
    for name, s in schedules.items():
        interactions = [t for t, tick in enumerate(s.checks)
                        if any(g.ancilla == ancilla for g in tick)]
        fault = (interactions[after_interaction - 1], ancilla, pauli)
        faults[name] = fault
        e = final_data_error(s, code, fault)
        syn = syndrome_of(e, code)
        actual = int(not e.commutes(logical))
        predicted = int(decoder_for(make_circuit(s, code, ns, basis)).decode(syn)[0])
        # Independent, probability-one fault injection in the complete Stim experiment.
        dets, obs = make_circuit(s, code, ns, basis, scale=0, fault=fault) \
            .compile_detector_sampler(seed=17).sample(1, separate_observables=True)
        assert np.array_equal(dets[0], syn) and int(obs[0, 0]) == actual
        rows.append([name, fault[0] + 1, str(e).replace('_', 'I'), ''.join(map(str, syn)),
                     actual, predicted, actual != predicted])
    return faults, rows


def enumerate_faults(schedule, code, ns, scale=1.):
    """Every single X/Y/Z ancilla fault at every tick; same schedule-specific decoder."""
    decoders = {b: decoder_for(make_circuit(schedule, code, ns, b, scale=scale)) for b in BASES}
    active = [{g.ancilla for g in tick} for tick in schedule.checks]
    records = []
    for t, a, p in faults_for(schedule, code):
        data = final_data_error(schedule, code, (t, a, p))
        syn = syndrome_of(data, code)
        fails = {'fail_' + b: bool(np.any(decoder.decode(syn)
                                          != pauli_flips(data, logicals_for(code, b))))
                 for b, decoder in decoders.items()}
        prob = scale * (ACTIVE_P if a in active[t] else IDLE_P) / 3
        records.append(dict(tick=t+1, ancilla=a, pauli=p, weight=data.weight,
                            data=str(data), syndrome=syn.tolist(), prob=prob, **fails))
    return records


def validate_fault_simulation(schedule, code, ns):
    """Independent Stim circuit check of binary propagation for every single fault."""
    n = 0
    for fault in faults_for(schedule, code):
        error = final_data_error(schedule, code, fault)
        syn = syndrome_of(error, code)
        for basis in BASES:
            c = make_circuit(schedule, code, ns, basis, scale=0, fault=fault)
            dets, obs = c.compile_detector_sampler(seed=47).sample(1, separate_observables=True)
            expected = pauli_flips(error, logicals_for(code, basis))
            assert np.array_equal(dets[0], syn) and np.array_equal(obs[0], expected)
            n += 1
    return n


def verify_against_upstream(schedules, code, ns):
    """Assert the adapter reproduces the unmodified upstream evaluator.

    Per schedule and basis: the adapted circuit equals the upstream ``Brisbane``
    circuit, and the noiseless circuit is deterministic with silent detectors
    and observables. Then every single fault is cross-checked against Stim.
    Returns the number of single-fault comparisons per schedule.
    """
    counts = {}
    stabilizers = code.x_stabilizers + code.z_stabilizers
    for name, s in schedules.items():
        for basis in BASES:
            original = ns['evaluate_circuit'](code, s, stabilizers, logicals_for(code, basis),
                                              ns['Brisbane']())._circuit
            assert original == make_circuit(s, code, ns, basis)
            c0 = make_circuit(s, code, ns, basis, scale=0)
            c0.detector_error_model()  # exact determinism check
            dets, obs = c0.compile_detector_sampler(seed=5).sample(128, separate_observables=True)
            assert not dets.any() and not obs.any()
        counts[name] = validate_fault_simulation(s, code, ns)
    return counts
