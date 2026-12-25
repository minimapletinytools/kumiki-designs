"""Tests that the bog chair builds and that its assembly plan takes it apart."""

import importlib.util
import warnings

import pytest

from kumiki.timber import solve_frame_assembly
from kumiki_designs import EXAMPLES


def _bog_chair():
    """Build the bog chair, raising on any warning."""
    spec = importlib.util.spec_from_file_location("bog_chair", EXAMPLES / "furniture" / "bog_chair.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        return module.bog_chair()


def test_the_bog_chair_plan_takes_it_apart():
    frame = _bog_chair()
    solution = solve_frame_assembly(frame)
    assert solution is not None and not solution.proposed
    assert [problem.message for problem in solution.problems] == []
    assert len(solution.stages) == 1
    # The one stage moves something, and nothing is left joined.
    assert {step.stage for step in solution.steps} == {0}
    assert not [warning for warning in solution.warnings if warning.startswith("in no stage")]


def test_the_bog_chair_seat_slides_out_along_itself():
    """The seat's tenon leaves the back's slot the way it went in, toward the seat's front."""
    frame = _bog_chair()
    solution = solve_frame_assembly(frame)
    assert solution is not None and not solution.problems
    seat = next(cut.timber for cut in frame.cut_timbers if cut.timber.ticket.path == "Seat")
    [step] = solution.steps
    [movement] = step.movements
    along = seat.get_length_direction_global()
    assert sum(float(movement.direction[i]) * float(along[i]) for i in range(3)) == pytest.approx(1)
