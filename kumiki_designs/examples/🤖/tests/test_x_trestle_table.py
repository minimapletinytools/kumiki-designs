"""Tests of the X-trestle table: its build, its stretcher through the crossings and its assembly plan."""

import importlib.util
import warnings

import pytest

from kumiki.timber import solve_frame_assembly
from kumiki_designs import EXAMPLES


@pytest.fixture(scope="module")
def table():
    path = EXAMPLES / "🤖" / "x_trestle_table.py"
    spec = importlib.util.spec_from_file_location("x_trestle_table", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        return module, module.x_trestle_table()


def test_the_stretcher_runs_through_the_center_of_each_x(table):
    module, frame = table
    timbers = {cut.timber.ticket.path: cut.timber for cut in frame.cut_timbers}
    stretcher = timbers["Stretcher"]
    crossing_height = (module.table_height - module.top_size[1]) / 2
    middle = stretcher.get_bottom_position_global() + stretcher.get_length_direction_global() * stretcher.length / 2
    assert [float(x) for x in middle] == pytest.approx([0, 0, float(crossing_height)])
    # Both legs of each X carry the mortise, and one key locks each end.
    mortised = {path for joint in frame.source_joints
                if joint.ticket.joint_type in ("tusked_mortise_and_tenon", "crossing_mortise")
                for path in joint.cuttings if path != "Stretcher"}
    assert mortised == {f"{side} Trestle/{leg} Leg" for side in ("West", "East") for leg in ("Rising", "Falling")}
    assert len(frame.accessories) == 2


def test_nothing_overlaps_when_assembled(table):
    trimesh = pytest.importorskip("trimesh")
    from kumiki.blueprint import _cut_timber_to_trimesh, _joint_accessory_to_trimesh

    _, frame = table
    parts = [_cut_timber_to_trimesh(cut) for cut in frame.cut_timbers]
    parts += [_joint_accessory_to_trimesh(accessory) for accessory in frame.accessories]
    # An empty intersection makes trimesh warn about its zero volume.
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for i, first in enumerate(parts):
            for second in parts[i + 1:]:
                assert abs(trimesh.boolean.intersection([first, second]).volume) < 1e-9


def test_the_plan_takes_the_table_apart(table):
    """The top lifts off, each key lifts out, the trestles part along the stretcher, then each X comes apart."""
    _, frame = table
    solution = solve_frame_assembly(frame)
    assert solution is not None and not solution.proposed
    assert [problem.message for problem in solution.problems] == []
    assert len(solution.stages) == 3
    # Every stage moves something, and nothing is left joined.
    assert {step.stage for step in solution.steps} == {0, 1, 2}
    assert not [warning for warning in solution.warnings if warning.startswith("in no stage")]
    names = {cut.timber.ticket.kumiki_id: cut.timber.ticket.path for cut in frame.cut_timbers}
    keys, trestles = [step for step in solution.steps if step.name == "trestles"]
    assert all(m.member_key not in names for m in keys.movements) and len(keys.movements) == 2
    assert {tuple(round(float(x), 6) for x in m.direction) for m in keys.movements} == {(0.0, 0.0, 1.0)}
    moved = {names[m.member_key]: round(float(m.direction[0]), 6) for m in trestles.movements}
    assert moved == {"West Trestle/Rising Leg": -1.0, "West Trestle/Falling Leg": -1.0,
                     "East Trestle/Rising Leg": 1.0, "East Trestle/Falling Leg": 1.0}
