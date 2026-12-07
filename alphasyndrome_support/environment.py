"""Reproducibility report: platform, package versions and source URLs."""
import importlib.metadata
import os
import platform

from .upstream import UPSTREAM

PACKAGES = ('numpy', 'matplotlib', 'stim', 'pymatching')


def print_environment(bundle=UPSTREAM):
    print('OS:', platform.platform())
    print('CPU architecture:', platform.machine(), '| logical CPUs visible:', os.cpu_count())
    for package in PACKAGES:
        print(package, importlib.metadata.version(package))
    print('One source URL per bundled file:')
    for path in bundle['files']:
        print(f"{bundle['repo']}/blob/{bundle['commit']}/{path}")
