"""
Tests that the Anarchist's Workbench builds, that no parts or pegs overlap, and that its assembly
plan takes it apart.
"""

import importlib.util
import warnings
from itertools import combinations

import numpy as np
from manifold3d import Manifold, Mesh64

from kumiki.kigumi_at_home import RenderMode, _accessory_to_trimesh, _cut_timber_to_trimesh
from kumiki.timber import solve_frame_assembly
from kumiki_designs import EXAMPLES

# Overlaps smaller than this are rounding in the meshes.
SLIVER = 1e-9


def _bench():
    """Build the bench with every warning raised as an error."""
    spec = importlib.util.spec_from_file_location(
        "anarchists_workbench", EXAMPLES / "🤖" / "anarchists_workbench.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        return module.anarchists_workbench()


def _manifold(mesh) -> Manifold:
    return Manifold(Mesh64(vert_properties=np.array(mesh.vertices, dtype=np.float64, order="C"),
                           tri_verts=np.array(mesh.faces, dtype=np.uint64, order="C")))


def _solid(cut_timber) -> Manifold:
    return _manifold(_cut_timber_to_trimesh(cut_timber, RenderMode.FULL_CUTS))


def test_the_bench_has_a_four_board_top_and_a_ten_board_tray():
    paths = [cut.timber.ticket.path for cut in _bench().cut_timbers]
    assert sorted(p for p in paths if p.startswith("Top/")) == [f"Top/Board {i}" for i in range(1, 5)]
    assert len([p for p in paths if p.startswith("Tray/")]) == 10
    assert len(paths) == 4 + 10 + 4 + 4


def test_no_two_parts_overlap():
    solids = {cut.timber.ticket.path: _solid(cut) for cut in _bench().cut_timbers}
    overlaps = [(a, b, (solids[a] ^ solids[b]).volume()) for a, b in combinations(sorted(solids), 2)]
    assert [(a, b) for a, b, volume in overlaps if volume > SLIVER] == []


def test_no_two_pegs_overlap():
    pegs = [_manifold(_accessory_to_trimesh(peg)) for peg in _bench().accessories]
    assert len(pegs) == 8
    assert [(a, b) for a, b in combinations(range(len(pegs)), 2) if (pegs[a] ^ pegs[b]).volume() > SLIVER] == []


def test_each_peg_is_clear_of_every_part_but_the_tenon_it_drawbores():
    bench = _bench()
    solids = {cut.timber.ticket.path: _solid(cut) for cut in bench.cut_timbers}
    for peg in bench.accessories:
        peg_solid = _manifold(_accessory_to_trimesh(peg))
        touched = [path for path, solid in solids.items() if (peg_solid ^ solid).volume() > SLIVER]
        assert len(touched) == 1 and touched[0].endswith("Stretcher")


def test_the_plan_takes_the_bench_apart():
    solution = solve_frame_assembly(_bench())
    assert solution is not None and not solution.proposed
    assert [problem.message for problem in solution.problems] == []
    assert len(solution.stages) == 4
    # Every stage moves something, and nothing is left joined.
    assert {step.stage for step in solution.steps} == set(range(4))
    assert not [warning for warning in solution.warnings if warning.startswith("in no stage")]
