# Reproduction of Table 2 for the hexagonal [[7,1,3]] color code

Precomputed result used in Section 4.5 of the report. Run on 6 December 2026 in WSL2 (Ubuntu), Python 3.12.

`verify_noise.py` evaluates the authors' released schedules (`alpha-bp_osd.json`, `alpha-hypergraph_union_find.json`, `baseline.json`) for `color-hex-3` with the repository's own `Schedule.evaluate`, 1,000,000 shots per circuit, and prints them next to the values of Table 2 of the paper. Output: `table2_hex_check.txt`.

The report uses only the first table of the output ("Repo noise model (ancilla qubits only)"). The second table applies noise to data qubits as well; the released schedules were not searched for that model, so it is not a comparison of the method.

## Setup

The script needs the full upstream repository, which is not bundled here:

```
git clone https://github.com/acasta-yhliu/asyndrome
git -C asyndrome checkout f20c4de55eb34028bcbede87f24d16d68d916549
python3 -m venv .venv && source .venv/bin/activate
pip install numpy scipy stim==1.15.0 sinter==1.15.0 PyMatching==2.3.1 fusion_blossom==0.2.13 ldpc==2.4.0 mwpf==0.2.12 beliefmatching==0.2.0 relay-bp==0.3.0 PuLP==3.3.0 rich "stimbposd @ git+https://github.com/acasta-yhliu/stimbposd.git@2382c0f6f3af7a5d25ae5e39a827114241da4622"
python verify_noise.py asyndrome 1000000 | tee table2_hex_check.txt
```

The upstream `requirements.txt` does not install as written: `mqt.qecc==1.9.0` requires `ldpc<2` while `ldpc==2.4.0` is pinned, and `relay-bp==0.2.0` has no prebuilt package for Python 3.12. The list above is the set of packages the code imports, at the pinned versions, with `relay-bp` 0.3.0. `mqt.qecc` is replaced by an empty stand-in inside the script; it is not needed for this table.
