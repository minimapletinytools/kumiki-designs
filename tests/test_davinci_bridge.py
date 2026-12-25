"""Tests for Leonardo da Vinci's self-supporting bridge."""

import importlib.util
import warnings
from dataclasses import replace

import pytest

from kumiki import CutTimber, RoundTimber, create_timber, create_v2, create_v3, cos, degrees, mm, sin
from kumiki.timber import solve_frame_assembly
from kumiki_designs import EXAMPLES


def _load():
    spec = importlib.util.spec_from_file_location("davinci_bridge", EXAMPLES / "other" / "davinci_bridge.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bridge = _load()


@pytest.mark.parametrize("shape", ["ROUND", "SQUARE"])
def test_builds_without_warnings(shape):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        bridge.davinci_bridge(replace(bridge.DAVINCI_BRIDGE, values={"timber_shape": bridge.TimberShape[shape]}))


def test_the_plan_takes_it_apart():
    solution = solve_frame_assembly(bridge.davinci_bridge())
    assert solution is not None and not solution.proposed
    assert [problem.message for problem in solution.problems] == []
    assert len(solution.stages) == 11
    # Every stage moves something, and nothing is left joined.
    assert {step.stage for step in solution.steps} == set(range(11))
    assert not [warning for warning in solution.warnings if warning.startswith("in no stage")]


@pytest.mark.parametrize("bays", [6, 7, 8])
@pytest.mark.parametrize("shape", ["ROUND", "SQUARE"])
def test_weaves_two_bay_beam_groups_over_its_crossbars(bays, shape):
    frame = bridge.davinci_bridge(replace(
        bridge.DAVINCI_BRIDGE, values={"bays": bays, "timber_shape": bridge.TimberShape[shape]}))
    paths = [cut.timber.ticket.path for cut in frame.cut_timbers]
    assert sum(path.startswith("crossbar") for path in paths) == bays + 1
    # Three beams on each side of the middle in every group.
    assert sum(path.startswith("beam") for path in paths) == 6 * (bays - 1)
    assert all(isinstance(cut.timber, RoundTimber) == (shape == "ROUND") for cut in frame.cut_timbers)
    # Each beam is notched where it crosses three crossbars.
    assert len(frame.source_joints) == 3 * 6 * (bays - 1)
    assert {joint.ticket.joint_type for joint in frame.source_joints} == {
        "saddle_notch" if shape == "ROUND" else "cross_lap"}


def test_is_three_times_as_wide_as_one_pair_per_group():
    def crossbar_length(frame):
        return next(cut.timber.length for cut in frame.cut_timbers if cut.timber.ticket.path == "crossbar 0")

    wide = bridge.davinci_bridge()
    narrow = bridge.davinci_bridge(replace(bridge.DAVINCI_BRIDGE, values={"beams_per_side": 1}))
    assert len(narrow.cut_timbers) == 7 + 2 * 5
    assert 2.8 < float(crossbar_length(wide) / crossbar_length(narrow)) < 3


def test_saddle_notches_cradle_each_log_in_the_other():
    # A crossbar along y at the origin; a beam crossing 120 mm above it, sloping 20 degrees in xz.
    # Both are 150 mm logs, so they overlap by 30 mm, split 15 mm into each.
    tilt = degrees(20)
    along = create_v3(cos(tilt), 0, sin(tilt))
    up = create_v3(-sin(tilt), 0, cos(tilt))

    def log(length, bottom, direction, width):
        timber = create_timber(length=length, size=create_v2(mm(150), mm(150)), bottom_position=bottom,
                               length_direction=direction, width_direction=width)
        return RoundTimber.from_perfect_timber_within(timber, diameter=mm(150))

    crossbar = log(mm(800), create_v3(0, mm(-400), 0), create_v3(0, 1, 0), create_v3(0, 0, 1))
    beam = log(mm(2000), up * mm(120) - along * mm(300), along, create_v3(0, 1, 0))
    joint = bridge._cut_saddle_notch_custom_joint(crossbar, beam)

    def contains(cutting, point):
        csg = CutTimber(cutting.timber, cuts=[cutting]).render_timber_with_cuts_csg_local()
        return csg.contains_point(cutting.timber.transform.global_to_local(point))

    cut_crossbar, cut_beam = joint.cuttings["timberA"], joint.cuttings["timberB"]
    across = create_v3(0, 1, 0)
    # The plane is 60 mm up the line between the centerlines: the crossbar keeps the wood below it and
    # the beam the wood above.
    assert contains(cut_crossbar, up * mm(55)) and not contains(cut_crossbar, up * mm(65))
    assert contains(cut_beam, up * mm(65)) and not contains(cut_beam, up * mm(55))
    # The crossbar's notch is as wide as the beam is round: 45 mm either side at the plane, wider
    # higher up, and its top is whole past that.
    assert not contains(cut_crossbar, up * mm(70) + across * mm(50))
    assert contains(cut_crossbar, up * mm(62) + across * mm(50))
    assert contains(cut_crossbar, up * mm(70) + across * mm(60))
    assert joint.cuttings["timberA"].assembly_freedom is not None


def test_names_the_bays_that_fit_when_the_notches_would_not():
    with pytest.raises(ValueError, match="Use 6 to 8 bays"):
        bridge.davinci_bridge(replace(bridge.DAVINCI_BRIDGE, values={"bays": 4}))
