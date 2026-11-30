import math

import pytest

import comboroute

def _raises(fn, exc=ValueError):
    try:
        fn()
    except exc:
        return True
    return False

RULES = [(["a"], "jab", 0, 10), (["a", "b"], "cross", 1, 20)]


def _c():
    return comboroute.ComboRoute(RULES)

CASES = [
    ("feed", lambda: (_c().feed(0, 'a'), _c().state())[1] == 'jab'),
    ("longest", lambda: (lambda c: (c.feed(0, 'a'), c.feed(1, 'b'), c.state())[2] == 'cross')(_c())),
    ("cancel_window", lambda: (lambda c: (c.feed(0, 'a'), c.allow_cancel(5))[1] is True)(_c())),
    ("outside", lambda: (lambda c: (c.feed(0, 'a'), c.allow_cancel(50))[1] is False)(_c())),
    ("reset", lambda: (lambda c: (c.feed(0, 'a'), c.feed(100, 'a'), c.state())[2] == 'jab')(_c())),
    ("bad_rules", lambda: _raises(lambda: comboroute.ComboRoute([]))),
    ("bad_key", lambda: _raises(lambda: _c().feed(0, ''))),
    ("bad_frame", lambda: _raises(lambda: _c().feed(-1, 'a'))),
    ("type", lambda: isinstance(_c().feed(0, 'a'), bool)),
    ("det", lambda: (lambda c: (c.feed(0, 'a'), c.state())[1])(_c()) == (lambda c: (c.feed(0, 'a'), c.state())[1])(_c())),
    ("nan", lambda: _raises(lambda: _c().feed(float('nan'), 'a'))),
    ("no_mut", lambda: _c().feed(0, 'a') is not None),
    ("state_type", lambda: isinstance(_c().state(), str)),
    ("bool_type", lambda: isinstance(_c().allow_cancel(1), bool)),
    ("empty_state", lambda: _c().state() == ""),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
