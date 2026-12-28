"""Float64 utility calculations. None denotes an unavailable signal, distinct from zero."""
from __future__ import annotations

import math

import numpy as np


class Unsupported(ValueError):
    """The requested distribution is undefined, malformed or numerically invalid."""


def _require(ok, reason):
    if not ok:
        raise Unsupported(reason)


def _prob(x, shape):
    a = np.asarray(x, dtype=np.float64)
    _require(a.shape == shape, 'shape')
    _require(np.all(np.isfinite(a)) and np.all(a >= 0), 'invalid_probability')
    _require(np.allclose(a.sum(axis=-1), 1., atol=2e-6, rtol=0.), 'normalization')
    return a / a.sum(axis=-1, keepdims=True)


def utility(intervals):
    """u[d,y] on one common finite support, in continuous time."""
    y = np.asarray(intervals, dtype=np.float64)
    _require(y.ndim == 2 and y.shape[1] == 2 and len(y) >= 2, 'insufficient_candidates')
    _require(np.isfinite(y).all() and (y[:, 0] >= 0).all() and (y[:, 1] > y[:, 0]).all(),
             'invalid_interval')
    _require(len(np.unique(y, axis=0)) == len(y), 'duplicate_interval')
    a, b = y.T
    cross = np.minimum(b[:, None], b) - np.maximum(a[:, None], a)
    extent = np.maximum(b[:, None], b) - np.minimum(a[:, None], a)
    return np.maximum(0., cross) / extent


def _gain(value, ceiling):
    _require(math.isfinite(value) and -1e-11 <= value <= ceiling + 1e-11, 'invalid_gain')
    return 0. if abs(value) <= 1e-14 else float(min(ceiling, max(value, 0.)))


def information(joint):
    """Mutual information in bits, including the zero-mass outcome limit."""
    j = np.asarray(joint, dtype=np.float64)
    _require(j.ndim == 2 and np.isfinite(j).all() and (j >= 0).all()
             and abs(j.sum() - 1.) <= 2e-6, 'invalid_joint')
    j = j / j.sum()
    a, b = np.nonzero(j)
    p = j[a, b]
    bits = p @ (np.log2(p) - np.log2(j.sum(1)[a]) - np.log2(j.sum(0)[b]))
    return _gain(bits, math.log2(min(j.shape)))


def belief(intervals, p0, q):
    """Unique source for all marginals and conditional distributions of (Y,H)."""
    u = utility(intervals)
    p = _prob(p0, (len(u),))
    _require(np.count_nonzero(p) >= 2, 'insufficient_candidate_mass')
    q = _prob(q, (len(u), 2))
    j = p[:, None] * q
    h = j.sum(0)
    base = (u @ p).max()
    informed = (u @ j).max(0).sum()
    value = _gain(informed - base, 1.)
    return dict(joint=j.tolist(), p_h=h.tolist(), evpi=value, jsd=information(j),
                expected_before=float(base), expected_informed=float(informed))


def observation(joint, likelihood):
    """Weighted mixture with no access to the real observation or the gate."""
    j = np.asarray(joint, dtype=np.float64)
    _require(j.ndim == 2 and j.shape[1] == 2 and len(j) >= 2, 'insufficient_candidates')
    _require(np.isfinite(j).all() and (j >= 0).all() and abs(j.sum() - 1.) < 2e-6, 'invalid_joint')
    l = _prob(likelihood, (2, 3))
    yo = j @ l
    eig = _gain(information(yo), information(j))
    return dict(eig=eig, p_o=yo.sum(0).tolist(), p_yo=yo.tolist())


def gate(premise, interpretation, evpi):
    """No preference between supported hypotheses. Contradictory evidence is masked."""
    _require(premise in ('supported', 'refuted', 'unclear'), 'invalid_premise_label')
    _require(interpretation in ('H1', 'H2', 'neither', 'unclear'), 'invalid_hypothesis_label')
    if premise == 'refuted' and interpretation in ('H1', 'H2'):
        return None, 'contradictory'
    if premise == 'refuted' or interpretation == 'neither':
        return 0., 'refuted' if premise == 'refuted' else 'neither'
    if premise == 'unclear' or interpretation == 'unclear':
        return None, 'insufficient_evidence'
    return _gain(evpi, 1.), None
