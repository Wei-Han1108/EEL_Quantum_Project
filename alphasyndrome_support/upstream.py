"""Pinned upstream snapshot of acasta-yhliu/asyndrome (MIT) and its loader.

The snapshot lives in ``upstream_bundle.json`` next to this file. Nothing is
downloaded at run time, and every bundled file is verified against its Git
blob SHA-1 before any of it is used.
"""
import ast
import dataclasses
import hashlib
import itertools
import json
import platform
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Literal

import numpy as np
import pymatching
import stim

BUNDLE_PATH = Path(__file__).with_name('upstream_bundle.json')
UPSTREAM = json.loads(BUNDLE_PATH.read_text(encoding='utf-8'))

# Unmodified upstream definitions that the demo executes, per source file.
WANTED_DEFINITIONS = {
    'asyndrome/csscode.py': {'PauliCheck', 'CSSCode'},
    'asyndrome/stimcirc.py': {'StimMeasurement', 'StimCircuit', 'ErrorModel'},
    'asyndrome/scheduler.py': {'Schedule', '_ideal_measurement', 'evaluate_circuit'},
    'asyndrome/__init__.py': {'Brisbane'},
}

# Names the selected upstream definitions expect from their own module imports.
_UPSTREAM_GLOBALS = dict(
    dataclasses=dataclasses, dataclass=dataclass, itertools=itertools, json=json,
    np=np, stim=stim, Any=Any, Iterable=Iterable, Literal=Literal,
)


def git_blob_sha1(text):
    """SHA-1 that Git assigns to a blob with this content."""
    raw = text.encode()
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def load_upstream(bundle=UPSTREAM):
    """Execute only the named, unmodified definitions; skip unrelated decoder imports."""
    for path, text in bundle['files'].items():
        assert git_blob_sha1(text) == bundle['blobs'][path], f'Upstream integrity mismatch: {path}'
    ns = dict(_UPSTREAM_GLOBALS)
    for path, names in WANTED_DEFINITIONS.items():
        tree = ast.parse(bundle['files'][path], filename=path)
        nodes = [n for n in tree.body
                 if isinstance(n, (ast.ClassDef, ast.FunctionDef)) and n.name in names]
        assert {n.name for n in nodes} == names
        exec(compile(ast.Module(body=nodes, type_ignores=[]), path, 'exec'), ns)
    return ns


def load_code(ns, family='surface-3x3', bundle=UPSTREAM):
    """Upstream ``CSSCode`` for ``qecc/<family>.json``."""
    return ns['CSSCode'].from_string(bundle['files'][f'qecc/{family}.json'])


def load_schedule(ns, name, family='surface-3x3', bundle=UPSTREAM):
    """Upstream ``Schedule`` for ``qecc/<family>/<name>.json``."""
    serialized = json.loads(bundle['files'][f'qecc/{family}/{name}.json'])
    return ns['Schedule'].from_serializable(serialized)


def print_provenance(bundle=UPSTREAM):
    """Report the pinned source and the simulator versions in use."""
    print('Repository:', bundle['repo'])
    print('Pinned commit:', bundle['commit'])
    print('All bundled source hashes verified.')
    print('Python', platform.python_version(), '| Stim', stim.__version__,
          '| PyMatching', pymatching.__version__)
