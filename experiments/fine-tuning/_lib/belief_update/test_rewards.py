"""CPU regression tests, independent of policy sampling and model weights."""
import json
import math

import numpy as np

from .rewards import Unsupported, belief, gate, observation


def test_rewards():
    y = [[21, 24], [22, 23], [23, 24]]
    p = [.1, .45, .45]
    q = [[.5, .5], [8/9, 1/9], [1/9, 8/9]]
    l = [[.9, .1, 0.], [.1, .9, 0.]]
    b = belief(y, p, q)
    o = observation(b['joint'], l)
    same = observation(b['joint'], [l[0], l[0]])
    np.testing.assert_allclose(np.sum(b['joint'], axis=1), p)
    np.testing.assert_allclose(b['p_h'], [.5, .5])
    np.testing.assert_allclose([b['evpi'], b['jsd'], o['eig']], [.35, .4470675, .2707728], atol=5e-8)
    assert same['eig'] == 0.
    assert belief(y, p, [[.5, .5]] * 3)['evpi'] == 0.
    assert belief(y, p, [[1., 0.]] * 3)['jsd'] == 0.
    assert abs(observation(b['joint'], [[1., 0., 0.], [0., 0., 1.]])['eig'] - b['jsd']) < 1e-14
    reverse = belief(y, p, np.array(q)[:, ::-1])
    for k in ('evpi', 'jsd'):
        assert abs(reverse[k] - b[k]) < 1e-14
    assert abs(observation(reverse['joint'], l[::-1])['eig'] - o['eig']) < 1e-14
    assert gate('supported', 'H1', .35) == gate('supported', 'H2', .35) == (.35, None)
    assert gate('refuted', 'neither', .35)[0] == gate('supported', 'neither', .35)[0] == 0.
    assert gate('refuted', 'H2', .35)[0] is None
    assert gate('refuted', 'unclear', .35)[0] == 0.
    assert gate('unclear', 'neither', .35)[0] == 0.
    assert gate('unclear', 'unclear', .35)[0] is None
    assert gate('unclear', 'H2', .35)[0] is None
    assert gate('supported', 'unclear', .35)[0] is None
    cases = [
        lambda: belief(y[:1], [1.], q[:1]),
        lambda: belief([y[0], y[0], y[2]], p, q),
        lambda: belief(y, [1., 0., 0.], q),
        lambda: belief(y, [math.nan, .45, .45], q),
        lambda: belief(y, p, [[0., 0.]] + q[1:]),
        lambda: observation(b['joint'], [[1., 0., 0.], [-1., 2., 0.]]),
    ]
    for invalid in cases:
        try:
            invalid()
        except Unsupported:
            pass
        else:
            raise AssertionError('unsupported score was not masked')
    rng = np.random.default_rng(42)
    for _ in range(250):
        b2 = belief(y, rng.dirichlet([1.] * 3), rng.dirichlet([1.] * 2, 3))
        o2 = observation(b2['joint'], rng.dirichlet([1.] * 3, 2))
        assert 0 <= b2['evpi'] <= 1 and 0 <= o2['eig'] <= b2['jsd'] <= 1
    return dict(evpi=b['evpi'], jsd=b['jsd'], eig=o['eig'], identical_likelihood_eig=same['eig'],
                masked_invalid=len(cases), gate=True, permutation=True, data_processing_checks=250)


if __name__ == '__main__':
    print(json.dumps(test_rewards(), allow_nan=False))
