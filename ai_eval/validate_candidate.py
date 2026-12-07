"""Independent validation of an AI-proposed schedule for surface-3x3.

Usage (from the repository root)::

    python ai_eval/validate_candidate.py ai_eval/candidates/claude_initial.json --name "Claude initial"

The candidate file is the repository's list-of-ticks JSON. Nothing the AI
says about its own schedule is used. The script decides four things:

1. Task constraint: fewer than 8 ticks.
2. Exact validity (no sampling): every interaction exactly once, no qubit
   used twice in a tick, each ancilla reads its own stabilizer, stabilizers
   and logical operators unchanged.
3. Exhaustive enumeration: every single X/Y/Z ancilla fault at every tick,
   decoded with the schedule's own MWPM decoder.
4. Sampling: logical failure rate in both bases at noise scale 1 and 2,
   compared with the authors' AlphaSyndrome schedule on fresh shots.

A schedule that fails step 2 is not benchmarked. Results are written to
``ai_eval/results/<slug>.json`` and ``<slug>.md``. The ``.md`` file is the
feedback text to paste into the follow-up prompt.
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from alphasyndrome_support import (  # noqa: E402
    UPSTREAM, VALIDITY_CHECKS, benchmark, enumerate_faults, load_code,
    load_schedule, load_upstream, validate_fault_simulation, validate_schedule,
)

MAX_TICKS = 7  # the task asks for fewer than eight


def two_proportion_p(k1, n1, k2, n2):
    """Two-sided p-value of a pooled two-proportion z-test."""
    pooled = (k1 + k2) / (n1 + n2)
    se = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    if se == 0:
        return 1.0
    return math.erfc(abs(k1 / n1 - k2 / n2) / se / math.sqrt(2))


def fault_summary(schedule, code, ns):
    """Counts and first-order failure probability over all single ancilla faults."""
    records = enumerate_faults(schedule, code, ns)
    out = {'faults': len(records)}
    for basis in 'ZX':
        bad = [r for r in records if r['fail_' + basis]]
        out[basis] = {'failing_faults': len(bad),
                      'first_order_probability': sum(r['prob'] for r in bad),
                      'examples': [f"{r['pauli']} on a{r['ancilla']} after tick {r['tick']} -> {r['data']}"
                                   for r in bad[:6]]}
    return out


def compare(candidate_rows, reference_rows):
    """Per basis: candidate versus reference, with interval overlap and p-value."""
    rows = []
    for c, r in zip(candidate_rows, reference_rows):
        assert c['basis'] == r['basis']
        if c['lo'] > r['hi']:
            verdict = 'worse'
        elif c['hi'] < r['lo']:
            verdict = 'better'
        else:
            verdict = 'no significant difference'
        rows.append({'basis': c['basis'], 'candidate': c, 'reference': r, 'verdict': verdict,
                     'p_value': two_proportion_p(c['failures'], c['shots'],
                                                 r['failures'], r['shots'])})
    return rows


def markdown(report):
    name, v = report['name'], report['validity']
    lines = [f"# Validation result: {name}", '',
             f"Candidate file: `{report['file']}`", '',
             '## 1. Task constraint and exact validity', '',
             '| Check | Result |', '|---|---|',
             f"| Ticks | {v['ticks']} (required: at most {MAX_TICKS}) |",
             f"| Interactions | {v['gates']} (required: 24) |"]
    labels = {'coverage': 'Every interaction exactly once', 'no_conflicts': 'No qubit used twice in a tick',
              'parity_readout': 'Each ancilla reads its own stabilizer',
              'QND_checks': 'Stabilizers unchanged by the circuit',
              'logical_preserved': 'Logical operators unchanged'}
    lines += [f"| {labels[k]} | {'PASS' if v[k] else 'FAIL'} |" for k in VALIDITY_CHECKS]
    lines += ['', f"**Valid schedule: {'YES' if report['valid'] else 'NO'}.** "
              f"**Meets the tick limit: {'YES' if report['meets_tick_limit'] else 'NO'}.**", '']
    if not report['valid']:
        lines += ['The schedule is not a valid syndrome measurement circuit, so it was not benchmarked.']
        if report.get('problems'):
            lines += ['', 'Problems found:'] + [f'- {p}' for p in report['problems']]
        return '\n'.join(lines) + '\n'

    lines += ['## 2. Every single ancilla fault (exhaustive, no sampling)', '',
              '| Schedule | Faults enumerated | Failing in Z basis | Failing in X basis | '
              'First-order failure prob. Z | First-order failure prob. X |', '|---|---|---|---|---|---|']
    for label, key in ((name, 'faults'), ('AlphaSyndrome', 'reference_faults')):
        f = report[key]
        lines.append(f"| {label} | {f['faults']} | {f['Z']['failing_faults']} | {f['X']['failing_faults']} | "
                     f"{f['Z']['first_order_probability']:.6f} | {f['X']['first_order_probability']:.6f} |")
    for basis in 'ZX':
        ex = report['faults'][basis]['examples']
        if ex:
            lines += ['', f'Examples of failing faults in the {basis} basis:'] + [f'- {e}' for e in ex]
    lines += ['', f"Cross-check: {report['stim_cross_checks']} single-fault outcomes agree with a "
              'full Stim circuit simulation.', '',
              '## 3. Sampled logical failure rate', '',
              f"{report['shots']:,} shots per setting. Intervals are 95% Wilson intervals. "
              'The verdict compares the two intervals. p is a two-sided two-proportion z-test.', '']
    for scale, rows in report['sampling'].items():
        lines += [f'### Noise scale {scale}', '',
                  '| Basis | Candidate failures | Candidate rate [95% CI] | AlphaSyndrome failures | '
                  'AlphaSyndrome rate [95% CI] | Verdict | p |', '|---|---|---|---|---|---|---|']
        for row in rows:
            c, r = row['candidate'], row['reference']
            lines.append(
                f"| {c['basis']}_L | {c['failures']:,} | {c['rate']:.6f} [{c['lo']:.6f}, {c['hi']:.6f}] | "
                f"{r['failures']:,} | {r['rate']:.6f} [{r['lo']:.6f}, {r['hi']:.6f}] | "
                f"{row['verdict']} | {row['p_value']:.3g} |")
        lines.append('')
    lines += ['## Overall', '', report['overall']]
    return '\n'.join(lines) + '\n'


def diagnose(candidate, code):
    """Plain-language reasons for a coverage or conflict failure."""
    problems = []
    expected = {(g.data, g.ancilla, g.pauli) for g in code.x_checks() + code.z_checks()}
    seen = [(g.data, g.ancilla, g.pauli) for tick in candidate.checks for g in tick]
    for g in sorted(expected - set(seen)):
        problems.append(f'missing interaction: {g[2]} check, data d{g[0]}, ancilla a{g[1]}')
    for g in sorted(set(seen) - expected):
        problems.append(f'interaction not in the code: {g[2]} check, data d{g[0]}, ancilla a{g[1]}')
    for g in sorted({g for g in seen if seen.count(g) > 1}):
        problems.append(f'duplicated interaction: {g[2]} check, data d{g[0]}, ancilla a{g[1]}')
    for t, tick in enumerate(candidate.checks, 1):
        used = [q for g in tick for q in (g.data, g.ancilla)]
        for q in sorted({q for q in used if used.count(q) > 1}):
            problems.append(f"tick {t}: qubit {'d' if q < code.n else 'a'}{q} is used more than once")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('candidate', type=Path)
    ap.add_argument('--name', required=True, help='label, for example "Claude initial"')
    ap.add_argument('--shots', type=int, default=1_000_000)
    ap.add_argument('--seed', type=int, default=20261207)
    args = ap.parse_args()

    if not args.candidate.is_file():
        sys.exit(f'Candidate file not found: {args.candidate}\n'
                 'Run this from the repository root (the folder with README.md) and check the file name.')
    ns = load_upstream(UPSTREAM)
    code = load_code(ns, 'surface-3x3')
    alpha = load_schedule(ns, 'alpha-pymatching')
    slug = re.sub(r'[^a-z0-9]+', '_', args.name.lower()).strip('_')
    report = {'name': args.name, 'file': str(args.candidate), 'shots': args.shots, 'seed': args.seed}

    try:
        candidate = ns['Schedule'].from_serializable(json.loads(args.candidate.read_text(encoding='utf-8')))
        validity = validate_schedule(candidate, code)
        problems = diagnose(candidate, code)
    except Exception as exc:  # malformed JSON or wrong fields is itself a result
        validity = dict(ticks=0, gates=0, **{k: False for k in VALIDITY_CHECKS})
        problems = [f'could not be parsed as a schedule: {type(exc).__name__}: {exc}']

    report['validity'] = validity
    report['valid'] = all(validity[k] for k in VALIDITY_CHECKS)
    report['meets_tick_limit'] = 0 < validity['ticks'] <= MAX_TICKS
    report['problems'] = problems

    if report['valid']:
        report['faults'] = fault_summary(candidate, code, ns)
        report['reference_faults'] = fault_summary(alpha, code, ns)
        report['stim_cross_checks'] = validate_fault_simulation(candidate, code, ns)
        report['sampling'] = {}
        worse = better = 0
        for scale in (1.0, 2.0):
            rows = benchmark({args.name: candidate, 'AlphaSyndrome': alpha}, code, ns,
                             shots=args.shots, seed=args.seed + int(1000 * scale), scale=scale)
            cmp = compare(rows[:2], rows[2:])
            report['sampling'][f'{scale:g}'] = cmp
            worse += sum(r['verdict'] == 'worse' for r in cmp)
            better += sum(r['verdict'] == 'better' for r in cmp)
        if worse:
            perf = (f'It is significantly WORSE than AlphaSyndrome in {worse} of 4 settings'
                    + (f' and better in {better}' if better else '')
                    + '. Error-correction performance is not preserved.')
        elif better:
            perf = f'It is significantly better than AlphaSyndrome in {better} of 4 settings and worse in none.'
        else:
            perf = 'No setting shows a significant difference from AlphaSyndrome at this sample size.'
        limit = '' if report['meets_tick_limit'] else \
            f" It has {validity['ticks']} ticks, so it does NOT meet the fewer-than-eight requirement."
        report['overall'] = f"The schedule is valid with {validity['ticks']} ticks.{limit} {perf}"
    else:
        report['overall'] = 'The schedule is invalid.'

    out = ROOT / 'ai_eval' / 'results'
    out.mkdir(parents=True, exist_ok=True)
    (out / f'{slug}.json').write_text(json.dumps(report, indent=1), encoding='utf-8')
    text = markdown(report)
    (out / f'{slug}.md').write_text(text, encoding='utf-8')
    print(text)
    print(f'Saved: ai_eval/results/{slug}.json and ai_eval/results/{slug}.md')


if __name__ == '__main__':
    main()
