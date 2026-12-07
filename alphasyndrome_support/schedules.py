"""Ideal (noiseless) schedule circuits, exact legality checks and the AI compaction."""
import collections

import stim

VALIDITY_CHECKS = ('coverage', 'no_conflicts', 'parity_readout', 'QND_checks', 'logical_preserved')


def tick_circuit(tick):
    """Ideal gates of one scheduling tick, as the repository implements them."""
    c = stim.Circuit()
    for g in tick:
        a, d = g.ancilla, g.data
        if g.pauli == 'X':
            c.append('H', [a])
            c.append('CX', [a, d])
            c.append('H', [a])
        else:
            c.append('CX', [d, a])
    return c


def unitary(schedule):
    """Ideal unitary of the whole extraction round."""
    c = stim.Circuit()
    for tick in schedule.checks:
        c += tick_circuit(tick)
    return c


def padded(pauli, n):
    """Pauli string extended with identities to ``n`` qubits."""
    return stim.PauliString(pauli + 'I' * (n - len(pauli)))


def validate_schedule(schedule, code):
    """Exact Heisenberg checks, not a finite-shot substitute for measurement validity."""
    expected = collections.Counter(
        (g.data, g.ancilla, g.pauli) for g in code.x_checks() + code.z_checks())
    observed = collections.Counter(
        (g.data, g.ancilla, g.pauli) for tick in schedule.checks for g in tick)
    qubits = [[q for g in tick for q in (g.data, g.ancilla)] for tick in schedule.checks]
    result = dict(ticks=len(schedule.checks), gates=sum(observed.values()),
                  coverage=expected == observed,
                  no_conflicts=all(len(set(q)) == len(q) for q in qubits),
                  parity_readout=False, QND_checks=False, logical_preserved=False)
    if not result['coverage'] or not result['no_conflicts']:
        return result

    nq = code.n + code.ancillas
    u = unitary(schedule)
    stabs = code.x_stabilizers + code.z_stabilizers

    def preserved(operators):
        return all(padded(s, nq).before(u) == padded(s, nq) for s in operators)

    def correct_readout(i, stabilizer):
        z = stim.PauliString(nq)
        z[code.n + i] = 'Z'
        return z.before(u) == padded(stabilizer, nq) * z

    result.update(parity_readout=all(correct_readout(i, s) for i, s in enumerate(stabs)),
                  QND_checks=preserved(stabs),
                  logical_preserved=preserved(code.logical_xs + code.logical_zs))
    return result


def asap_preserving_qubit_order(schedule, Schedule):
    """AI proposal: move each check as early as possible, retaining every qubit's order."""
    last = collections.defaultdict(lambda: -1)
    ticks = []
    for tick in schedule.checks:
        for g in tick:
            t = 1 + max(last[g.data], last[g.ancilla])
            while len(ticks) <= t:
                ticks.append([])
            ticks[t].append(g)
            last[g.data] = last[g.ancilla] = t
    return Schedule(ticks)
