"""Check the actual robust formulation against complete grid enumeration."""
import numpy as np
import pytest

from analysis.week3.w3s1_miqp.model import Surrogate
from analysis.week3.w3s1_miqp_det.workers import solve_job


@pytest.mark.parametrize("mode,offsets", [
    ("minimax-bill", [0,0]),
    ("minimax-regret", [1050, 740]),
])
def test_robust_epigraph_matches_enumeration(mode, offsets):
    buses = ["a","b","c"]
    hosting = {b: 1300 for b in buses}
    ref = np.array([750,750,0])
    linear = np.array([[1.2,1.0,1.4],[.6,1.2,.5]])
    raw = np.array([
        [[.0001,0,0],[0,.00045,0],[0,0,0]],
        [[0,0,0],[0,.00010,0],[0,0,.00016]],
    ])
    coefs = []
    for c,q in zip(linear, raw, strict=True):
        sur = Surrogate((c+q@ref)[None,:], q[None,:,:], np.ones(1), ref)
        coefs.append((sur, *sur.coefficients(), {}))

    def obj(m):
        return max(float(c@m + m@q@m - base) for c,q,base in zip(linear,raw,offsets,strict=True))

    eligible = []
    for a in range(250,1001,25):
        for b in range(250,1001,25):
            c = 1500-a-b
            if 0 <= c <= 500 and c != 25:
                eligible.append(obj(np.array([a,b,c])))
    x, meta = solve_job((mode,coefs,offsets,hosting,buses,3,500,12))
    assert x is not None
    assert obj(x) == pytest.approx(min(eligible), abs=.2)
    assert meta["objective_million"] == pytest.approx(obj(x))
