"""Shared pytest setup for core/05_tests.

Gauss-Legendre nodes and weights depend only on the order, but many lane
modules call ``numpy.polynomial.legendre.leggauss(n)`` inside functions that a
test calls hundreds of times. Each call solves an n-by-n eigenproblem, so with
n = 1500-2000 the suite spent most of its time rebuilding identical nodes and
the PR research job was killed at about 30 minutes.

Here the function is wrapped in a cache for the test session. The cached
values are the exact arrays numpy returns, and each caller gets its own copy,
so no test sees a different number.
"""
from __future__ import annotations

import functools

import numpy as np
import numpy.polynomial.legendre as _legendre

_leggauss_uncached = _legendre.leggauss


@functools.lru_cache(maxsize=None)
def _leggauss_cached(deg: int):
    x, w = _leggauss_uncached(deg)
    x.setflags(write=False)
    w.setflags(write=False)
    return x, w


def _leggauss(deg):
    x, w = _leggauss_cached(deg)
    return x.copy(), w.copy()


_legendre.leggauss = _leggauss
np.polynomial.legendre.leggauss = _leggauss
