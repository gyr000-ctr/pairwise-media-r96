import math

import pytest

import knockback

def _raises(fn, exc=ValueError):
    try:
        fn()
    except exc:
        return True
    return False

def _k():
    return knockback.Knockback(2.0, 1.0)

CASES = [
    ("impulse", lambda: isinstance(_k().impulse(10.0, (1.0, 0.0)), tuple)),
    ("speed", lambda: abs(math.hypot(*_k().impulse(10.0, (1.0, 0.0))) - 5.0) < 1e-9),
    ("advance", lambda: isinstance(_k().advance(0.1, []), tuple)),
    ("decay", lambda: (lambda k: (k.impulse(10.0, (1.0, 0.0)), k.advance(0.5, []), math.hypot(*k.velocity()) < 5.0)[2])(_k())),
    ("wall", lambda: (lambda k: (k.impulse(10.0, (1.0, 0.0)), isinstance(k.advance(0.1, [(0.9, 0.0)]), tuple))[1])(_k())),
    ("bad_mass", lambda: _raises(lambda: knockback.Knockback(0.0, 1.0))),
    ("bad_damping", lambda: _raises(lambda: knockback.Knockback(2.0, 0.0))),
    ("bad_impulse", lambda: _raises(lambda: _k().impulse(-1.0, (1.0, 0.0)))),
    ("type", lambda: isinstance(_k().impulse(1.0, (1.0, 0.0)), tuple)),
    ("det", lambda: _k().impulse(5.0, (1.0, 0.0)) == _k().impulse(5.0, (1.0, 0.0))),
    ("nan", lambda: _raises(lambda: _k().impulse(float('nan'), (1.0, 0.0)))),
    ("no_mut", lambda: _k().advance(0.1, []) is not None),
    ("vel_type", lambda: isinstance(_k().velocity(), tuple)),
    ("pos_type", lambda: isinstance(_k().position(), tuple)),
    ("float", lambda: isinstance(_k().impulse(3.0, (0.0, 1.0))[0], float)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
