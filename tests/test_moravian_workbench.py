"""
Tests that the Moravian workbench builds and that its assembly plan takes it apart.
"""

import importlib.util
import warnings

from kumiki.timber import solve_frame_assembly
from kumiki_designs import EXAMPLES


def _bench():
    """Build the bench with every warning raised as an error."""
    spec = importlib.util.spec_from_file_location(
        "moravian_workbench", EXAMPLES / "woodworking" / "moravian_workbench.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        return module.moravian_workbench()


def test_the_bench_builds_with_all_its_timbers():
    frame = _bench()
    paths = sorted(cut.timber.ticket.path for cut in frame.cut_timbers)
    assert len([path for path in paths if path.endswith("Leg")]) == 4
    assert len([path for path in paths if path.endswith("Stretcher")]) == 2
    assert len([path for path in paths if path.endswith("Dowel")]) == 4
    assert "Top" in paths


def test_the_plan_takes_the_bench_apart():
    solution = solve_frame_assembly(_bench())
    assert solution is not None and not solution.proposed
    assert [problem.message for problem in solution.problems] == []
    assert len(solution.stages) == 5
    # Every stage moves something, and nothing is left joined.
    assert {step.stage for step in solution.steps} == set(range(5))
    assert not [warning for warning in solution.warnings if warning.startswith("in no stage")]
