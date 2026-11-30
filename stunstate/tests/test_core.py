import math

import pytest

import stunstate

def _raises(fn, exc=ValueError):
    try:
        fn()
    except exc:
        return True
    return False

def _s():
    return stunstate.StunState(2.0, 0.5, 4.0)

CASES = [
    ("apply", lambda: (lambda s: (s.apply(0.0), s.stunned(0.0))[1] is True)(_s())),
    ("expire", lambda: (lambda s: (s.apply(0.0), s.stunned(3.0))[1] is False)(_s())),
    ("resist", lambda: (lambda s: (s.apply(0.0), s.apply(10.0), s.resist())[2] > 1.0)(_s())),
    ("cap", lambda: (lambda s: (s.apply(0.0), s.duration() <= 4.0 + 1e-9)[1])(_s())),
    ("recover", lambda: (lambda s: (s.apply(0.0), s.tick(100.0), s.resist())[2] <= 1.0 + 1e-9)(_s())),
    ("bad_base", lambda: _raises(lambda: stunstate.StunState(0.0, 0.5, 4.0))),
    ("bad_gain", lambda: _raises(lambda: stunstate.StunState(2.0, -0.5, 4.0))),
    ("bad_cap", lambda: _raises(lambda: stunstate.StunState(2.0, 0.5, 1.0))),
    ("type", lambda: isinstance(_s().stunned(0.0), bool)),
    ("det", lambda: (lambda s: (s.apply(0.0), s.duration())[1])(_s()) == (lambda s: (s.apply(0.0), s.duration())[1])(_s())),
    ("nan", lambda: _raises(lambda: _s().apply(float('nan')))),
    ("no_mut", lambda: _s().tick(0.1) is not None),
    ("resist_type", lambda: isinstance(_s().resist(), float)),
    ("dur_type", lambda: isinstance(_s().duration(), float)),
    ("max_cap", lambda: _s().cap() == 4.0),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
