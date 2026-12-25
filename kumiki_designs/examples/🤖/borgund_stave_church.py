# 🤖🤖🤖🤖🤖🤖
# Last checked on kumiki 0.9.22
"""Purpose
-------
Build the timber frame of Borgund stave church (Lærdal, Norway, about 1180-1250), a Sogn-type
stave church with a raised middle room, from public-domain measured drawings: H. M. Schirmer's
survey of 1861 and G. A. Bull's plan and long section of 1856.

Concepts demonstrated — overview
--------------------------------
Large timber-frame building; round masts; a frame inside a frame; St Andrew's crosses; wall planks
standing in grooves, tongued and grooved to each other; scissor-braced roof trusses; an assembly
plan in stages.

Concepts demonstrated — details
-------------------------------
Four ground sills cross under the nave in a square, halved where they cross. The outer wall sills
lie on their ends, lapped at the corners. Round corner posts stand on the sill corners, and wall
planks stand between them in grooves in the sills and the wall plates, each tongued into the next
and the end ones into grooves in the corner posts.

Inside, twelve round masts stand on the ground sills, their feet notched over them. On each long
side the middle mast is missing below, leaving a double bay for the side doors; there a short
floating mast stands on the lower girt. The masts are joined all round by a lower girt, with a
knee brace from each mast to it standing in for the carved arches, an upper girt with a St
Andrew's cross in every bay between the two, and a clerestory sill. Planks stand between the masts
from the clerestory sill to the nave wall plates. Ties run from each mast out to the outer wall
plates, and the aisle rafters and hips run from the outer wall plates up to the clerestory sills
and the corner masts.

The nave roof has five trusses, one over each mast across the nave: two rafters joined at the
ridge, two scissor braces crossing below the ridge, and a collar below where they cross, all
lapped together. Two tie beams cross the nave on the wall plates. Every joint is wood: halved
laps, housings, notches, pegged mortise and tenons, tongue and groove; the rafters are halved
together at the ridge.

Recipe notes
------------
Scaled off Schirmer's Grundplan (sheet 2) and his sections CD (sheet 4) and AB (sheet 3) by their
15-alen scale bars (1 alen = 0.6275 m), and checked against Bull's plan: masts 1.25 m apart along
the nave, the floating mast's bay doubled, and 1.31 m, 1.24 m, 1.31 m across it; outer walls
7.28 m by 6.13 m between their corner posts; lower girt 3.40 m, aisle wall plate 3.66 m, aisle
roof at the masts 5.49 m, nave wall plate 7.01 m and ridge 10.0 m above the ground. The masts
measure 0.31 m across on Schirmer and 0.44 m on Bull; they are 0.34 m here. The upper girt is put
at 4.40 m, between the two sections' 4.31 m and 4.50 m. The clerestory sill's height follows from
the aisle roof. Estimated: every section but the masts' and corner posts', the knee braces, the
plank width, the sills' heights, and the outer sills lying on the ground sills' ends (Schirmer
draws them on the ground). Left out: the chancel and apse, the gallery (svalgang) outside, the
roof turret, the gable boarding, the doors and windows, the arched braces under the roof, the
wind braces in the roof planes and the jack rafters at the aisle roof's corners.
"""

__title__ = {"en": "Borgund stave church", "ja": "ボルグンの木造教会"}

from dataclasses import replace
from typing import Dict, List, Optional, Sequence, Tuple

from kumiki import *

BORGUND = kiwari(
    scale=kiwari.number(1, minimum=0.1, about="Every length times this; 1 is the church's own size"),
    plank_width=kiwari.length(mm(300), about="Widest the wall planks may be; each wall's are made equal"),
)

# Plan, in mm, from Schirmer's Grundplan: the nave's long axis is X (west to east), Y is north.
MAST_X = (-2500, -1250, 0, 1250, 2500)   # Along the long sides; the middle one floats.
MAST_Y = (-1930, -620, 620, 1930)        # Across the nave.
WALL_X = 3640                            # Outer wall centerlines, from the middle.
WALL_Y = 3065

# Heights above the ground, the underside of the ground sills.
LOWER_GIRT_TOP = 3400
UPPER_GIRT_TOP = 4400
OUTER_PLATE_TOP = 3660
AISLE_ROOF_AT_MASTS = 5490               # The aisle roof's upper face where it meets the mast line.
NAVE_PLATE_TOP = 7010
RIDGE = 10000                            # The rafters' top faces at the ridge.

# Sections, in mm: (across, tall) for horizontal members, (thick, wide) for the others.
MAST_DIAMETER = 340
CORNER_POST_DIAMETER = 380
GROUND_SILL = (240, 300)
OUTER_SILL = (220, 300)
OUTER_SILL_DROP = 100                    # How far the outer sills sit down into the ground sills.
OUTER_PLATE = (220, 250)
NAVE_PLATE = (220, 300)
GIRT = (140, 250)
CLERESTORY_SILL = (140, 220)
CROSS_ARM = (80, 150)
KNEE = (100, 140)
TIE = (140, 200)
RAFTER = (120, 160)
SCISSOR = (100, 140)
COLLAR = (100, 160)
TIE_BEAM = (180, 220)
AISLE_RAFTER = (100, 140)
HIP = (120, 160)
PLANK_THICKNESS = 80

MAST_NOTCH = 100                         # Depth of the notch in a mast's foot over its sill.
GROOVE = 30                              # Depth of the plank grooves.
SEAT = 20                                # How far rafters sit down into the plates' outer edges.
NAVE_EAVE = 400
AISLE_EAVE = 400
NAVE_TIE_BEAM_X = 1610                   # The two tie beams, either side of the middle (section AB).
COLLAR_RISE = 0.54                       # Collar height, as a share of plate to ridge (section CD).
SCISSOR_REACH = 0.8                      # Where a scissor brace meets the far rafter, plate to ridge.
CROSS_INSET = 300                        # A cross arm's foot from the mast's centerline.
KNEE_REACH = 0.36                        # How far along the girt a knee brace reaches, per bay.
KNEE_SLOPE = 4 / 3                       # Its drop down the mast over its reach.


def _member(name: str, start: V3, end: V3, size: V2, width_direction: V3, tag: str) -> Timber:
    """Return a timber whose centerline runs from `start` to `end`; `size[0]` lies along `width_direction`."""
    return create_timber(length=safe_norm(end - start), size=size, bottom_position=start,
                         length_direction=safe_normalize_vector(end - start), width_direction=width_direction,
                         ticket=TimberTicket(name, tags=(tag,)))


def _round(name: str, x: Numeric, y: Numeric, bottom: Numeric, top: Numeric, diameter: Numeric, tag: str) -> RoundTimber:
    """Return a plumb round timber; joints take their shoulders on the square around the circle."""
    return RoundTimber(length=top - bottom, size=create_v2(diameter, diameter), diameter=diameter,
                       transform=Transform(position=create_v3(x, y, bottom), orientation=Orientation.identity()),
                       ticket=TimberTicket(name, tags=(tag,)))


def _plank(name: str, center: V3, along: V3, bottom: Numeric, top: Numeric, width: Numeric,
           thickness: Numeric, tag: str) -> Board:
    """Return a plumb plank from `bottom` to `top`, its width along `along`, centered on `center` in plan."""
    timber = create_timber(length=top - bottom, size=create_v2(width, thickness),
                           bottom_position=create_v3(center[0], center[1], bottom),
                           length_direction=create_v3(0, 0, 1), width_direction=along, ticket=TimberTicket(name, tags=(tag,)))
    return Board(length=timber.length, size=timber.size, transform=timber.transform, ticket=timber.ticket)


def _mortise_and_tenon(butt: Timber, receiving: Timber, end: TimberEnd, width: Numeric, thickness: Numeric,
                       length: Numeric, depth: Numeric, peg: Optional[Numeric] = None, angled: bool = False) -> Joint:
    """Return a mortise and tenon, the tenon `width` in the plane of the two timbers and `thickness` across it.

    `peg` is the diameter of a peg through the joint, square to that plane. `angled` bores the
    mortise square to the receiving face, for a timber that meets it at a slant.
    """
    across = safe_normalize_vector(cross_product(butt.get_length_direction_global(), receiving.get_length_direction_global()))
    front = butt.get_closest_oriented_long_face_from_global_direction(across)
    pegs = None if peg is None else SimplePegParameters(
        shape=PegShape.ROUND, peg_positions=[(peg * scalar(7, 4), scalar(0))], size=peg, depth=None, stickout_length=scalar(0))
    return cut_mortise_and_tenon_joint_on_plane_aligned_timbers(
        ButtJointTimberArrangement(butt, receiving, end, front_face_on_butt_timber=front),
        tenon_length=length, tenon_width_relative_to_joint=width, tenon_height_relative_to_joint=thickness,
        mortise_depth=depth, peg_parameters=pegs, bore_mortise_perpendicular_to_face=angled)


def _slanted_tenon(butt: Timber, receiving: Timber, end: TimberEnd, tenon: V2, length: Numeric, depth: Numeric,
                   shoulder: Numeric, square_to_face: bool) -> Joint:
    """Return a mortise and tenon for a timber that comes in out of the receiving timber's planes.

    The tenon follows the butt timber's axis; `tenon` is its section in the butt timber's (width,
    height). The shoulder lies `shoulder` from the receiving timber's centerline, parallel to its
    face toward the butt timber if `square_to_face`, otherwise parallel to its length and as
    square to the tenon as that allows.
    """
    return cut_mortise_and_tenon_joint(
        ButtJointTimberArrangement(butt, receiving, end), tenon_size=tenon, tenon_length=length, mortise_depth=depth,
        set_mortise_shoulder_parallel_to_face=square_to_face,
        mortise_shoulder_distance_from_centerline_or_centerplane=shoulder)


def _groove(housing: Timber, housed: Sequence[Timber], leaving: V3, freed_after: Numeric) -> Joint:
    """Return `housing` cut to take each of `housed`, each able to leave it along `leaving`.

    A free house joint says nothing of how it comes apart; this gives each housed timber its way
    out, free once it has gone `freed_after`, so the assembly plan checks the grooves too.
    """
    joint = cut_free_house_joint(housing, list(housed))
    out = AssemblyFreedom.translation(leaving, freed_after)
    back = AssemblyFreedom.translation(-leaving, freed_after)
    return replace(joint, cuttings={key: replace(cutting, assembly_freedom=back if key == "housing_timber" else out)
                                    for key, cutting in joint.cuttings.items()})


def _lap(lower: Timber, upper: Timber, toward: V3) -> Joint:
    """Return a halved lap, `upper` lying on the side of `lower` that faces `toward`."""
    return cut_plain_cross_lap_joint(CrossJointTimberArrangement(
        lower, upper, front_face_on_timber1=lower.get_closest_oriented_long_face_from_global_direction(toward)))


def _housing(housing: Timber, housed: Timber, toward: V3) -> Joint:
    """Return a housing cut in `housing`'s face that faces `toward`, to take `housed` whole."""
    return cut_plain_cross_lap_house_joint(CrossJointTimberArrangement(
        housing, housed, front_face_on_timber1=housing.get_closest_oriented_long_face_from_global_direction(toward)))


def _pitch(rise: Numeric, run: Numeric, depth: Numeric) -> Numeric:
    """Return the pitch at which a rafter `depth` deep, its underside rising `rise` over `run` to the top
    face's height, gets there: the underside rises `rise - depth / cos(pitch)`."""
    pitch = atan2(rise, run)
    for _ in range(40):
        pitch = atan2(rise - depth / cos(pitch), run)
    return pitch


@frame
def borgund_stave_church(k: Optional[Kiwari] = None) -> Frame:
    """Build the church's frame, centered on the nave, its long axis along X with the east end at +X."""
    k = BORGUND.resolve(k)
    s = k.number("scale")

    def d(value: float) -> Numeric:
        return mm(value) * s

    def size(pair: Tuple[int, int]) -> V2:
        return create_v2(d(pair[0]), d(pair[1]))

    def point(x: Numeric, y: Numeric, z: Numeric) -> V3:
        return create_v3(x, y, z)

    up = create_v3(0, 0, 1)
    east = create_v3(1, 0, 0)
    north = create_v3(0, 1, 0)
    mast_x = [d(x) for x in MAST_X]
    mast_y = [d(y) for y in MAST_Y]
    wall_x, wall_y = d(WALL_X), d(WALL_Y)
    mast_radius = d(MAST_DIAMETER) / 2
    post_radius = d(CORNER_POST_DIAMETER) / 2
    joints: List[Joint] = []

    # Ground sills: two along the nave under the long rows of masts, two across it under the end
    # rows, halved where they cross under the corner masts, reaching past the outer walls.
    ground = size(GROUND_SILL)
    ground_top = ground[1]
    reach = d(300)
    ground_sills = {
        "N": _member("ground sill N", point(-wall_x - reach, mast_y[-1], ground_top / 2),
                     point(wall_x + reach, mast_y[-1], ground_top / 2), ground, north, "ground sill"),
        "S": _member("ground sill S", point(-wall_x - reach, mast_y[0], ground_top / 2),
                     point(wall_x + reach, mast_y[0], ground_top / 2), ground, north, "ground sill"),
        "W": _member("ground sill W", point(mast_x[0], -wall_y - reach, ground_top / 2),
                     point(mast_x[0], wall_y + reach, ground_top / 2), ground, east, "ground sill"),
        "E": _member("ground sill E", point(mast_x[-1], -wall_y - reach, ground_top / 2),
                     point(mast_x[-1], wall_y + reach, ground_top / 2), ground, east, "ground sill"),
    }
    for along in ("N", "S"):
        for across in ("W", "E"):
            joints.append(_lap(ground_sills[along], ground_sills[across], up))

    # Outer wall sills on the ground sills' ends, lapped at the corners; the end walls' sills on top.
    outer = size(OUTER_SILL)
    outer_sill_z = ground_top - d(OUTER_SILL_DROP) + outer[1] / 2
    outer_sill_top = outer_sill_z + outer[1] / 2
    outer_sills = {
        "N": _member("outer sill N", point(-wall_x - outer[0] / 2, wall_y, outer_sill_z),
                     point(wall_x + outer[0] / 2, wall_y, outer_sill_z), outer, north, "outer sill"),
        "S": _member("outer sill S", point(-wall_x - outer[0] / 2, -wall_y, outer_sill_z),
                     point(wall_x + outer[0] / 2, -wall_y, outer_sill_z), outer, north, "outer sill"),
        "W": _member("outer sill W", point(-wall_x, -wall_y - outer[0] / 2, outer_sill_z),
                     point(-wall_x, wall_y + outer[0] / 2, outer_sill_z), outer, east, "outer sill"),
        "E": _member("outer sill E", point(wall_x, -wall_y - outer[0] / 2, outer_sill_z),
                     point(wall_x, wall_y + outer[0] / 2, outer_sill_z), outer, east, "outer sill"),
    }

    def corner_laps(pieces: Dict[str, Timber]) -> None:
        """Lap the four pieces of a ring at its corners, the end walls' pieces on top."""
        for along, across_end in (("N", TimberEnd.TOP), ("S", TimberEnd.BOTTOM)):
            for across, along_end in (("W", TimberEnd.BOTTOM), ("E", TimberEnd.TOP)):
                joints.append(cut_plain_corner_lap_joint_on_plane_aligned_timbers(CornerJointTimberArrangement(
                    pieces[along], pieces[across], along_end, across_end,
                    front_face_on_timber1=pieces[along].get_closest_oriented_long_face_from_global_direction(up))))

    corner_laps(outer_sills)
    joints.append(_lap(ground_sills["W"], outer_sills["N"], up))
    joints.append(_lap(ground_sills["E"], outer_sills["N"], up))
    joints.append(_lap(ground_sills["W"], outer_sills["S"], up))
    joints.append(_lap(ground_sills["E"], outer_sills["S"], up))
    joints.append(_lap(ground_sills["N"], outer_sills["W"], up))
    joints.append(_lap(ground_sills["S"], outer_sills["W"], up))
    joints.append(_lap(ground_sills["N"], outer_sills["E"], up))
    joints.append(_lap(ground_sills["S"], outer_sills["E"], up))

    # Outer wall plates, lapped at the corners like the sills.
    outer_plate = size(OUTER_PLATE)
    outer_plate_top = d(OUTER_PLATE_TOP)
    outer_plate_bottom = outer_plate_top - outer_plate[1]
    outer_plate_z = outer_plate_top - outer_plate[1] / 2
    outer_plates = {
        "N": _member("outer plate N", point(-wall_x - outer_plate[0] / 2, wall_y, outer_plate_z),
                     point(wall_x + outer_plate[0] / 2, wall_y, outer_plate_z), outer_plate, north, "outer plate"),
        "S": _member("outer plate S", point(-wall_x - outer_plate[0] / 2, -wall_y, outer_plate_z),
                     point(wall_x + outer_plate[0] / 2, -wall_y, outer_plate_z), outer_plate, north, "outer plate"),
        "W": _member("outer plate W", point(-wall_x, -wall_y - outer_plate[0] / 2, outer_plate_z),
                     point(-wall_x, wall_y + outer_plate[0] / 2, outer_plate_z), outer_plate, east, "outer plate"),
        "E": _member("outer plate E", point(wall_x, -wall_y - outer_plate[0] / 2, outer_plate_z),
                     point(wall_x, wall_y + outer_plate[0] / 2, outer_plate_z), outer_plate, east, "outer plate"),
    }
    corner_laps(outer_plates)

    # Corner posts, tenoned into the top piece of each sill corner and the bottom piece of each
    # plate corner.
    corner_posts = []
    for ns, y in (("S", -wall_y), ("N", wall_y)):
        for ew, x in (("W", -wall_x), ("E", wall_x)):
            post = _round(f"corner post {ns}{ew}", x, y, outer_sill_top, outer_plate_bottom, d(CORNER_POST_DIAMETER), "corner post")
            corner_posts.append(post)
            joints.append(_mortise_and_tenon(post, outer_sills[ew], TimberEnd.BOTTOM, d(120), d(50), d(70), d(80)))
            joints.append(_mortise_and_tenon(post, outer_plates[ns], TimberEnd.TOP, d(120), d(50), d(70), d(80)))

    # Outer wall planks: each wall's planks equal, as wide as plank_width allows, each overlapping
    # the next by its tongue, the end ones reaching GROOVE into the corner posts.
    plank_thickness = d(PLANK_THICKNESS)
    tongue = plank_thickness / 3
    groove = d(GROOVE)

    def plank_run(prefix: str, start: V3, end: V3, bottom: Numeric, top: Numeric, tag: str,
                  sill: Timber, plate: Timber, end_posts: Sequence[Timber]) -> List[Board]:
        """Return the planks standing from `start` to `end` (plan points, the run's ends), jointed."""
        along = safe_normalize_vector(end - start)
        span = safe_norm(end - start)
        count = int(-(-(span - tongue) // (k.length("plank_width") * s - tongue)))
        width = (span + (count - 1) * tongue) / count
        planks = []
        for i in range(count):
            center = start + along * (width / 2 + i * (width - tongue))
            plank = _plank(f"{prefix} {i + 1:02d}", center, along, bottom, top, width, plank_thickness, tag)
            planks.append(plank)
        # The sill's and the plate's grooves, cut plank by plank.
        for plank in planks:
            for grooved, leaving in ((sill, up), (plate, -up)):
                joints.append(_groove(grooved, [plank], leaving, groove))
        for a, b in zip(planks, planks[1:]):
            joints.append(cut_basic_tongue_and_groove_joint(a, b))
        for plank, post in zip((planks[0], planks[-1]), end_posts):
            joints.append(_groove(post, [plank], up, plank.length))
        return planks

    inset = post_radius - groove
    outer_planks: Dict[str, List[Board]] = {}
    plank_bottom, plank_top = outer_sill_top - groove, outer_plate_bottom + groove
    posts = {p.ticket.path[-2:]: p for p in corner_posts}
    for side, y in (("N", wall_y), ("S", -wall_y)):
        outer_planks[side] = plank_run(f"outer plank {side}", point(-wall_x + inset, y, 0), point(wall_x - inset, y, 0),
                                       plank_bottom, plank_top, "outer plank", outer_sills[side], outer_plates[side],
                                       (posts[f"{side}W"], posts[f"{side}E"]))
    for side, x in (("W", -wall_x), ("E", wall_x)):
        outer_planks[side] = plank_run(f"outer plank {side}", point(x, -wall_y + inset, 0), point(x, wall_y - inset, 0),
                                       plank_bottom, plank_top, "outer plank", outer_sills[side], outer_plates[side],
                                       (posts[f"S{side}"], posts[f"N{side}"]))

    # The aisle roof's pitch: its rafters' undersides pass SEAT below the outer plates' outer edges,
    # and their top faces reach AISLE_ROOF_AT_MASTS over the mast lines.
    aisle_rafter = size(AISLE_RAFTER)
    aisle_edge = wall_y + outer_plate[0] / 2
    aisle_pitch = _pitch(d(AISLE_ROOF_AT_MASTS) - (outer_plate_top - d(SEAT)), aisle_edge - mast_y[-1], aisle_rafter[1])
    clerestory_sill = size(CLERESTORY_SILL)

    def aisle_center_height(inward: Numeric) -> Numeric:
        """Height of an aisle rafter's centerline `inward` from the outer plate's outer edge."""
        return outer_plate_top - d(SEAT) + inward * tan(aisle_pitch) + aisle_rafter[1] / 2 / cos(aisle_pitch)

    clerestory_z = aisle_center_height(aisle_edge - mast_y[-1] - clerestory_sill[0] / 2)
    clerestory_top = clerestory_z + clerestory_sill[1] / 2

    # The masts. Rows run around the nave: N and S along it, west to east, W and E across it, south
    # to north. The corner masts belong to the N and S rows; the W and E rows hold only their two
    # middle masts, but list the corner masts at their ends.
    nave_plate = size(NAVE_PLATE)
    nave_plate_top = d(NAVE_PLATE_TOP)
    nave_plate_bottom = nave_plate_top - nave_plate[1]
    mast_foot = ground_top - d(MAST_NOTCH)
    girt = size(GIRT)
    lower_girt_z = d(LOWER_GIRT_TOP) - girt[1] / 2
    upper_girt_z = d(UPPER_GIRT_TOP) - girt[1] / 2
    masts: Dict[str, Timber] = {}
    corner_masts = []
    mast_sill_joints: List[Joint] = []
    for ns, y in (("S", mast_y[0]), ("N", mast_y[-1])):
        for ew, x in (("W", mast_x[0]), ("E", mast_x[-1])):
            mast = _round(f"mast {ns}{ew}", x, y, mast_foot, nave_plate_bottom, d(MAST_DIAMETER), "corner mast")
            masts[f"{ns}{ew}"] = mast
            corner_masts.append(mast)
            mast_sill_joints.append(_groove(mast, [ground_sills[ns], ground_sills[ew]], -up, d(MAST_NOTCH)))
    rows: Dict[str, List[Timber]] = {}
    floating = []
    for ns, y in (("S", mast_y[0]), ("N", mast_y[-1])):
        row = [masts[f"{ns}W"]]
        for i, x in enumerate(mast_x[1:-1]):
            if i == 1:
                mast = _round(f"mast {ns}3", x, y, d(LOWER_GIRT_TOP), nave_plate_bottom, d(MAST_DIAMETER), "floating mast")
                floating.append(mast)
            else:
                mast = _round(f"mast {ns}{i + 2}", x, y, mast_foot, nave_plate_bottom, d(MAST_DIAMETER), "mast")
                mast_sill_joints.append(_groove(mast, [ground_sills[ns]], -up, d(MAST_NOTCH)))
            masts[mast.ticket.path[5:]] = mast
            row.append(mast)
        row.append(masts[f"{ns}E"])
        rows[ns] = row
    for ew, x in (("W", mast_x[0]), ("E", mast_x[-1])):
        row = [masts[f"S{ew}"]]
        for i, y in enumerate(mast_y[1:-1]):
            mast = _round(f"mast {ew}{i + 2}", x, y, mast_foot, nave_plate_bottom, d(MAST_DIAMETER), "mast")
            mast_sill_joints.append(_groove(mast, [ground_sills[ew]], -up, d(MAST_NOTCH)))
            masts[mast.ticket.path[5:]] = mast
            row.append(mast)
        row.append(masts[f"N{ew}"])
        rows[ew] = row
    joints.extend(mast_sill_joints)

    # Nave wall plates on the masts, lapped at the corners, the end walls' plates on top.
    nave_plate_z = nave_plate_top - nave_plate[1] / 2
    nave_plates = {
        "N": _member("nave plate N", point(mast_x[0] - nave_plate[0] / 2, mast_y[-1], nave_plate_z),
                     point(mast_x[-1] + nave_plate[0] / 2, mast_y[-1], nave_plate_z), nave_plate, north, "nave plate"),
        "S": _member("nave plate S", point(mast_x[0] - nave_plate[0] / 2, mast_y[0], nave_plate_z),
                     point(mast_x[-1] + nave_plate[0] / 2, mast_y[0], nave_plate_z), nave_plate, north, "nave plate"),
        "W": _member("nave plate W", point(mast_x[0], mast_y[0] - nave_plate[0] / 2, nave_plate_z),
                     point(mast_x[0], mast_y[-1] + nave_plate[0] / 2, nave_plate_z), nave_plate, east, "nave plate"),
        "E": _member("nave plate E", point(mast_x[-1], mast_y[0] - nave_plate[0] / 2, nave_plate_z),
                     point(mast_x[-1], mast_y[-1] + nave_plate[0] / 2, nave_plate_z), nave_plate, east, "nave plate"),
    }
    corner_laps(nave_plates)
    for side in ("N", "S"):
        for mast in rows[side]:
            joints.append(_mortise_and_tenon(mast, nave_plates[side], TimberEnd.TOP, d(150), d(50), d(80), d(90)))
    for side in ("W", "E"):
        for mast in rows[side][1:-1]:
            joints.append(_mortise_and_tenon(mast, nave_plates[side], TimberEnd.TOP, d(150), d(50), d(80), d(90)))

    # The girts, sills, crosses and knee braces between the masts, row by row.
    cross_arm = size(CROSS_ARM)
    knee = size(KNEE)
    row_members: Dict[str, List[Timber]] = {side: [] for side in rows}
    lower_girts: Dict[str, List[Timber]] = {side: [] for side in rows}
    upper_girts: Dict[str, List[Timber]] = {side: [] for side in rows}
    clerestory_sills: Dict[str, List[Timber]] = {side: [] for side in rows}
    crosses: Dict[str, List[List[Timber]]] = {side: [] for side in rows}
    knees: Dict[str, List[List[Timber]]] = {side: [] for side in rows}
    inward = {"N": -north, "S": north, "W": east, "E": -east}
    clerestory_planks: Dict[str, List[Board]] = {}

    def plan(mast: Timber) -> V3:
        """The mast's centerline at ground level."""
        base = mast.get_bottom_position_global()
        return point(base[0], base[1], 0)

    def between(name: str, a: Timber, b: Timber, z: Numeric, section: V2, normal: V3, tag: str, peg: bool) -> Timber:
        """Return a horizontal member from mast `a` to mast `b` at height `z`, tenoned into both."""
        start = plan(a) + up * z
        end = plan(b) + up * z
        member = _member(name, start, end, section, normal, tag)
        for mast, end_ in ((a, TimberEnd.BOTTOM), (b, TimberEnd.TOP)):
            joints.append(_mortise_and_tenon(member, mast, end_, min(section[1] * scalar(3, 5), d(150)), d(40), d(80), d(85),
                                             peg=d(25) if peg else None))
        return member

    for side, row in rows.items():
        normal = inward[side]
        pegged = side in ("N", "S")
        grounded = [mast for mast in row if mast not in floating]
        for i, (a, b) in enumerate(zip(grounded, grounded[1:])):
            lower = between(f"lower girt {side}{i + 1}", a, b, lower_girt_z, girt, normal, "lower girt", pegged)
            lower_girts[side].append(lower)
            # A knee brace from each mast down from the girt, standing in for the carved arches.
            span = safe_norm(plan(b) - plan(a))
            along = safe_normalize_vector(plan(b) - plan(a))
            knee_reach = span * KNEE_REACH
            girt_bottom = lower_girt_z - girt[1] / 2
            pair = []
            for mast, toward, label in ((a, along, "a"), (b, -along, "b")):
                base = mast.get_bottom_position_global()
                foot = point(base[0], base[1], girt_bottom - knee_reach * KNEE_SLOPE)
                head = point(base[0], base[1], girt_bottom) + toward * knee_reach
                brace = _member(f"knee {side}{i + 1}{label}", foot, head, knee, normal, "knee brace")
                pair.append(brace)
                joints.append(_mortise_and_tenon(brace, mast, TimberEnd.BOTTOM, d(90), d(35), d(50), d(55), angled=True))
                joints.append(_mortise_and_tenon(brace, lower, TimberEnd.TOP, d(90), d(35), d(50), d(55), angled=True))
            knees[side].append(pair)
        for i, (a, b) in enumerate(zip(row, row[1:])):
            upper = between(f"upper girt {side}{i + 1}", a, b, upper_girt_z, girt, normal, "upper girt", pegged)
            upper_girts[side].append(upper)
            sill = between(f"clerestory sill {side}{i + 1}", a, b, clerestory_z, clerestory_sill, normal, "clerestory sill", False)
            clerestory_sills[side].append(sill)
            # The lower girt under this bay: the one whose span holds the bay's middle.
            middle = (plan(a) + plan(b)) / 2 + up * lower_girt_z
            lower = next(g for g in lower_girts[side]
                         if 0 < safe_dot_product(middle - g.get_bottom_position_global(), g.get_length_direction_global()) < g.length)
            # A St Andrew's cross from the lower girt's top to the upper girt's underside.
            along = safe_normalize_vector(plan(b) - plan(a))
            low_z = lower_girt_z + girt[1] / 2
            high_z = upper_girt_z - girt[1] / 2
            pa, pb = plan(a), plan(b)
            near_a = pa + along * d(CROSS_INSET)
            near_b = pb - along * d(CROSS_INSET)
            rising = _member(f"cross {side}{i + 1}a", near_a + up * low_z, near_b + up * high_z, cross_arm, normal, "cross arm")
            falling = _member(f"cross {side}{i + 1}b", near_b + up * low_z, near_a + up * high_z, cross_arm, normal, "cross arm")
            for arm in (rising, falling):
                joints.append(_mortise_and_tenon(arm, lower, TimberEnd.BOTTOM, d(100), d(30), d(50), d(55), angled=True))
                joints.append(_mortise_and_tenon(arm, upper, TimberEnd.TOP, d(100), d(30), d(50), d(55), angled=True))
            joints.append(_lap(rising, falling, normal))
            crosses[side].append([rising, falling])
            # Clerestory planks between the two masts, from the clerestory sill to the nave plate.
            clerestory_planks.setdefault(side, []).extend(plank_run(
                f"clerestory plank {side}{i + 1}",
                pa + along * (mast_radius - groove), pb - along * (mast_radius - groove),
                clerestory_top - groove, nave_plate_bottom + groove, "clerestory plank", sill, nave_plates[side],
                (a, b)))
        row_members[side] = [*row, *lower_girts[side], *upper_girts[side], *clerestory_sills[side],
                             *(arm for pair in crosses[side] for arm in pair), *(brace for pair in knees[side] for brace in pair)]
        if side in ("W", "E"):
            row_members[side] = [t for t in row_members[side] if t not in corner_masts]

    # Floating masts stand on the double bay's lower girt.
    for side in ("N", "S"):
        mast = rows[side][2]
        joints.append(_mortise_and_tenon(mast, lower_girts[side][1], TimberEnd.BOTTOM, d(150), d(50), d(80), d(90)))

    # Ties from each mast out to the outer wall plates, lapped onto the plates' inner halves.
    tie = size(TIE)
    ties = []
    tie_laps: Dict[str, Joint] = {}
    outward = {"N": north, "S": -north, "W": -east, "E": east}
    for side, row in rows.items():
        for mast in row:
            base = mast.get_bottom_position_global()
            if side in ("N", "S"):
                end = point(base[0], wall_y if side == "N" else -wall_y, outer_plate_top)
                width_dir = east
            else:
                end = point(wall_x if side == "E" else -wall_x, base[1], outer_plate_top)
                width_dir = north
            member = _member(f"tie {side} {mast.ticket.path[5:]}", point(base[0], base[1], outer_plate_top), end,
                             tie, width_dir, "tie")
            ties.append((member, side))
            joints.append(_mortise_and_tenon(member, mast, TimberEnd.BOTTOM, d(120), d(40), d(80), d(85), peg=d(25)))
            tie_laps[member.ticket.path] = _lap(outer_plates[side], member, up)
            joints.append(tie_laps[member.ticket.path])

    # The aisle roof: rafters from the outer plates up to the clerestory sills, between the masts,
    # and hips from the outer corners up to the corner masts.
    aisle_rafters = []
    aisle_housings: Dict[str, List[Joint]] = {}
    for side in ("N", "S", "W", "E"):
        out = outward[side]
        row = rows[side]
        for i, (a, b) in enumerate(zip(row, row[1:])):
            middle = (plan(a) + plan(b)) / 2
            # Plan position on the outer plate's outer edge, then up the roof to the mast line.
            if side in ("N", "S"):
                edge = point(middle[0], out[1] * aisle_edge, 0)
                run = aisle_edge - mast_y[-1]
                width_dir = east
            else:
                edge = point(out[0] * (wall_x + outer_plate[0] / 2), middle[1], 0)
                run = wall_x + outer_plate[0] / 2 - mast_x[-1]
                width_dir = north
            tail = edge + out * (d(AISLE_EAVE)) + up * (outer_plate_top - d(SEAT) - d(AISLE_EAVE) * tan(aisle_pitch)
                                                        + aisle_rafter[1] / 2 / cos(aisle_pitch))
            head = edge - out * run + up * aisle_center_height(run)
            rafter = _member(f"aisle rafter {side}{i + 1}", tail, head, aisle_rafter, width_dir, "aisle rafter")
            aisle_rafters.append(rafter)
            joints.append(_slanted_tenon(rafter, clerestory_sills[side][i], TimberEnd.TOP, create_v2(d(35), d(90)), d(70), d(75),
                                         clerestory_sill[0] / 2, True))
            joints.append(_housing(outer_plates[side], rafter, up))
            aisle_housings[rafter.ticket.path] = [joints[-1]]
    hips = []
    for ns, sy in (("S", -1), ("N", 1)):
        for ew, sx in (("W", -1), ("E", 1)):
            corner = point(sx * (wall_x + outer_plate[0] / 2), sy * aisle_edge, 0)
            mast = masts[f"{ns}{ew}"]
            base = mast.get_bottom_position_global()
            plan = point(base[0], base[1], 0) - corner
            run = safe_norm(plan)
            slope = (aisle_center_height(aisle_edge - mast_y[-1]) - aisle_center_height(0)) / run
            low = corner + up * aisle_center_height(0) - safe_normalize_vector(plan) * d(AISLE_EAVE) \
                - up * (d(AISLE_EAVE) * slope)
            high = point(base[0], base[1], aisle_center_height(aisle_edge - mast_y[-1]))
            hip = _member(f"hip {ns}{ew}", low, high, size(HIP), safe_normalize_vector(cross_product(up, plan)), "hip")
            hips.append(hip)
            joints.append(_slanted_tenon(hip, mast, TimberEnd.TOP, create_v2(d(40), d(110)), d(70), d(75),
                                         mast_radius, False))
            joints.append(_housing(outer_plates[ns], hip, up))
            joints.append(_housing(outer_plates[ew], hip, up))
            aisle_housings[hip.ticket.path] = joints[-2:]

    # The nave roof: a truss over each mast across the nave. The rafters' undersides pass SEAT below
    # the nave plates' outer edges, and their top faces meet at RIDGE.
    rafter = size(RAFTER)
    half_span = mast_y[-1] + nave_plate[0] / 2
    pitch = _pitch(d(RIDGE) - (nave_plate_top - d(SEAT)), half_span, rafter[1])
    roof = {}
    for side, sy in (("S", -1), ("N", 1)):
        normal = create_v3(0, sy * sin(pitch), cos(pitch))
        upslope = create_v3(0, -sy * cos(pitch), sin(pitch))
        roof[side] = (normal, upslope, point(0, sy * half_span, nave_plate_top - d(SEAT)))
    trusses = []
    truss_housings: List[List[Joint]] = []
    collars = []
    scissors = []
    rafter_pairs = []
    for t, x in enumerate(mast_x):
        pair = {}
        for side in ("S", "N"):
            normal, upslope, edge = roof[side]
            tail = edge + east * x + normal * (rafter[1] / 2) - upslope * (d(NAVE_EAVE) / cos(pitch))
            length = (half_span + d(NAVE_EAVE)) / cos(pitch) + rafter[1] * 2
            pair[side] = _member(f"rafter {side}{t + 1}", tail, tail + upslope * length, rafter, east, "rafter")
        joints.append(cut_plain_corner_lap_joint_on_plane_aligned_timbers(CornerJointTimberArrangement(
            pair["S"], pair["N"], TimberEnd.TOP, TimberEnd.TOP,
            front_face_on_timber1=pair["S"].get_closest_oriented_long_face_from_global_direction(east))))
        housings = []
        for side in ("S", "N"):
            seats = [nave_plates[side]] + ([nave_plates["W"]] if t == 0 else [nave_plates["E"]] if t == len(mast_x) - 1 else [])
            for seat in seats:
                joints.append(_housing(seat, pair[side], up))
                housings.append(joints[-1])

        def on_centerline(side: str, share: float) -> V3:
            """Return the point on `side`'s rafter centerline at `share` of the way from plate to ridge height."""
            normal, upslope, edge = roof[side]
            base = edge + east * x + normal * (rafter[1] / 2)
            z = nave_plate_top + (d(RIDGE) - nave_plate_top) * share
            return base + upslope * ((z - base[2]) / upslope[2])

        # Scissor braces: from the plate on one side, crossing, to the far rafter near the ridge.
        braces = {}
        for side, far in (("S", "N"), ("N", "S")):
            sy = -1 if side == "S" else 1
            foot = point(x, sy * (mast_y[-1] - d(40)), nave_plate_top)
            top = on_centerline(far, SCISSOR_REACH)
            direction = safe_normalize_vector(top - foot)
            start = foot - direction * (d(60) / direction[2])
            braces[side] = _member(f"scissor {side}{t + 1}", start, top, size(SCISSOR), east, "scissor brace")
            # Its foot sits in a housing in the plate, the end wall's plate over the corner masts.
            receiving = nave_plates["W"] if t == 0 else nave_plates["E"] if t == len(mast_x) - 1 else nave_plates[side]
            joints.append(_housing(receiving, braces[side], up))
            housings.append(joints[-1])
        # The collar, below where the scissors cross, between the rafters' centerlines.
        collar = _member(f"collar {t + 1}", on_centerline("S", COLLAR_RISE), on_centerline("N", COLLAR_RISE),
                         size(COLLAR), east, "collar")
        # Laps, layered from west to east: rafters, the south scissor, the north scissor, the collar.
        joints.append(_lap(pair["N"], braces["S"], east))
        joints.append(_lap(pair["S"], braces["N"], east))
        joints.append(_lap(braces["S"], braces["N"], east))
        for lower in (pair["S"], pair["N"], braces["S"], braces["N"]):
            joints.append(_lap(lower, collar, east))
        trusses.append([pair["S"], pair["N"], braces["S"], braces["N"], collar])
        truss_housings.append(housings)
        collars.append(collar)
        scissors.extend([braces["S"], braces["N"]])
        rafter_pairs.append(pair)

    # Two tie beams across the nave, lapped over the plates.
    tie_beam = size(TIE_BEAM)
    tie_beams = []
    for sx in (-1, 1):
        x = sx * d(NAVE_TIE_BEAM_X)
        beam = _member(f"tie beam {'W' if sx < 0 else 'E'}", point(x, -half_span, nave_plate_top),
                       point(x, half_span, nave_plate_top), tie_beam, east, "tie beam")
        tie_beams.append(beam)
        for side in ("N", "S"):
            joints.append(_lap(nave_plates[side], beam, up))

    built = Frame.from_joints(joints, name="Borgund stave church", kiwari=k)

    # The assembly plan, roof first, down to the ground sills.
    lift = d(1500)
    mast_frame = [t for side in rows for t in row_members[side]] + corner_masts
    mast_frame = list({id(t): t for t in mast_frame}.values())

    def bay(side: str, i: int) -> List[Timber]:
        """The upper bay `i` of `side`: its upper girt, clerestory sill and cross."""
        return [upper_girts[side][i], clerestory_sills[side][i], *crosses[side][i]]

    n_s_end_bays = []
    for side in ("N", "S"):
        for i, lower_i in ((0, 0), (3, 2)):
            n_s_end_bays.append(AssemblyUnit([*bay(side, i), lower_girts[side][lower_i], *knees[side][lower_i]]))
    w_e_end_bays = []
    w_e_middles = []
    for side in ("W", "E"):
        for i in (0, 2):
            w_e_end_bays.append(AssemblyUnit([*bay(side, i), lower_girts[side][i], *knees[side][i]]))
        w_e_middles.append([*bay(side, 1), lower_girts[side][1], *knees[side][1]])
    floating_units = []
    half_bays = []
    for side in ("N", "S"):
        floating_units.append(AssemblyUnit([rows[side][2], *bay(side, 1), *bay(side, 2)]))
        half_bays.extend([AssemblyUnit(bay(side, 1)), AssemblyUnit(bay(side, 2))])

    return built.with_assembly_beta([
        AssemblyStage("trusses", members=[
            AssemblyUnit(members, moves=[AssemblyMotion.slide_along(up, lift)], override=AssemblyOverride.PERSUADE,
                         joints=housings) for members, housings in zip(trusses, truss_housings)]),
        AssemblyStage("collars", members=collars, min_travel=d(400)),
        AssemblyStage("scissor braces", members=scissors, min_travel=d(300)),
        AssemblyStage("rafter pairs", members=[pair["N"] for pair in rafter_pairs], min_travel=d(300)),
        AssemblyStage("nave tie beams", members=tie_beams, min_travel=d(600)),
        AssemblyStage("aisle rafters and hips", members=[
            AssemblyUnit([member], moves=[AssemblyMotion.slide_along(-member.get_length_direction_global(), d(150)),
                                          AssemblyMotion.slide_along(up, d(800))],
                         override=AssemblyOverride.PERSUADE, joints=aisle_housings[member.ticket.path])
            for member in (*aisle_rafters, *hips)]),
        AssemblyStage("ties", members=[
            AssemblyUnit([member], moves=[AssemblyMotion.slide_along(outward[side], d(150)),
                                          AssemblyMotion.slide_along(up, d(600))],
                         override=AssemblyOverride.PERSUADE, joints=[tie_laps[member.ticket.path]])
            for member, side in ties]),
        AssemblyStage("nave plates", members=[AssemblyUnit(list(nave_plates.values()))], min_travel=lift),
        AssemblyStage("nave plate laps", members=[nave_plates["W"], nave_plates["E"]], min_travel=d(500)),
        AssemblyStage("clerestory planks", members=[p for side in clerestory_planks for p in clerestory_planks[side]],
                      moves=[AssemblyMotion.slide_along(up, d(1600))]),
        AssemblyStage("outer plates", members=[AssemblyUnit(list(outer_plates.values()))], min_travel=lift),
        AssemblyStage("outer plate laps", members=[outer_plates["W"], outer_plates["E"]], min_travel=d(500)),
        AssemblyStage("outer planks", members=[p for side in outer_planks for p in outer_planks[side]],
                      moves=[AssemblyMotion.slide_along(up, d(3400))]),
        AssemblyStage("corner posts", members=corner_posts, min_travel=d(600)),
        AssemblyStage("mast frame off the sills", members=[
            AssemblyUnit(mast_frame, moves=[AssemblyMotion.slide_along(up, d(300))])]),
        AssemblyStage("north and south mast rows", members=[AssemblyUnit(row_members["N"]), AssemblyUnit(row_members["S"])],
                      min_travel=d(1500)),
        AssemblyStage("corner masts", members=corner_masts, min_travel=d(800)),
        AssemblyStage("end bays", members=[*n_s_end_bays, *w_e_end_bays], min_travel=d(800)),
        AssemblyStage("inner masts", members=[rows["N"][1], rows["N"][3], rows["S"][1], rows["S"][3],
                                              rows["W"][1], rows["W"][2], rows["E"][1], rows["E"][2]], min_travel=d(800)),
        AssemblyStage("floating masts", members=floating_units, min_travel=d(800)),
        AssemblyStage("bays off the floating masts", members=half_bays, min_travel=d(800)),
        AssemblyStage("upper girts", members=[g for side in upper_girts for g in upper_girts[side]], min_travel=d(400)),
        AssemblyStage("crosses", members=[AssemblyUnit(pair) for side in crosses for pair in crosses[side]], min_travel=d(400)),
        AssemblyStage("cross laps", members=[pair[1] for side in crosses for pair in crosses[side]], min_travel=d(300)),
        AssemblyStage("knee braces", members=[b for side in knees for pair in knees[side] for b in pair], min_travel=d(400)),
        AssemblyStage("outer sills", members=[AssemblyUnit(list(outer_sills.values()))], min_travel=d(800)),
        AssemblyStage("outer sill laps", members=[outer_sills["W"], outer_sills["E"]], min_travel=d(500)),
        AssemblyStage("ground sills", members=[ground_sills["W"], ground_sills["E"]], min_travel=d(500)),
    ])
