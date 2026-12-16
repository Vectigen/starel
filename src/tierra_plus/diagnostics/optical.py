"""One-sided conditional count tests for controlled four-position measurements."""

from __future__ import annotations

from functools import lru_cache
from math import lgamma

import numpy as np
from numpy.typing import ArrayLike, NDArray

# Bound the size of the exact enumeration. No asymptotic fallback.
MAX_TOTAL = 250_000
IntArray = NDArray[np.int64]
FloatArray = NDArray[np.float64]


@lru_cache(maxsize=1)
def _factorials() -> FloatArray:
    values = np.fromiter((lgamma(i + 1) for i in range(MAX_TOTAL + 1)), dtype=float)
    values.setflags(write=False)
    return values


def _table(x: ArrayLike) -> tuple[int, int, int, int]:
    a = np.asarray(x)
    if a.shape != (4,) or a.dtype.kind not in "iu" or (a < 0).any():
        raise ValueError("Expected four nonnegative integer photon counts")
    top, right, left, bottom = map(int, a)
    total = top + right + left + bottom
    if total > MAX_TOTAL:
        raise ValueError("Count sum exceeds exact enumeration limit")
    return top, top + right, top + left, total


def _support(t: tuple[int, int, int, int]) -> tuple[int, int]:
    _, r, c, n = t
    return max(0, r + c - n), min(r, c)


def _log_weights(t: tuple[int, int, int, int], k: IntArray) -> FloatArray:
    _, r, c, n = t
    f = _factorials()
    return -(f[k] + f[r - k] + f[c - k] + f[n - r - c + k])


def conditional_tail(target: ArrayLike, reference: ArrayLike | None = None) -> float:
    """Return the inclusive upper tail for excess axial light.

    Counts are ordered (+x,+y,-y,-x). With a reference, condition on both
    sets of margins and the sum of the upper-left counts. The null assumes
    a common odds ratio for independent Poisson tables. Without a reference
    the null assumes unit odds. Arbitrary offsets or additive background
    outside that null invalidate its false-alarm guarantee.
    """
    t = _table(target)
    low, high = _support(t)
    if reference is not None:
        ref = _table(reference)
        total = t[0] + ref[0]
        a, b = _support(ref)
        low = max(low, total - b)
        high = min(high, total - a)
        k = np.arange(low, high + 1, dtype=np.int64)
        logs = _log_weights(t, k) + _log_weights(ref, total - k)
    else:
        k = np.arange(low, high + 1, dtype=np.int64)
        logs = _log_weights(t, k)
    weight = np.exp(logs - logs.max())
    return min(1.0, float(weight[t[0] - low :].sum() / weight.sum()))
