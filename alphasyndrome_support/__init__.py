"""Small, auditable AlphaSyndrome classroom adapter.

Support code for the five-minute demo notebooks. The upstream source snapshot
(acasta-yhliu/asyndrome, MIT) is bundled with its attribution and license in
``upstream_bundle.json``.

Modules
-------
upstream     pinned snapshot, integrity check, code/schedule loaders
schedules    ideal circuits, exact legality checks, the AI compaction
simulation   noise model, fault propagation, decoding, benchmarks, verification
plotting     tables and figures
precomputed  saved million-shot confirmation results
environment  reproducibility report
"""
from .environment import print_environment
from .plotting import COLORS, rate_plot, rate_table, show_hook, show_schedule, table
from .precomputed import CONFIRMATION
from .schedules import (
    VALIDITY_CHECKS,
    asap_preserving_qubit_order,
    padded,
    tick_circuit,
    unitary,
    validate_schedule,
)
from .simulation import (
    ACTIVE_P,
    IDLE_P,
    benchmark,
    decoder_for,
    enumerate_faults,
    fault_trajectory,
    faults_for,
    final_data_error,
    hook_example,
    logicals_for,
    make_circuit,
    pauli_flips,
    syndrome_of,
    validate_fault_simulation,
    verify_against_upstream,
    wilson,
)
from .upstream import UPSTREAM, load_code, load_schedule, load_upstream, print_provenance

__all__ = [
    'ACTIVE_P', 'COLORS', 'CONFIRMATION', 'IDLE_P', 'UPSTREAM', 'VALIDITY_CHECKS',
    'asap_preserving_qubit_order', 'benchmark', 'decoder_for', 'enumerate_faults',
    'fault_trajectory', 'faults_for', 'final_data_error', 'hook_example', 'load_code',
    'load_schedule', 'load_upstream', 'logicals_for', 'make_circuit', 'padded',
    'pauli_flips', 'print_environment', 'print_provenance', 'rate_plot', 'rate_table',
    'show_hook', 'show_schedule', 'syndrome_of', 'table', 'tick_circuit', 'unitary',
    'validate_fault_simulation', 'validate_schedule', 'verify_against_upstream', 'wilson',
]
