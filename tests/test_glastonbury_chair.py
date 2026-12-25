"""Tests that the Glastonbury chair builds and that its assembly plan takes it apart."""

import importlib.util
import warnings

from kumiki.timber import solve_frame_assembly
from kumiki_designs import EXAMPLES


def _chair():
    """Build the chair, raising on any warning."""
    spec = importlib.util.spec_from_file_location("glastonbury_chair", EXAMPLES / "furniture" / "glastonbury_chair.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        return module.glastonbury_chair()


def test_the_chair_builds_with_no_warnings():
    frame = _chair()
    paths = [cut.timber.ticket.path for cut in frame.cut_timbers]
    assert len(paths) == len(set(paths))
    assert {"Seat Board", "Back Board"} <= set(paths)


def test_the_chairs_plan_takes_it_apart():
    solution = solve_frame_assembly(_chair())
    assert solution is not None and not solution.proposed
    assert [problem.message for problem in solution.problems] == []
    assert not solution.warnings
    assert len(solution.stages) == 3
    # Every stage moves something.
    assert {step.stage for step in solution.steps} == {0, 1, 2}
