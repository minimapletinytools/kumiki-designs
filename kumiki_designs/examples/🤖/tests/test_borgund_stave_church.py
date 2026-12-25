"""Tests for the Borgund stave church frame."""

import importlib.util
import warnings

import pytest

from kumiki import mm, solve_frame_assembly
from kumiki_designs import EXAMPLES


@pytest.fixture(scope="module")
def frame():
    path = EXAMPLES / "🤖" / "borgund_stave_church.py"
    spec = importlib.util.spec_from_file_location("borgund_stave_church", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        spec.loader.exec_module(module)
        return module.borgund_stave_church()


def _timbers(frame):
    return {cut.timber.ticket.path: cut.timber for cut in frame.cut_timbers}


def _tagged(frame, tag):
    return frame.timbers_tagged(tag)


def _plan(timber):
    base = timber.get_bottom_position_global()
    return (round(float(base[0]), 4), round(float(base[1]), 4))


def test_the_plan_takes_the_church_apart(frame):
    solution = solve_frame_assembly(frame)
    assert solution is not None and not solution.proposed
    assert [problem.message for problem in solution.problems] == []
    assert len(solution.stages) == 28
    # Every stage moves something, and nothing is left joined.
    assert {step.stage for step in solution.steps} == set(range(28))
    assert not [warning for warning in solution.warnings if warning.startswith("in no stage")]


def test_the_masts_stand_as_on_schirmers_plan(frame):
    grounded = _tagged(frame, "mast") + _tagged(frame, "corner mast")
    floating = _tagged(frame, "floating mast")
    assert len(grounded) == 12 and len(floating) == 2
    xs = sorted({x for x, _ in map(_plan, grounded)})
    ys = sorted({y for _, y in map(_plan, grounded)})
    assert xs == pytest.approx([float(mm(v)) for v in (-2500, -1250, 1250, 2500)])
    assert ys == pytest.approx([float(mm(v)) for v in (-1930, -620, 620, 1930)])
    # The floating masts fill the double bays on the long sides, standing on the lower girt.
    assert sorted(map(_plan, floating)) == pytest.approx([(0.0, -1.93), (0.0, 1.93)])
    for mast in floating:
        assert float(mast.get_bottom_position_global()[2]) == pytest.approx(float(mm(3400)))


def test_the_heights_and_outer_walls_follow_the_sections(frame):
    timbers = _timbers(frame)
    posts = _tagged(frame, "corner post")
    assert len(posts) == 4
    assert sorted({x for x, _ in map(_plan, posts)}) == pytest.approx([-3.64, 3.64])
    assert sorted({y for _, y in map(_plan, posts)}) == pytest.approx([-3.065, 3.065])

    def top(name):
        timber = timbers[name]
        return float(timber.get_bottom_position_global()[2]) + float(timber.size[1]) / 2

    assert top("nave plate N") == pytest.approx(float(mm(7010)))
    assert top("outer plate N") == pytest.approx(float(mm(3660)))
    assert top("lower girt N1") == pytest.approx(float(mm(3400)))
    assert top("upper girt N1") == pytest.approx(float(mm(4400)))
    # The rafters' top faces meet at the ridge, 10 m up.
    rafter = timbers["rafter N3"]
    ridge = max(float(rafter.get_bottom_position_global()[2]), float(rafter.get_bottom_position_global()[2] + rafter.length * rafter.get_length_direction_global()[2]))
    assert ridge == pytest.approx(10.0, abs=0.15)


def test_the_bracing_and_roof_are_all_there(frame):
    assert len(_tagged(frame, "cross arm")) == 28    # a St Andrew's cross in each of 14 bays
    assert len(_tagged(frame, "knee brace")) == 24
    assert len(_tagged(frame, "lower girt")) == 12
    assert len(_tagged(frame, "upper girt")) == 14
    assert len(_tagged(frame, "rafter")) == 10
    assert len(_tagged(frame, "scissor brace")) == 10
    assert len(_tagged(frame, "collar")) == 5
    assert len(_tagged(frame, "tie beam")) == 2
    assert len(_tagged(frame, "ground sill")) == 4
    assert len(_tagged(frame, "hip")) == 4
    # No metal: every accessory is a wooden peg.
    assert frame.accessories
    assert {type(accessory).__name__ for accessory in frame.accessories} == {"Peg"}
