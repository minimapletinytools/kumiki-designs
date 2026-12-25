"""Tests for the Poffenberger bank barn frame."""

import importlib.util
import warnings

import pytest

from kumiki import feet, inches, solve_frame_assembly
from kumiki_designs import EXAMPLES


@pytest.fixture(scope="module")
def frame():
    path = EXAMPLES / "🤖" / "poffenberger_bank_barn.py"
    spec = importlib.util.spec_from_file_location("poffenberger_bank_barn", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        spec.loader.exec_module(module)
        return module.poffenberger_bank_barn()


def _timbers(frame):
    return {cut.timber.ticket.path: cut.timber for cut in frame.cut_timbers}


def test_the_plan_takes_the_barn_apart(frame):
    solution = solve_frame_assembly(frame)
    assert solution is not None and not solution.proposed
    assert [problem.message for problem in solution.problems] == []
    assert len(solution.stages) == 19
    # Every stage moves something, and nothing is left joined.
    assert {step.stage for step in solution.steps} == set(range(19))
    assert not [warning for warning in solution.warnings if warning.startswith("in no stage")]


def test_the_barn_keeps_the_habs_drawings_dimensions(frame):
    timbers = _timbers(frame)
    # Bent centerlines on sheet 3, from the west corner post's center.
    bents = [float(timbers[f"tie beam {i}"].get_bottom_position_global()[0]) for i in range(1, 6)]
    spacing = [b - a for a, b in zip(bents, bents[1:])]
    expected = [feet(19) + inches(49, 8), feet(19) + inches(95, 8), feet(16) + inches(9), feet(23) + inches(37, 8)]
    assert spacing == pytest.approx([float(e) for e in expected])
    # Top of plate 15'-1 1/8" above the upper floor, the top of the sills (sheet 1).
    plate = timbers["plate S west"]
    plate_top = float(plate.get_bottom_position_global()[2]) + float(plate.size[1]) / 2
    sill_top = float(inches(31, 4))
    assert plate_top - sill_top == pytest.approx(float(feet(15) + inches(9, 8)))
    assert sum(path.startswith("rafter") for path in timbers) == 74


def test_each_bent_has_the_framing_on_section_a_a(frame):
    timbers = _timbers(frame)
    for name in ("cross beam", "tie beam"):
        assert sum(path.startswith(name) for path in timbers) == 5
    for name in ("queen post", "upper post", "strut"):
        assert sum(path.startswith(name) for path in timbers) == 10
    assert not [path for path in timbers if path.startswith("collar")]
    # Each queen post stands on the tie beam over its upper post, and leans out to its purlin.
    for bent in range(1, 6):
        for side, out in (("S", -1), ("N", 1)):
            queen, upper = timbers[f"queen post {side} {bent}"], timbers[f"upper post {side} {bent}"]
            assert float(queen.get_bottom_position_global()[1]) == pytest.approx(float(upper.get_bottom_position_global()[1]))
            assert out * float(queen.get_length_direction_global()[1]) > 0.3
