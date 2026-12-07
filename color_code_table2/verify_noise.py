import collections
import os
import sys
import tempfile

repo = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "asyndrome")
nshots = int(sys.argv[2]) if len(sys.argv) > 2 else 1_000_000
sys.path.insert(0, repo)

NOTES = []
try:
    from mqt.qecc.codes.css_code import CSSCode  # noqa: F401
except ImportError:
    stub = os.path.join(tempfile.mkdtemp(), "stubs")
    os.makedirs(os.path.join(stub, "mqt", "qecc", "codes"))
    for path in ("mqt", "mqt/qecc", "mqt/qecc/codes"):
        open(os.path.join(stub, path, "__init__.py"), "w").close()
    with open(os.path.join(stub, "mqt", "qecc", "codes", "css_code.py"), "w") as f:
        f.write("class CSSCode: pass\n")
    for module in [name for name in sys.modules if name == "mqt" or name.startswith("mqt.")]:
        del sys.modules[module]
    sys.path.insert(0, stub)
    os.environ["PYTHONPATH"] = os.pathsep.join([stub, repo, os.environ.get("PYTHONPATH", "")])

import asyndrome
from asyndrome.scheduler import _ideal_measurement
from asyndrome.stimcirc import StimCircuit, decoder_agent

## Paper results for comparison
PAPER = {
    "bp_osd": ((4.64e-4, 5.78e-4, 1.04e-3, 14), (5.3e-3, 1.67e-2, 2.2e-2, 7)),
    "hypergraph_union_find": ((4.12e-4, 4.56e-4, 8.68e-4, 11), (5.23e-3, 1.67e-2, 2.18e-2, 7)),
}
# paper error model copied from brisbane class
P_IDLE = 0.005243978963702009
P_CNOT = 0.007432674432642006
DECODERS = (("bp_osd", "BP-OSD"), ("hypergraph_union_find", "Unionfind"))
SCHEDULES = (("AlphaSyndrome", "alpha-{dec}", 0), ("Low Depth", "baseline", 1))

code = asyndrome.CSSCode.from_file(f"{repo}/qecc/color-hex-3.json")
em = asyndrome.Brisbane()


# same single-round setup as the repo, but with noise on all qubits (ancilla + data)
def circuit_all(schedule, logicals):
    stabs = code.x_stabilizers + code.z_stabilizers
    circuit = StimCircuit()
    r1, l1 = _ideal_measurement(circuit, stabs, logicals)

    for checks in schedule.checks:
        busy = set()
        pairs = []
        for check in checks:
            busy |= {check.ancilla, check.data}
            pairs += [check.ancilla, check.data]
            if check.pauli == "X":
                circuit.gate("H", check.ancilla)
                circuit.gate("CNOT", [check.ancilla, check.data])
                circuit.gate("H", check.ancilla)
            else:
                circuit.gate("CNOT", [check.data, check.ancilla])

        idle = [q for q in range(code.n + code.ancillas) if q not in busy]
        circuit.gate("DEPOLARIZE2", pairs, P_CNOT)

        if idle:
            circuit.gate("DEPOLARIZE1", idle, P_IDLE)

    circuit.measures("MZ", [a + code.n for a in range(code.ancillas)])
    r2, l2 = _ideal_measurement(circuit, stabs, logicals)
    for i, (a, b) in enumerate(zip(r1, r2)):
        circuit.detector([a, b], i)
    for i, (a, b) in enumerate(zip(l1, l2)):
        circuit.observable([a, b], i)
    return circuit


# model: repo noise, ancilla qubits only
def eval_ancilla_noise_only(schedule, dec):
    return schedule.evaluate(code, dec, em, nshots)


# model: noise on all qubits (ancilla + data): idle depolarizing on every idle qubit,
# 2-qubit depolarizing on each CNOT pair
def eval_standard_noise(schedule, dec):
    with decoder_agent(dec, (code.n, code.k, code.d)) as agent:
        z = agent.simulate(circuit_all(schedule, code.logical_xs), nshots) / nshots
        x = agent.simulate(circuit_all(schedule, code.logical_zs), nshots) / nshots
    return x, z


MODELS = {
    "Ancilla-only": eval_ancilla_noise_only,
    "Standard-noise": eval_standard_noise,
}


# run every (decoder, schedule, model) combination; returns rows, prints nothing
def collect(models):
    rows = []
    for dec, tag in DECODERS:
        for label, fn, paper_index in SCHEDULES:
            schedule = asyndrome.Schedule.from_file(f"{repo}/qecc/color-hex-3/{fn.format(dec=dec)}.json")
            for model in models:
                x, z = MODELS[model](schedule, dec)
                rows.append({
                    "tag": tag, "label": label, "model": model,
                    "x": x, "z": z, "overall": 1 - (1 - x) * (1 - z),
                    "depth": schedule.max_tick + 1, "paper": PAPER[dec][paper_index],
                })
    return rows


# count which qubits receive noise in a circuit; returns data, prints nothing
def noise_targets(circuit):
    stim_circuit = circuit._circuit
    targets = collections.Counter(
        t.value for ins in stim_circuit if ins.name.startswith("DEPOLARIZE") for t in ins.targets_copy()
    )
    return {
        "targets": dict(sorted(targets.items())),
        "on_data": sum(c for q, c in targets.items() if q < code.n),
        "on_ancilla": sum(c for q, c in targets.items() if q >= code.n),
        "circuit": stim_circuit,
    }


def print_noise_targets(title, info, show_circuit=False):
    print(f"{title}\n")
    print(f"data qubits 0..{code.n - 1}, ancilla qubits {code.n}..{code.n + code.ancillas - 1}")
    print(f"noise targets (qubit: count): {info['targets']}")
    print(f"noise operations on data qubits:    {info['on_data']}")
    print(f"noise operations on ancilla qubits: {info['on_ancilla']}")
    if show_circuit:
        print(f"\n{info['circuit']}")
    print()


def print_table(title, rows, show_paper=False):
    print(f"{title}\n")
    print(f"{'decoder':10s} {'schedule':13s} {'model':14s} {'ErrX':>11s} {'ErrZ':>11s} {'Overall':>11s} {'Depth':>5s}")
    seen = set()
    for r in rows:
        if show_paper and (r["tag"], r["label"]) not in seen:
            seen.add((r["tag"], r["label"]))
            p = r["paper"]
            print(f"{r['tag']:10s} {r['label']:13s} {'paper':14s} {p[0]:11.2e} {p[1]:11.2e} {p[2]:11.2e} {p[3]:5d}")
        print(f"{r['tag']:10s} {r['label']:13s} {r['model']:14s} {r['x']:11.2e} {r['z']:11.2e} {r['overall']:11.2e} {r['depth']:5d}")
    print()
    overall = {(r["tag"], r["model"], r["label"]): r["overall"] for r in rows}
    for tag, model in dict.fromkeys((r["tag"], r["model"]) for r in rows):
        low, alpha = overall[tag, model, "Low Depth"], overall[tag, model, "AlphaSyndrome"]
        print(f"{tag:10s} model {model}: overall reduction {(low - alpha) / low * 100:.2f}%")
    print()



rows_repo = collect(["Ancilla-only"])
rows_data = collect(["Standard-noise"])

# where the noise goes, shown on one example schedule (AlphaSyndrome, BP-OSD)
example = asyndrome.Schedule.from_file(f"{repo}/qecc/color-hex-3/alpha-bp_osd.json")
noise_repo = noise_targets(example.evaluation_circuit(code, em)[0])
noise_standard = noise_targets(circuit_all(example, code.logical_xs))
show_circuit = os.environ.get("SHOW_CIRCUIT") == "1"

for note in NOTES:
    print(note)
print(f"Hexagonal Color Code [[{code.n},{code.k},{code.d}]], {nshots} shots per circuit\n")
print_table("Repo noise model (ancilla qubits only)", rows_repo, show_paper=True)
print_table("Standard-noise: Data-qubit idle and 2-qubit CNOT noise", rows_data)
print_noise_targets("Noise targets, repo noise model (ancilla qubits only)", noise_repo, show_circuit)
print_noise_targets("Noise targets, standard noise (all qubits)", noise_standard, show_circuit)