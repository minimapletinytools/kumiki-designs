"""Tests for the Viking bed design."""

import importlib.util
import warnings

from kumiki.timber import solve_frame_assembly
from kumiki_designs import EXAMPLES


def _bed():
    spec = importlib.util.spec_from_file_location("viking_bed", EXAMPLES / "🤖" / "viking_bed.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return module.viking_bed()


def test_the_bed_builds_without_warnings():
    spec = importlib.util.spec_from_file_location("viking_bed", EXAMPLES / "🤖" / "viking_bed.py")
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


def test_the_rail_and_end_board_tusks_lie_level_and_the_middle_slats_stand():
    """Ten tusks: two per side rail and two per end board, driven sideways, and one at each end of the
    middle slat, driven down."""
    frame = _bed()
    assert len(frame.accessories) == 10
    drives = [abs(float(tusk.assembly_freedom.translations[0].direction[2])) for tusk in frame.accessories]
    assert sorted(round(d) for d in drives) == [0] * 8 + [1] * 2


def test_the_posts_stand_99_cm_apart_inside():
    """The source's 1.09 m end board, less a 5 cm tenon at each end."""
    frame = _bed()
    posts = [ct.timber for ct in frame.cut_timbers if "Post" in str(ct.timber.ticket.path)]
    assert len(posts) == 4
    xs = sorted(float(post.transform.position[0]) for post in posts)
    post_width = 0.10
    assert abs((xs[-1] - xs[0]) - post_width - 0.99) < 1e-9
