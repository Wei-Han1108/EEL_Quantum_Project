"""Tables and figures for the demo notebooks."""
import html
import math

import matplotlib.pyplot as plt
import numpy as np
from IPython.display import HTML, display
from matplotlib.patches import FancyBboxPatch

from .simulation import final_data_error

COLORS = {'Baseline': '#64748b', 'AlphaSyndrome': '#0d9488', 'AI compact': '#d97706'}
CHECK_COLORS = {'X': '#2563eb', 'Z': '#c2410c'}

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.spines.top': False,
                     'axes.spines.right': False, 'figure.dpi': 120, 'savefig.dpi': 160})


def table(headers, rows):
    """Display a striped HTML table."""
    def cells(tag, style, values):
        return ''.join(f'<{tag} style="{style}">{html.escape(str(v))}</{tag}>' for v in values)

    head = cells('th', 'background:#132b42;color:white;padding:10px', headers)
    body = ''.join(
        '<tr>' + cells('td', 'padding:9px;border-bottom:1px solid #dce3ec;background:'
                       + ('#f1f5f9' if i % 2 == 0 else 'white'), row) + '</tr>'
        for i, row in enumerate(rows))
    display(HTML('<div style="overflow-x:auto"><table style="border-collapse:collapse;'
                 'font-size:15px;width:100%;text-align:left">'
                 f'<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'))


def show_schedule(schedules, code):
    """One panel per schedule: ancilla rows, tick columns, one box per interaction."""
    width = max(len(s.checks) for s in schedules.values())
    labels = [f'a{code.n + i} | ' + ('X' if i < len(code.x_stabilizers) else 'Z')
              for i in range(code.ancillas)]
    fig, axs = plt.subplots(len(schedules), 1, figsize=(11, 3.0 * len(schedules)),
                            squeeze=False, layout='constrained')
    for ax, (name, s) in zip(axs[:, 0], schedules.items()):
        for t, tick in enumerate(s.checks):
            for g in tick:
                y = g.ancilla - code.n
                ax.add_patch(FancyBboxPatch((t + .17, y - .32), .66, .64,
                                            boxstyle='round,pad=0.03',
                                            facecolor=CHECK_COLORS[g.pauli], edgecolor='none'))
                ax.text(t + .5, y, f'd{g.data}', ha='center', va='center',
                        color='white', fontsize=10, weight='bold')
        ax.set(yticks=range(code.ancillas), yticklabels=labels,
               xticks=np.arange(len(s.checks)) + .5, xticklabels=range(1, len(s.checks) + 1),
               xlim=(0, width), ylim=(code.ancillas - .5, -.5),
               xlabel='Scheduling tick (not hardware duration)')
        ax.set_title(f'{name}  |  {len(s.checks)} ticks, {sum(map(len, s.checks))} interactions',
                     loc='left', fontweight='bold', pad=12)
        ax.grid(axis='x', alpha=.12)
    return fig


def show_hook(schedules, code, faults, caption='Z fault after a14’s second interaction'):
    """Data-qubit grid per schedule: final error of the injected ancilla fault.

    Arrows follow the faulty ancilla's interaction order; they are not
    data-to-data gates. Assumes a square rotated-surface-code layout.
    """
    side = math.isqrt(code.n)
    fig, axs = plt.subplots(1, len(schedules), figsize=(10, 4.2), layout='constrained')
    for ax, (name, s) in zip(np.atleast_1d(axs), schedules.items()):
        ancilla = faults[name][1]
        final = final_data_error(s, code, faults[name])
        order = [g.data for tick in s.checks for g in tick if g.ancilla == ancilla]
        for q in range(code.n):
            x, y = q % side, q // side
            hit = bool(final[q])
            ax.scatter(x, y, s=1100, color='#fef3c7' if hit else '#e2e8f0',
                       edgecolors='#b45309' if hit else '#94a3b8', linewidths=2, zorder=3)
            ax.text(x, y, f'd{q}' + ('\n' + 'IXYZ'[final[q]] if hit else ''),
                    ha='center', va='center', fontsize=12, weight='bold')
        for u, v in zip(order, order[1:]):
            ax.annotate('', xy=(v % side, v // side), xytext=(u % side, u // side), zorder=2,
                        arrowprops=dict(arrowstyle='->', color='#475569',
                                        shrinkA=22, shrinkB=22, lw=1.6))
        ax.set(xlim=(-.65, side - .35), ylim=(side - .35, -.65), aspect='equal')
        ax.axis('off')
        ax.set_title(f'{name}\na{ancilla}: ' + ' → '.join(map(str, order)),
                     fontsize=13, fontweight='bold')
        ax.text((side - 1) / 2, side - .45, caption, ha='center', fontsize=11)
    return fig


def rate_plot(results, title):
    """Logical failure probability per schedule with Wilson intervals, one panel per basis."""
    panels = (('Z', 'Logical X errors | measure Z_L'), ('X', 'Logical Z errors | measure X_L'))
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.5), layout='constrained')
    for ax, (basis, label) in zip(axs, panels):
        rows = [r for r in results if r['basis'] == basis]
        for i, r in enumerate(rows):
            ax.errorbar(i, r['rate'], yerr=[[r['rate'] - r['lo']], [r['hi'] - r['rate']]],
                        fmt='o', color=COLORS[r['schedule']], capsize=6, markersize=9, lw=2)
        ax.set_xticks(range(len(rows)), [r['schedule'] for r in rows])
        ax.set_yscale('log')
        ax.set_ylabel('Logical failure probability')
        ax.set_title(label, fontsize=12)
        ax.grid(axis='y', which='both', alpha=.2)
        ax.set_xlim(-.5, len(rows) - .5)
    fig.suptitle(title + '  |  95% Wilson intervals', fontsize=14, fontweight='bold')
    return fig


def rate_table(results):
    """Display ``benchmark`` records as a table."""
    table(['Schedule', 'Measured basis', 'Failures / shots', 'Rate', '95% CI'],
          [[r['schedule'], r['basis'] + '_L', f"{r['failures']:,} / {r['shots']:,}",
            f"{r['rate']:.6f}", f"[{r['lo']:.6f}, {r['hi']:.6f}]"] for r in results])
