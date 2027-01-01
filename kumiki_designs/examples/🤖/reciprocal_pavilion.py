# 🤖🤖🤖🤖🤖🤖
# Last checked on kumiki 0.9.23
"""Purpose
-------
Build an eight-sided pavilion on a reciprocal frame, with a rafter roof standing on top of it.

Concepts demonstrated — overview
--------------------------------
Structure; non-square construction; reciprocal roof; octagonal posts; stacked tenons; nuki ring;
angled braces; rafters into a round boss.

Concepts demonstrated — details
-------------------------------
Eight beams each pass over a post and rest on the next beam, around an opening half the diameter of
the building. The beams' pitch is not chosen: it follows from the opening's side and how deep each
beam is housed in the one under it. Top plates alternate low and high and cross over every post,
where one stepped tenon goes through the low plate into the high one. Upper posts stand on the
beams, held in a ring by nuki with wedged half dovetail ends. Rafters sit on the beams over the
lower posts and on the upper posts, and tenon into a round boss at the peak.

Recipe notes
------------
The posts are octagons with flats square to both plates, so the braces and nuki meet them square.
Each joint on a post is cut in a copy of the post turned to face the other timber. The upper posts
stand just past where their beam crosses the next one, which puts every rafter straight above a
lower post. Sizes are not engineered. The ground is at z = 0.
"""

__title__ = {"en": "Reciprocal pavilion", "ja": "相持ち屋根の八角堂"}

from kumiki import *


PAVILION = kiwari(
    diameter=kiwari.length(feet(16), minimum=feet(14), maximum=feet(20),
                           about="Across the octagon, from post center to post center"),
    post_height=kiwari.length(feet(7), minimum=feet(5), maximum=feet(10),
                              about="Ground to the underside of the low top plates"),
    rafter_pitch=kiwari.ratio((10, 12), parts=("rise", "run")),
    eave=kiwari.length(inches(20), minimum=inches(10), maximum=inches(30),
                       about="How far the rafters run past the posts' centers"),
)

SIDES = 8
STEP = 2 * pi / SIDES
# The reciprocal opening's diameter, corner to corner, over the building's.
OPENING_RATIO = scalar(1, 2)

UP = create_v3(0, 0, 1)

# (horizontal, vertical) for everything that spans.
post_size = create_v2(inches(8), inches(8))          # across the flats
plate_size = create_v2(inches(6), inches(6))
brace_size = create_v2(inches(3), inches(4))
beam_size = create_v2(inches(6), inches(8))
upper_post_size = create_v2(inches(6), inches(6))    # across the flats
nuki_size = create_v2(inches(7, 4), inches(7, 2))
rafter_size = create_v2(inches(4), inches(8))
boss_diameter = inches(12)

plate_tail = inches(14)            # past the post's center
plate_housing = inches(3, 2)       # the high plate into the low one
longest_brace_reach = inches(28)   # from the post's face, and from the plate's underside

beam_on_plate = inches(3, 2)       # depth of the beam's notch over the plate
beam_housing = inches(3, 2)        # each beam into the one under it
beam_foot = inches(3)              # past the post's center
beam_tail = inches(9)              # past the upper post's center

rafter_seat_in_beam = inches(5, 4)
rafter_birdsmouth = inches(1)      # over the post's center; it deepens toward the eave

# Both plates' tenons are one stepped tenon; its tip is this far into the high plate.
low_tenon = create_v2(inches(7, 2), inches(5, 2))    # (along the plate, across it)
high_tenon = create_v2(inches(2), inches(5, 4))
high_tenon_length = inches(7, 2)

brace_peg = SimplePegParameters(
    shape=PegShape.ROUND, peg_positions=[(inches(3, 2), scalar(0))], size=inches(3, 4),
    depth=inches(5), stickout_length=inches(3, 2), tenon_hole_offset=inches(1, 16))


def _heading(angle: Numeric) -> V3:
    """Return the level unit vector at `angle`, counter-clockwise from +x."""
    return create_v3(cos(angle), sin(angle), 0)


def _post(name: str, tag: str, foot: V3, length: Numeric, size: V2, facing: V3) -> Timber:
    """Return a square plumb post with one face toward `facing` (level unit vector)."""
    return create_timber(bottom_position=foot, length=length, size=size, length_direction=UP,
                         width_direction=facing, ticket=TimberTicket(path=name, tags=("post", tag)))


def _spanning(name: str, tag: str, start: V3, along: V3, length: Numeric, size: V2) -> Timber:
    """Return a timber from `start` along `along` (unit), its `size` (horizontal, vertical)."""
    level = safe_normalize_vector(cross_product(UP, along))
    return create_timber(bottom_position=start, length=length, size=size, length_direction=along,
                         width_direction=level, ticket=TimberTicket(path=name, tags=(tag,)))


def _face_toward(timber: Timber, direction: V3) -> TimberLongFace:
    return timber.get_closest_oriented_long_face_from_global_direction(direction)


def _single_cut(timber: TimberLike, name: str, waste_global: CutCSG) -> Joint:
    """Return a joint of one timber that takes `waste_global` away from it."""
    cutting = Cutting(timber=timber, negative_csg=adopt_csg(None, timber.transform, waste_global),
                      label=CutCSGLabel(name))
    return Joint(cuttings={timber.ticket.path: cutting}, ticket=JointTicket(joint_type=name))


def _beyond(normal: V3, distance: Numeric, label: str) -> HalfSpace:
    """Return everything past the plane `distance` from the origin along `normal` (unit)."""
    return HalfSpace(normal=normal, offset=distance, label=CutCSGLabel(label))


def _cut_octagon_custom_joint(post: Timber) -> Joint:
    """Chamfer a square post's four corners to a regular octagon."""
    right, front = post.get_width_direction_global(), post.get_height_direction_global()
    center = post.get_bottom_position_global()
    corners: List[CutCSG] = []
    for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        normal = safe_normalize_vector(right * a + front * b)
        corners.append(_beyond(normal, safe_dot_product(normal, center) + post.size[0] / 2, "chamfer"))
    return _single_cut(post, "octagon", SolidUnion(corners))


def _turned(post: TimberLike, facing: V3) -> TimberLike:
    """Return a stand-in for `post`, turned about its centerline to face `facing`."""
    return replace(post, transform=Transform(
        position=post.get_bottom_position_global(),
        orientation=Orientation.from_z_and_x(post.get_length_direction_global(), facing)))


def _restored(joint: Joint, stand_in: TimberLike, post: TimberLike) -> Joint:
    """Move the cuts made in a `_turned` stand-in back onto the post itself."""
    path = post.ticket.path
    cutting = joint.cuttings[path]
    assert cutting.timber is stand_in and cutting.negative_csg is not None
    restored = replace(cutting, timber=post, negative_csg=adopt_csg(
        stand_in.transform, post.transform, cutting.negative_csg))
    return replace(joint, cuttings={**joint.cuttings, path: restored})


def _cut_tenon_on_post(post: Timber, end: TimberEnd, receiving: Timber, along: V3, tenon: V2,
                       length: Numeric, mortise_depth: Optional[Numeric]) -> Joint:
    """Tenon a post's end into a timber running along `along`; `tenon` is (along it, across it)."""
    stand_in = _turned(post, along)
    return _restored(cut_mortise_and_tenon_joint_on_plane_aligned_timbers(
        ButtJointTimberArrangement(stand_in, receiving, end),
        tenon_width_relative_to_joint=tenon[0], tenon_height_relative_to_joint=tenon[1],
        tenon_length=length, mortise_depth=mortise_depth), stand_in, post)


def _brace(name: str, post: Timber, plate: Timber, toward: V3, reach: Numeric) -> Tuple[Timber, List[Joint]]:
    """Return a 45-degree brace from a post up to the plate that leaves it along `toward`, and its joints."""
    underside = plate.get_bottom_position_global()[2] - plate_size[1] / 2
    along = safe_normalize_vector(toward + UP)
    center = post.get_bottom_position_global()
    on_post = create_v3(center[0], center[1], underside - reach) + toward * (post_size[0] / 2)
    brace = _spanning(name, "brace", on_post, along, reach * sqrt(2), brace_size)
    stand_in = _turned(post, toward)
    peg_face = _face_toward(brace, create_v3(center[0], center[1], 0))    # pegged from outside

    def tenon(receiving: TimberLike, end: TimberEnd) -> Joint:
        return cut_mortise_and_tenon_joint_on_plane_aligned_timbers(
            ButtJointTimberArrangement(brace, receiving, end, front_face_on_butt_timber=peg_face),
            tenon_width_relative_to_joint=inches(3), tenon_height_relative_to_joint=inches(5, 4),
            tenon_length=inches(6), mortise_depth=inches(3), peg_parameters=brace_peg,
            bore_mortise_perpendicular_to_face=True)

    return brace, [_restored(tenon(stand_in, TimberEnd.BOTTOM), stand_in, post), tenon(plate, TimberEnd.TOP)]


def _cut_rafter_seat_custom_joint(rafter: Timber, beam: Timber, seat_height: Numeric,
                                  outward: V3, foot_distance: Numeric) -> Joint:
    """Seat a rafter level on a beam's foot: a trench in the beam, a birdsmouth over its plumb end.

    The birdsmouth's heel stands on the beam's end, `foot_distance` out from the building's center.
    """
    above = _beyond(UP, seat_height, "seat")
    below = _beyond(-UP, -seat_height, "seat")
    past_foot = _beyond(outward, foot_distance, "heel")

    def body(timber: Timber) -> RectangularPrism:
        return RectangularPrism(size=timber.size, transform=timber.transform,
                                start_distance=None, end_distance=None)

    trench = _single_cut(beam, "rafter_seat", Difference(body(rafter), [below]))
    birdsmouth = _single_cut(rafter, "rafter_seat", Difference(body(beam), [above, past_foot]))
    lift = AssemblyFreedom.translation(UP, freed_after=beam_size[1])
    drop = AssemblyFreedom.translation(-UP, freed_after=beam_size[1])
    return Joint(
        cuttings={beam.ticket.path: replace(trench.cuttings[beam.ticket.path], assembly_freedom=drop),
                  rafter.ticket.path: replace(birdsmouth.cuttings[rafter.ticket.path], assembly_freedom=lift)},
        ticket=JointTicket(joint_type="rafter_seat"))


@frame
def reciprocal_pavilion(k: Optional[Kiwari] = None) -> Frame:
    """Build the pavilion centered on the origin, with a side facing each way."""
    k = PAVILION.resolve(k)
    radius = k.length("diameter") / 2
    post_height = k.length("post_height")
    rafter_slope = k.ratio("rafter_pitch")

    angles = [STEP * i + STEP / 2 for i in range(SIDES)]
    outward = [_heading(angle) for angle in angles]
    corners = [direction * radius for direction in outward]
    footprint = Footprint(corners=tuple(create_v2(corner[0], corner[1]) for corner in corners))
    # Plate i, like side i of the footprint, runs from post i to post i + 1.
    sides = [safe_normalize_vector(corners[(i + 1) % SIDES] - corners[i]) for i in range(SIDES)]
    side_length = 2 * radius * sin(STEP / 2)

    # -- Lower posts and top plates -------------------------------------------------------------
    posts = [_post(f"Post {i + 1}", "lower post", corners[i],
                   post_height + plate_size[1] - plate_housing + high_tenon_length, post_size, sides[i])
             for i in range(SIDES)]

    low_center = post_height + plate_size[1] / 2
    rise = plate_size[1] - plate_housing
    plates = [_spanning(f"{'Low' if i % 2 == 0 else 'High'} Plate {i + 1}", "top plate",
                        corners[i] - sides[i] * plate_tail + UP * (low_center + (rise if i % 2 else 0)),
                        sides[i], side_length + 2 * plate_tail, plate_size)
              for i in range(SIDES)]
    plates_top = low_center + rise + plate_size[1] / 2

    joints = [_cut_octagon_custom_joint(post) for post in posts]
    # Short of the middle of the side, where the next post's brace comes up.
    brace_reach = min(longest_brace_reach, (side_length - post_size[0]) / 2 - inches(9, 2))
    braces = []
    for i, post in enumerate(posts):
        before = (i - 1) % SIDES
        low, high = (i, before) if i % 2 == 0 else (before, i)
        # One stepped tenon: through the low plate, then narrower into the high one.
        joints += [
            _cut_tenon_on_post(post, TimberEnd.TOP, plates[low], sides[low], low_tenon,
                               rise + high_tenon_length, None),
            _cut_tenon_on_post(post, TimberEnd.TOP, plates[high], sides[high], high_tenon,
                               high_tenon_length, high_tenon_length),
            cut_plain_cross_lap_house_joint(CrossJointTimberArrangement(
                plates[low], plates[high], front_face_on_timber1=_face_toward(plates[low], UP))),
        ]
        for hand, plate, toward in (("Left", plates[before], -sides[before]), ("Right", plates[i], sides[i])):
            brace, brace_joints = _brace(f"Brace {i + 1} {hand}", post, plate, toward, brace_reach)
            braces.append(brace)
            joints += brace_joints

    # -- The reciprocal beams -------------------------------------------------------------------
    # In plan each beam lies along one side of the opening, `apothem` from the center, and runs out
    # to its post. Distances along it are level, from where it passes closest to the center.
    opening_radius = radius * OPENING_RATIO
    apothem = opening_radius * cos(STEP / 2)
    half_side = opening_radius * sin(STEP / 2)
    to_post = sqrt(radius * radius - apothem * apothem)
    # Over one side of the opening a beam climbs from under its neighbor to on top of the next.
    climb = (beam_size[1] - beam_housing) / (2 * half_side)    # the tilt's sine
    beam_slope = climb / sqrt(1 - climb * climb)
    beam_tilt = atan(beam_slope)
    beam_center_at_post = plates_top - beam_on_plate + beam_size[1] / (2 * cos(beam_tilt))
    beam_top_at_post = beam_center_at_post + beam_size[1] / (2 * cos(beam_tilt))

    # The upper post on beam i stands a quarter turn on from post i, straight in from post i + 2.
    quarter = SIDES // 4
    to_upper_post = apothem * tan(pi / 2 - acos(apothem / radius))
    upper_radius = sqrt(apothem * apothem + to_upper_post * to_upper_post)
    assert to_upper_post > half_side, "the upper posts must stand past the beams' crossings"

    beams, beam_plans = [], []
    for i in range(SIDES):
        upper_post_at = outward[(i + quarter) % SIDES] * upper_radius
        plan = safe_normalize_vector(upper_post_at - corners[i])
        beam_plans.append(plan)
        along = plan * cos(beam_tilt) + UP * sin(beam_tilt)
        start = inches(12)     # level, past the post; the foot is trimmed plumb below
        length = (start + to_post + to_upper_post + beam_tail) / cos(beam_tilt)
        beams.append(_spanning(f"Reciprocal Beam {i + 1}", "reciprocal beam",
                               corners[i] + UP * beam_center_at_post - along * (start / cos(beam_tilt)),
                               along, length, beam_size))
    for i, beam in enumerate(beams):
        high = plates[i if i % 2 else (i - 1) % SIDES]
        joints += [
            # Notched over the plate, so the beam cannot slide outward.
            cut_plain_cross_lap_joint(CrossJointTimberArrangement(
                high, beam, front_face_on_timber1=_face_toward(high, UP)), cut_ratio=scalar(0)),
            cut_plain_cross_lap_house_joint(CrossJointTimberArrangement(
                beams[(i + 1) % SIDES], beam, front_face_on_timber1=_face_toward(beams[(i + 1) % SIDES], UP))),
            _single_cut(beam, "plumb_foot", _beyond(outward[i], radius + beam_foot, "plumb_foot")),
            # Nothing of the foot hangs past the plate, where it would split off.
            _single_cut(beam, "open_notch", Difference(
                _beyond(safe_normalize_vector(cross_product(high.get_length_direction_global(), UP)),
                        radius * cos(STEP / 2), "open_notch"),
                [_beyond(UP, plates_top, "plate_top")])),
        ]

    # -- Rafters and the boss -------------------------------------------------------------------
    rafter_tilt = atan(rafter_slope)
    rafter_half_plumb = rafter_size[1] / (2 * cos(rafter_tilt))
    seat_height = beam_top_at_post - rafter_seat_in_beam
    rafter_center_at_post = seat_height - rafter_birdsmouth + rafter_half_plumb

    # The plates' outer corner under a rafter's edge.
    plate_reach = plate_size[0] / (2 * cos(STEP / 2)) + rafter_size[0] / 2 * tan(STEP / 2)
    if seat_height - rafter_birdsmouth - plate_reach * rafter_slope < plates_top:
        raise ValueError("The rafters are too steep to clear the top plates")

    def rafter_center(distance: Numeric) -> Numeric:
        """Return the height of a rafter's centerline `distance` out from the building's center."""
        return rafter_center_at_post + (radius - distance) * rafter_slope

    rafters = []
    for i in range(SIDES):
        along = -outward[i] * cos(rafter_tilt) + UP * sin(rafter_tilt)
        start = radius + k.length("eave") + rafter_size[1]    # trimmed plumb at the eave
        rafters.append(_spanning(f"Rafter {i + 1}", "rafter", outward[i] * start + UP * rafter_center(start),
                                 along, start / cos(rafter_tilt), rafter_size))

    boss_radius = boss_diameter / 2
    boss_length = 2 * rafter_half_plumb + inches(9)
    boss = RoundTimber(
        length=boss_length, size=create_v2(boss_diameter, boss_diameter), diameter=boss_diameter,
        transform=Transform(position=UP * (rafter_center(boss_radius) - boss_length / 2 + inches(1)),
                            orientation=Orientation.identity()),
        ticket=TimberTicket(path="Boss", tags=("boss",)))
    # The rafters' shoulders are flat: let in until their corners meet the round.
    boss_flat = boss_radius - sqrt(boss_radius * boss_radius - rafter_size[0] * rafter_size[0] / 4)

    # -- Upper posts and their ring -------------------------------------------------------------
    upper_posts = []
    for i in range(SIDES):
        beam = beams[(i - quarter) % SIDES]
        foot = beam_top_at_post + (to_post + to_upper_post) * beam_slope
        head = rafter_center(upper_radius) - rafter_half_plumb
        # The nuki leave along the building's sides.
        upper_posts.append(_post(f"Upper Post {i + 1}", "upper post", outward[i] * upper_radius + UP * foot,
                                 head - foot, upper_post_size, sides[i]))
    nuki = []
    nuki_gap = inches(3, 2)
    wedge_room = nuki_size[1] / 5
    # Centered in the plumb length the posts keep between their sloped shoulders.
    lowest = foot + beam_slope * upper_post_size[0] / 2
    highest = head - rafter_slope * upper_post_size[0] / 2
    margin = (highest - lowest - 2 * nuki_size[1] - nuki_gap - wedge_room) / 2
    if margin < inches(1):
        raise ValueError("The upper posts are too short for two nuki: steepen the rafters or widen the building")
    middle = lowest + margin + nuki_size[1] + nuki_gap / 2
    for i in range(SIDES):
        # Alternately low and high, so the two that enter a post pass each other.
        center = middle + (1 if i % 2 else -1) * (nuki_size[1] + nuki_gap) / 2
        start, end = upper_posts[i], upper_posts[(i + 1) % SIDES]
        nuki.append(join_timbers(start, end, location_on_timber1=center - foot, location_on_timber2=center - foot,
                                 stickout=Stickout.nostickout(), size=nuki_size,
                                 orientation_width_vector=cross_product(UP, sides[i]),
                                 ticket=TimberTicket(path=f"Nuki {i + 1}", tags=("nuki",))))

    for i, (upper_post, rafter) in enumerate(zip(upper_posts, rafters)):
        beam = beams[(i - quarter) % SIDES]
        joints += [
            _cut_octagon_custom_joint(upper_post),
            _cut_tenon_on_post(upper_post, TimberEnd.BOTTOM, beam, beam_plans[(i - quarter) % SIDES],
                               create_v2(inches(7, 2), inches(7, 4)), inches(7, 2), inches(7, 2)),
            _cut_tenon_on_post(upper_post, TimberEnd.TOP, rafter, outward[i],
                               create_v2(inches(3), inches(5, 4)), inches(7, 2), inches(7, 2)),
            _cut_rafter_seat_custom_joint(rafter, beams[i], seat_height, outward[i], radius + beam_foot),
            _single_cut(rafter, "plumb_eave", _beyond(outward[i], radius + k.length("eave"), "plumb_eave")),
        ]
        boss_stand_in = _turned(boss, outward[i])
        joints.append(_restored(cut_mortise_and_tenon_joint_on_plane_aligned_timbers(
            ButtJointTimberArrangement(rafter, boss_stand_in, TimberEnd.TOP),
            tenon_width_relative_to_joint=inches(4), tenon_height_relative_to_joint=inches(5, 4),
            tenon_length=inches(8), mortise_depth=inches(3), mortise_shoulder_inset=boss_flat,
            bore_mortise_perpendicular_to_face=True), boss_stand_in, boss))
        for rail, end, toward in ((nuki[i], TimberEnd.BOTTOM, sides[i]),
                                  (nuki[i - 1], TimberEnd.TOP, -sides[i - 1])):
            stand_in = _turned(upper_post, toward)
            joints.append(_restored(cut_basic_nuki_end_joint_on_face_aligned_timbers(
                ButtJointTimberArrangement(rail, stand_in, end, top_face_on_butt_timber=_face_toward(rail, UP))),
                stand_in, upper_post))

    built = Frame.from_joints(joints, name="Reciprocal pavilion", kiwari=k)
    built = replace(built, footprints=[footprint])

    # Opposite sides are parallel, so the ring parts into halves along two opposite nuki. A nuki's end
    # rises as it leaves its post, so both go with the same half.
    first_half = [*upper_posts[:4], *nuki[:4], nuki[7]]
    second_half = [*upper_posts[4:], *nuki[4:7]]
    return built.with_assembly_beta([
        AssemblyStage("rafters and boss", members=AssemblyUnit([*rafters, boss]), min_travel=feet(6)),
        AssemblyStage("rafters off the boss", members=rafters, min_travel=feet(2)),
        AssemblyStage("upper ring", members=AssemblyUnit([*upper_posts, *nuki]), min_travel=feet(3)),
        AssemblyStage("halves of the upper ring", members=[AssemblyUnit(first_half), AssemblyUnit(second_half)],
                      min_travel=feet(1)),
        AssemblyStage("end posts of each half", min_travel=feet(1), members=[
            AssemblyUnit([upper_posts[0], nuki[7]]), AssemblyUnit([upper_posts[3], nuki[3]]),
            upper_posts[4], upper_posts[7]]),
        AssemblyStage("middle posts of each half", min_travel=feet(1), members=[
            AssemblyUnit([upper_posts[1], nuki[0]]), AssemblyUnit([upper_posts[5], nuki[4]])]),
        AssemblyStage("nuki", members=nuki, min_travel=feet(1)),
        AssemblyStage("reciprocal beams", members=AssemblyUnit(beams), min_travel=feet(2)),
        # Each beam is under one neighbor and over the other, so none can leave first. They are
        # raised and lowered together on a prop, which the joints' slides cannot describe.
        AssemblyStage("beams off each other", members=[
            AssemblyUnit(beam, moves=[AssemblyMotion.slide_along(direction, feet(3))],
                         override=AssemblyOverride.UNCHECKED)
            for beam, direction in zip(beams, outward)]),
        AssemblyStage("high plates", members=plates[1::2], min_travel=feet(2)),
        AssemblyStage("low plates", members=plates[0::2], min_travel=feet(1)),
        AssemblyStage("braces", members=braces, min_travel=feet(1)),
    ])
