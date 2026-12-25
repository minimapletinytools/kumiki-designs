"""Tests for the Viking bed design."""

import importlib.util
import warnings

from kumiki.timber import solve_frame_assembly
from kumiki_designs import EXAMPLES


def _bed():
    spec = importlib.util.spec_from_file_location("viking_bed", EXAMPLES / "furniture" / "viking_bed.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return module.viking_bed()


def test_the_bed_builds_without_warnings():
    spec = importlib.util.spec_from_file_location("viking_bed", EXAMPLES / "furniture" / "viking_bed.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        spec.loader.exec_module(module)
        frame = module.viking_bed()
    assert len(frame.cut_timbers) == 17


def test_the_beds_plan_takes_it_apart():
    solution = solve_frame_assembly(_bed())
    assert solution is not None and not solution.proposed
    assert [problem.message for problem in solution.problems] == []
    assert len(solution.stages) == 6
    # Every stage moves something, and nothing is left joined.
    assert {step.stage for step in solution.steps} == set(range(6))
    assert not [warning for warning in solution.warnings if warning.startswith("in no stage")]


def test_every_tusk_in_the_bed_lies_level():
    """Ten tusks: two per side rail, two per end board, one at each end of the middle slat. Each is
    driven and knocked out sideways, and its thickness stands upright."""
    frame = _bed()
    assert len(frame.accessories) == 10
    for tusk in frame.accessories:
        (drive,) = tusk.assembly_freedom.translations
        assert abs(float(drive.direction[2])) < 1e-9
        assert abs(abs(float(tusk.transform.orientation.matrix[2, 2])) - 1) < 1e-9
