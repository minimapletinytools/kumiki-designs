"""Tests for the reciprocal pavilion design."""

import importlib.util
import math
import warnings

from kumiki import inches
from kumiki.timber import solve_frame_assembly
from kumiki_designs import EXAMPLES


def _pavilion(**values):
    spec = importlib.util.spec_from_file_location("reciprocal_pavilion", EXAMPLES / "🤖" / "reciprocal_pavilion.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        spec.loader.exec_module(module)
        return module.reciprocal_pavilion(module.PAVILION.resolve(values or None))


def _named(frame, start):
    """The timbers whose names are `start` and a number, in order."""
    found = {str(ct.timber.ticket.path): ct.timber for ct in frame.cut_timbers}
    return [found[f"{start} {i}"] for i in range(1, 9)]


def _center_at(timber, x, y):
    """The height of a beam's centerline over the point (x, y) on its plan line."""
    start = [float(c) for c in timber.get_bottom_position_global()]
    along = [float(c) for c in timber.get_length_direction_global()]
    level = along[0] ** 2 + along[1] ** 2
    distance = ((x - start[0]) * along[0] + (y - start[1]) * along[1]) / level
    assert math.isclose(start[0] + along[0] * distance, x, abs_tol=1e-9)
    assert math.isclose(start[1] + along[1] * distance, y, abs_tol=1e-9)
    return start[2] + along[2] * distance


def test_the_pavilion_builds_without_warnings():
    frame = _pavilion()
    # Eight each of posts, plates, beams, upper posts, nuki and rafters; sixteen braces; the boss.
    assert len(frame.cut_timbers) == 6 * 8 + 16 + 1


def test_each_beam_rests_on_the_next_around_an_opening_half_the_diameter():
    frame = _pavilion()
    beams, posts = _named(frame, "Reciprocal Beam"), _named(frame, "Post")
    radius = math.hypot(*(float(c) for c in list(posts[0].get_bottom_position_global())[:2]))
    gaps = []
    for i, upper in enumerate(beams):
        lower = beams[(i + 1) % 8]
        p, q = ([float(c) for c in b.get_bottom_position_global()] for b in (upper, lower))
        u, v = ([float(c) for c in b.get_length_direction_global()] for b in (upper, lower))
        along = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / (u[0] * v[1] - u[1] * v[0])
        x, y = p[0] + u[0] * along, p[1] + u[1] * along
        assert math.isclose(math.hypot(x, y), radius / 2, rel_tol=1e-9)
        gaps.append(_center_at(upper, x, y) - _center_at(lower, x, y))
    # The beam's depth less its housing, measured plumb.
    tilt = math.asin(float(beams[0].get_length_direction_global()[2]))
    assert all(math.isclose(gap, float(inches(13, 2)) / math.cos(tilt), rel_tol=1e-9) for gap in gaps)


def test_every_rafter_runs_straight_over_a_post_and_an_upper_post():
    frame = _pavilion()
    for rafter, post, upper in zip(*(_named(frame, name) for name in ("Rafter", "Post", "Upper Post"))):
        for standing in (post, upper):
            x, y = (float(c) for c in list(standing.get_bottom_position_global())[:2])
            _center_at(rafter, x, y)


def test_the_plan_takes_it_apart():
    solution = solve_frame_assembly(_pavilion())
    assert solution is not None and not solution.proposed
    assert [problem.message for problem in solution.problems] == []
    assert {step.stage for step in solution.steps} == set(range(len(solution.stages)))


def test_rafters_that_leave_no_room_for_the_ring_are_refused():
    try:
        _pavilion(rafter_pitch=(6, 12))
    except ValueError as error:
        assert "upper posts are too short" in str(error)
    else:
        raise AssertionError("a 6:12 roof should be refused")
