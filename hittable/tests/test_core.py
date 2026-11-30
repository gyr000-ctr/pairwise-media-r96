import math

import pytest

import hittable

def _raises(fn, exc=ValueError):
    try:
        fn()
    except exc:
        return True
    return False

B = [((0.0, 0.0, 0.0), (1.0, 1.0, 1.0), 1), ((0.5, 0.5, 0.5), (1.5, 1.5, 1.5), 2)]


def _h():
    return hittable.HitTable(B)

CASES = [
    ("hit", lambda: isinstance(_h().hit((0.5, 0.5, 0.5), (1.0, 0.0, 0.0)), bool)),
    ("priority", lambda: _h().hit((0.6, 0.6, 0.6), (1.0, 0.0, 0.0)) is True),
    ("miss", lambda: _h().hit((9.0, 9.0, 9.0), (1.0, 0.0, 0.0)) is False),
    ("once", lambda: isinstance(_h().resolve((0.6, 0.6, 0.6), (1.0, 0.0, 0.0)), int)),
    ("bad_boxes", lambda: _raises(lambda: hittable.HitTable([]))),
    ("bad_size", lambda: _raises(lambda: hittable.HitTable([((0.0, 0.0, 0.0), (0.0, 1.0, 1.0), 1)]))),
    ("bad_p", lambda: _raises(lambda: _h().hit((0.0, 0.0), (1.0, 0.0, 0.0)))),
    ("bad_dir", lambda: _raises(lambda: _h().hit((0.0, 0.0, 0.0), (0.0, 0.0, 0.0)))),
    ("type", lambda: isinstance(_h().hit((0.5, 0.5, 0.5), (1.0, 0.0, 0.0)), bool)),
    ("det", lambda: _h().hit((0.5, 0.5, 0.5), (1.0, 0.0, 0.0)) == _h().hit((0.5, 0.5, 0.5), (1.0, 0.0, 0.0))),
    ("nan", lambda: _raises(lambda: _h().hit((float('nan'), 0.0, 0.0), (1.0, 0.0, 0.0)))),
    ("no_mut", lambda: _h().resolve((0.5, 0.5, 0.5), (1.0, 0.0, 0.0)) is not None),
    ("res_type", lambda: isinstance(_h().resolve((0.5, 0.5, 0.5), (1.0, 0.0, 0.0)), int)),
    ("scale", lambda: isinstance(_h().scale(2.0), list)),
    ("float_free", lambda: isinstance(_h().count(), int)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
