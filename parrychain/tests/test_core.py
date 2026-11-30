import math

import pytest

import parrychain

def _raises(fn, exc=ValueError):
    try:
        fn()
    except exc:
        return True
    return False

def _p():
    return parrychain.ParryChain(0.3, 0.8, 5)

CASES = [
    ("window", lambda: abs(_p().window() - 0.3) < 1e-9),
    ("success", lambda: (lambda p: (p.parry(0.1), p.count()))(_p())[1] == 1),
    ("shrink", lambda: (lambda p: (p.parry(0.1), p.window()))(_p())[1] < 0.3),
    ("cap", lambda: (lambda p: [p.parry(0.05) for _ in range(20)] and p.window() >= 0.3 * 0.8 ** 5 - 1e-9)(_p())),
    ("reset", lambda: (lambda p: (p.parry(0.1), p.reset(), abs(p.window() - 0.3))[2])(_p()) < 1e-9),
    ("bad_window", lambda: _raises(lambda: parrychain.ParryChain(0.0, 0.8, 5))),
    ("bad_shrink", lambda: _raises(lambda: parrychain.ParryChain(0.3, 1.0, 5))),
    ("bad_cap", lambda: _raises(lambda: parrychain.ParryChain(0.3, 0.8, 0))),
    ("type", lambda: isinstance(_p().parry(0.1), bool)),
    ("det", lambda: (lambda p: (p.parry(0.1), p.count()))(_p()) == (lambda p: (p.parry(0.1), p.count()))(_p())),
    ("nan", lambda: _raises(lambda: _p().parry(float('nan')))),
    ("no_mut", lambda: _p().parry(0.1) is not None),
    ("count_type", lambda: isinstance(_p().count(), int)),
    ("win_type", lambda: isinstance(_p().window(), float)),
    ("fail", lambda: (_p().parry(99.0), _p().count())[1] == 0),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
