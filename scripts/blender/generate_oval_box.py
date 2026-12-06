"""Generate the Oval Box Arena exterior model.

Reconstruction of the sports arena at Chandapura from the seven supplied
photographs and the published turf dimensions (140 x 108 ft, 40 ft enclosure).
It is not a measured survey and is published with accuracy="approximate".

Run headless:
    blender --background --factory-startup --python scripts/blender/generate_oval_box.py

Coordinates: x is the long axis (east-west), y is the short axis (north-south),
z is height. Units are metres.
"""

import math
from pathlib import Path

import bpy
from mathutils import Euler, Vector

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "assets" / "3d" / "oval-box"

FT = 0.3048
TURF_LENGTH = 140 * FT
TURF_WIDTH = 108 * FT
FENCE_HEIGHT = 40 * FT
FENCE_MARGIN = 0.6

HALF_L = TURF_LENGTH / 2
HALF_W = TURF_WIDTH / 2
FENCE_L = TURF_LENGTH + FENCE_MARGIN * 2
FENCE_W = TURF_WIDTH + FENCE_MARGIN * 2

# Flat clay palette, close to the photographs. No textures.
PALETTE = {
    "ground": (0.57, 0.52, 0.43),
    "apron": (0.66, 0.64, 0.59),
    "grass_dark": (0.10, 0.30, 0.10),
    "grass_mid": (0.13, 0.36, 0.12),
    "grass_light": (0.19, 0.45, 0.15),
    "line": (0.93, 0.93, 0.90),
    "pitch": (0.47, 0.46, 0.27),
    "net": (0.05, 0.28, 0.10),
    "post": (0.06, 0.20, 0.09),
    "yellow": (0.88, 0.68, 0.10),
    "board_red": (0.58, 0.07, 0.08),
    "board_blue": (0.05, 0.17, 0.42),
    "board_white": (0.88, 0.87, 0.82),
    "pickle_blue": (0.09, 0.28, 0.52),
    "pickle_teal": (0.11, 0.38, 0.38),
    "basket_teal": (0.08, 0.38, 0.40),
    "basket_blue": (0.08, 0.20, 0.45),
    "fence_dark": (0.10, 0.12, 0.11),
    "metal": (0.28, 0.30, 0.29),
    "container": (0.55, 0.56, 0.53),
    "roof": (0.52, 0.17, 0.12),
    "trunk": (0.35, 0.26, 0.15),
    "frond": (0.13, 0.34, 0.12),
    "frond_light": (0.20, 0.43, 0.16),
    "warehouse": (0.63, 0.63, 0.58),
}

EMISSIVE = {
    "lamp": ((1.0, 0.96, 0.86), 6.0),
}


# ---------------------------------------------------------------------------
# Scene helpers
# ---------------------------------------------------------------------------
def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "METERS"
    scene.unit_settings.scale_length = 1.0


def collection(name: str, parent: bpy.types.Collection | None = None) -> bpy.types.Collection:
    coll = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(coll)
    return coll


def clay_material(name: str, rgb: tuple[float, float, float], roughness: float = 0.92):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.2
    elif "Specular" in bsdf.inputs:
        bsdf.inputs["Specular"].default_value = 0.2
    mat.diffuse_color = (*rgb, 1.0)
    return mat


def glow_material(name: str, rgb: tuple[float, float, float], strength: float):
    mat = clay_material(name, rgb, roughness=0.35)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Emission Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def net_material(name: str, rgb: tuple[float, float, float], alpha: float = 0.3):
    mat = clay_material(name, rgb, roughness=0.75)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Alpha"].default_value = alpha
    try:
        mat.blend_method = "BLEND"
    except AttributeError:
        pass
    try:
        mat.surface_render_method = "DITHERED"
    except AttributeError:
        pass
    mat.use_backface_culling = False
    mat.diffuse_color = (*rgb, alpha)
    return mat


CUBE_FACES = [
    (0, 2, 3, 1),
    (4, 5, 7, 6),
    (0, 1, 5, 4),
    (1, 3, 7, 5),
    (2, 6, 7, 3),
    (0, 4, 6, 2),
]


def compose_boxes(
    name: str,
    parts: list[tuple[tuple[float, float, float], tuple[float, float, float]]],
    material: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    verts: list[tuple[float, float, float]] = []
    faces: list[tuple[int, int, int, int]] = []

    for centre, size in parts:
        base = len(verts)
        cx, cy, cz = centre
        sx, sy, sz = size
        for dz in (-0.5, 0.5):
            for dy in (-0.5, 0.5):
                for dx in (-0.5, 0.5):
                    verts.append((cx + dx * sx, cy + dy * sy, cz + dz * sz))
        faces.extend(tuple(base + i for i in face) for face in CUBE_FACES)

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate(verbose=False)
    mesh.update()
    mesh.materials.append(material)

    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    return obj


def box(centre, size):
    return (centre, size)


def move_to(obj: bpy.types.Object, coll: bpy.types.Collection) -> None:
    for current in list(obj.users_collection):
        current.objects.unlink(obj)
    coll.objects.link(obj)


def add_cylinder(
    name: str,
    radius: float,
    depth: float,
    location: tuple[float, float, float],
    material: bpy.types.Material,
    coll: bpy.types.Collection,
    vertices: int = 16,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=radius, depth=depth, location=location
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(material)
    move_to(obj, coll)
    return obj


def add_cone(
    name: str,
    radius1: float,
    radius2: float,
    depth: float,
    location: tuple[float, float, float],
    material: bpy.types.Material,
    coll: bpy.types.Collection,
    vertices: int = 10,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cone_add(
        vertices=vertices,
        radius1=radius1,
        radius2=radius2,
        depth=depth,
        location=location,
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(material)
    move_to(obj, coll)
    return obj


def add_cube(
    name: str,
    location: tuple[float, float, float],
    size: tuple[float, float, float],
    rotation: tuple[float, float, float],
    material: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1, location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    move_to(obj, coll)
    return obj


# ---------------------------------------------------------------------------
# Outline helpers
# ---------------------------------------------------------------------------
def stadium_outline(length: float, width: float, segments: int = 28):
    """Closed stadium outline, counter-clockwise, long axis on x."""
    radius = width / 2
    straight = length / 2 - radius
    points = []
    for index in range(segments + 1):
        angle = -math.pi / 2 + math.pi * index / segments
        points.append((straight + radius * math.cos(angle), radius * math.sin(angle)))
    for index in range(segments + 1):
        angle = math.pi / 2 + math.pi * index / segments
        points.append((-straight + radius * math.cos(angle), radius * math.sin(angle)))
    return points


def resample_closed(points, spacing: float):
    total = 0.0
    segments = []
    for index, start in enumerate(points):
        end = points[(index + 1) % len(points)]
        length = math.dist(start, end)
        segments.append((start, end, length))
        total += length

    count = max(8, round(total / spacing))
    step = total / count
    result = []
    target = 0.0
    walked = 0.0
    for start, end, length in segments:
        while target <= walked + length + 1e-9 and len(result) < count:
            t = 0.0 if length < 1e-9 else (target - walked) / length
            t = min(1.0, max(0.0, t))
            result.append(
                (
                    start[0] + (end[0] - start[0]) * t,
                    start[1] + (end[1] - start[1]) * t,
                )
            )
            target += step
        walked += length
    return result


def ring_wall(
    name: str,
    points,
    z0: float,
    z1: float,
    material: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    verts = []
    faces = []
    count = len(points)
    for x, y in points:
        verts.append((x, y, z0))
        verts.append((x, y, z1))
    for index in range(count):
        nxt = (index + 1) % count
        a, b = index * 2, index * 2 + 1
        c, d = nxt * 2 + 1, nxt * 2
        faces.append((a, d, c, b))

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate(verbose=False)
    mesh.update()
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    return obj


def stadium_prism(
    name: str,
    length: float,
    width: float,
    z0: float,
    z1: float,
    material: bpy.types.Material,
    coll: bpy.types.Collection,
    segments: int = 44,
) -> bpy.types.Object:
    points = stadium_outline(length, width, segments)
    count = len(points)
    verts = [(x, y, z0) for x, y in points] + [(x, y, z1) for x, y in points]
    faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
    for index in range(count):
        nxt = (index + 1) % count
        faces.append((index, nxt, nxt + count, index + count))

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate(verbose=False)
    mesh.update()
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    return obj


def rectangle_outline(x0: float, x1: float, y0: float, y1: float):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def striped_turf_top(
    name: str,
    length: float,
    width: float,
    z: float,
    light: bpy.types.Material,
    dark: bpy.types.Material,
    coll: bpy.types.Collection,
    step: float = 0.55,
    stripe_width: float = 3.05,
) -> bpy.types.Object:
    radius = width / 2
    straight = length / 2 - radius
    count = max(8, round(length / step))
    verts = []
    for index in range(count + 1):
        x = -length / 2 + length * index / count
        overhang = abs(x) - straight
        y = width / 2 if overhang <= 0 else math.sqrt(max(0.0, radius**2 - overhang**2))
        verts.append((x, -y, z))
        verts.append((x, y, z))

    faces = []
    indices = []
    for index in range(count):
        a = index * 2
        faces.append((a, a + 2, a + 3, a + 1))
        x_mid = -length / 2 + length * (index + 0.5) / count
        band = int((x_mid + length / 2) // stripe_width)
        indices.append(band % 2)

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate(verbose=False)
    mesh.update()
    mesh.materials.append(light)
    mesh.materials.append(dark)
    for polygon, index in zip(mesh.polygons, indices):
        polygon.material_index = index

    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    return obj


def flat_ring(
    name: str,
    centre: tuple[float, float],
    radius: float,
    thickness: float,
    z: float,
    material: bpy.types.Material,
    coll: bpy.types.Collection,
    start: float = 0.0,
    end: float = math.tau,
    segments: int = 48,
) -> bpy.types.Object:
    verts = []
    faces = []
    for index in range(segments + 1):
        angle = start + (end - start) * index / segments
        cos_a, sin_a = math.cos(angle), math.sin(angle)
        verts.append((centre[0] + radius * cos_a, centre[1] + radius * sin_a, z))
        verts.append(
            (
                centre[0] + (radius - thickness) * cos_a,
                centre[1] + (radius - thickness) * sin_a,
                z,
            )
        )
    for index in range(segments):
        a = index * 2
        faces.append((a, a + 2, a + 3, a + 1))

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate(verbose=False)
    mesh.update()
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    return obj


# ---------------------------------------------------------------------------
# Ground and turf
# ---------------------------------------------------------------------------
def build_ground(root: bpy.types.Collection, mats: dict) -> None:
    coll = collection("Ground", root)
    compose_boxes("SiteGround", [box((0, 3, -0.12), (128, 118, 0.24))], mats["ground"], coll)
    compose_boxes("Apron", [box((0, 0, 0.005), (TURF_LENGTH + 9, TURF_WIDTH + 9, 0.05))], mats["apron"], coll)

    # Paved forecourt and parking bays at the south entrance.
    compose_boxes(
        "Forecourt",
        [box((6, -28, 0.03), (40, 16, 0.06))],
        mats["apron"],
        coll,
    )
    bays = []
    for index in range(4):
        bays.append(box((18 + index * 2.6, -33.5, 0.072), (0.12, 5.4, 0.014)))
    compose_boxes("ParkingBays", bays, mats["line"], coll)


def build_turf(root: bpy.types.Collection, mats: dict) -> None:
    coll = collection("MainTurf", root)
    radius = TURF_WIDTH / 2
    straight = TURF_LENGTH / 2 - radius

    stadium_prism("TurfBase", TURF_LENGTH, TURF_WIDTH, 0.0, 0.15, mats["grass_mid"], coll)

    # Mown stripes across the full stadium shape.
    striped_turf_top(
        "TurfStripes",
        TURF_LENGTH,
        TURF_WIDTH,
        0.1515,
        mats["grass_light"],
        mats["grass_dark"],
        coll,
    )

    # Yellow edge line around the playing surface.
    compose_boxes(
        "TurfEdge_Straight",
        [
            box((0, TURF_WIDTH / 2 - 0.18, 0.16), (straight * 2, 0.32, 0.02)),
            box((0, -TURF_WIDTH / 2 + 0.18, 0.16), (straight * 2, 0.32, 0.02)),
        ],
        mats["yellow"],
        coll,
    )
    for side in (-1, 1):
        x = side * straight
        verts = []
        faces = []
        segments = 48
        for index in range(segments):
            a = -math.pi / 2 + math.pi * index / segments
            b = -math.pi / 2 + math.pi * (index + 1) / segments
            for angle in (a, b):
                verts.append((x + (radius - 0.16) * math.cos(angle), (radius - 0.16) * math.sin(angle), 0.16))
                verts.append((x + (radius - 0.32) * math.cos(angle), (radius - 0.32) * math.sin(angle), 0.16))
        for index in range(segments - 1):
            a = index * 2
            faces.append((a, a + 2, a + 3, a + 1))
        mesh = bpy.data.meshes.new(f"TurfEdge_{'East' if side > 0 else 'West'}")
        mesh.from_pydata(verts, [], faces)
        mesh.validate(verbose=False)
        mesh.update()
        mesh.materials.append(mats["yellow"])
        obj = bpy.data.objects.new(mesh.name, mesh)
        coll.objects.link(obj)


def build_pitch(root: bpy.types.Collection, mats: dict) -> None:
    coll = collection("PitchMarkings", root)

    def line(name, cx, cy, sx, sy):
        compose_boxes(name, [box((cx, cy, 0.165), (sx, sy, 0.012))], mats["line"], coll)

    # Seven-a-side football pitch, goals on the short ends.
    min_x, max_x = -19.0, 19.0
    min_y, max_y = -13.5, 13.5
    width = 0.11
    line("TouchlineNorth", 0, max_y, (max_x - min_x), width)
    line("TouchlineSouth", 0, min_y, (max_x - min_x), width)
    line("GoalLineWest", min_x, 0, width, max_y - min_y)
    line("GoalLineEast", max_x, 0, width, max_y - min_y)
    line("HalfwayLine", 0, 0, width, max_y - min_y)

    flat_ring("CentreCircle", (0, 0), 3.0, width, 0.166, mats["line"], coll, segments=56)
    add_cylinder("CentreSpot", 0.14, 0.012, (0, 0, 0.166), mats["line"], coll, vertices=12)

    for side in (-1, 1):
        goal_x = side * max_x
        inward = -side
        box_x = goal_x + inward * 2.5
        area_x = goal_x + inward * 5.0
        # Penalty area and six-yard box.
        line(f"PenaltyFront_{side}", area_x, 0, width, 14.0)
        line(f"PenaltySideA_{side}", goal_x + inward * 2.5, 7.0, 5.0, width)
        line(f"PenaltySideB_{side}", goal_x + inward * 2.5, -7.0, 5.0, width)
        line(f"GoalAreaFront_{side}", box_x, 0, width, 7.0)
        line(f"GoalAreaSideA_{side}", goal_x + inward * 1.25, 3.5, 2.5, width)
        line(f"GoalAreaSideB_{side}", goal_x + inward * 1.25, -3.5, 2.5, width)
        add_cylinder(
            f"PenaltySpot_{side}",
            0.12,
            0.012,
            (goal_x + inward * 4.0, 0, 0.166),
            mats["line"],
            coll,
            vertices=12,
        )

        # Goal frame and net.
        post_material = mats["line"]
        for y in (-2.5, 2.5):
            add_cylinder(
                f"GoalPost_{side}_{y}",
                0.06,
                2.0,
                (goal_x, y, 1.13),
                post_material,
                coll,
                vertices=10,
            )
        add_cylinder(
            f"GoalBar_{side}",
            0.06,
            5.0,
            (goal_x, 0, 2.13),
            post_material,
            coll,
            vertices=10,
        )
        # Net box behind the line.
        net_x = goal_x + side * 0.8
        compose_boxes(
            f"GoalNetTop_{side}",
            [box((net_x, 0, 2.0), (1.6, 5.0, 0.02))],
            mats["goal_net"],
            coll,
        )
        for y in (-2.5, 2.5):
            compose_boxes(
                f"GoalNetSide_{side}_{y}",
                [box((net_x, y, 1.05), (1.6, 0.02, 1.9))],
                mats["goal_net"],
                coll,
            )
        compose_boxes(
            f"GoalNetBack_{side}",
            [box((goal_x + side * 1.6, 0, 1.0), (0.02, 5.0, 1.8))],
            mats["goal_net"],
            coll,
        )

    # Box cricket strip across the middle of the turf.
    compose_boxes(
        "CricketPitch",
        [box((7.0, 0, 0.17), (16.0, 3.0, 0.014))],
        mats["pitch"],
        coll,
    )
    for end_x in (-0.8, 14.8):
        for offset in (-0.22, 0.0, 0.22):
            add_cylinder(
                f"CricketStump_{end_x}_{offset}",
                0.035,
                0.72,
                (end_x, offset, 0.53),
                mats["line"],
                coll,
                vertices=8,
            )
        compose_boxes(
            f"CricketBails_{end_x}",
            [
                box((end_x, -0.11, 0.90), (0.03, 0.10, 0.03)),
                box((end_x, 0.11, 0.90), (0.03, 0.10, 0.03)),
            ],
            mats["line"],
            coll,
        )
        compose_boxes(
            f"CricketCrease_{end_x}",
            [box((end_x, 0, 0.178), (0.09, 2.6, 0.008))],
            mats["line"],
            coll,
        )


def build_fence(root: bpy.types.Collection, mats: dict) -> None:
    coll = collection("Netting", root)
    outline = stadium_outline(FENCE_L, FENCE_W, segments=34)

    ring_wall("Netting", outline, 0.12, FENCE_HEIGHT - 0.35, mats["netting"], coll)
    ring_wall("NettingTopBand", outline, FENCE_HEIGHT - 0.35, FENCE_HEIGHT, mats["yellow"], coll)
    for height in (2.9, 5.8, 8.7, 11.4):
        ring_wall(f"NettingRail_{height}", outline, height, height + 0.06, mats["post"], coll)

    posts = resample_closed(outline, 3.1)
    for index, (x, y) in enumerate(posts):
        add_cylinder(
            f"FencePost_{index + 1:02d}",
            0.075,
            FENCE_HEIGHT,
            (x, y, FENCE_HEIGHT / 2),
            mats["post"],
            coll,
            vertices=8,
        )

    # Entrance gate at the south end.
    gate_y = -FENCE_W / 2
    for x in (-2.2, 2.2):
        add_cylinder("GatePost", 0.11, 2.8, (x, gate_y, 1.4), mats["yellow"], coll, vertices=10)
    compose_boxes(
        "GateHeader",
        [box((0, gate_y, 2.8), (4.6, 0.16, 0.16))],
        mats["yellow"],
        coll,
    )

    # Advertising boards inside the netting, facing the field.
    boards = resample_closed(outline, 3.4)
    colours = [mats["board_red"], mats["board_blue"], mats["board_white"]]
    for index, (x, y) in enumerate(boards):
        nxt = boards[(index + 1) % len(boards)]
        prev = boards[index - 1]
        tx, ty = nxt[0] - prev[0], nxt[1] - prev[1]
        length = math.hypot(tx, ty) or 1.0
        tx, ty = tx / length, ty / length
        nx, ny = ty, -tx
        centre = (x - nx * 0.55, y - ny * 0.55, 0.56)
        add_cube(
            f"Board_{index + 1:02d}",
            centre,
            (2.8, 0.07, 0.95),
            (0, 0, math.atan2(ty, tx)),
            colours[index % 3],
            coll,
        )


# ---------------------------------------------------------------------------
# Pickleball and basketball
# ---------------------------------------------------------------------------
def build_pickleball(root: bpy.types.Collection, mats: dict) -> None:
    coll = collection("Pickleball", root)
    block = rectangle_outline(-38.0, -21.8, -0.8, 31.2)
    ring_wall("PickleFence", block, 0.1, 3.1, mats["fence_net"], coll)
    ring_wall("PickleFenceTop", block, 3.1, 3.16, mats["fence_dark"], coll)
    for x in (-38.0, -21.8):
        for y in (-0.8, 31.2):
            add_cylinder("PickleFencePost", 0.06, 3.2, (x, y, 1.6), mats["fence_dark"], coll, vertices=8)

    compose_boxes(
        "PickleSlab",
        [box((-29.9, 15.2, 0.06), (16.2, 32.0, 0.12))],
        mats["pickle_teal"],
        coll,
    )

    courts = [(-33.6, 22.6), (-26.2, 22.6), (-33.6, 7.8)]
    for index, (cx, cy) in enumerate(courts):
        compose_boxes(
            f"PickleCourt_{index + 1}",
            [box((cx, cy, 0.135), (6.1, 13.41, 0.03))],
            mats["pickle_blue"],
            coll,
        )
        line = mats["line"]
        # Sidelines and baselines.
        compose_boxes(
            f"PickleOutline_{index + 1}",
            [
                box((cx, cy + 6.7, 0.152), (6.1, 0.055, 0.01)),
                box((cx, cy - 6.7, 0.152), (6.1, 0.055, 0.01)),
                box((cx + 3.05, cy, 0.152), (0.055, 13.41, 0.01)),
                box((cx - 3.05, cy, 0.152), (0.055, 13.41, 0.01)),
            ],
            line,
            coll,
        )
        # Net, non-volley zones and centre line.
        compose_boxes(
            f"PickleNet_{index + 1}",
            [box((cx, cy, 0.62), (6.4, 0.03, 0.95))],
            mats["fence_net"],
            coll,
        )
        for offset in (-2.13, 2.13):
            compose_boxes(
                f"PickleKitchen_{index + 1}_{offset}",
                [box((cx, cy + offset, 0.152), (6.1, 0.055, 0.01))],
                line,
                coll,
            )
        compose_boxes(
            f"PickleCentre_{index + 1}",
            [box((cx, cy + 1.065, 0.152), (0.055, 2.13, 0.01))],
            line,
            coll,
        )
        for x in (cx - 3.2, cx + 3.2):
            add_cylinder(
                f"PickleNetPost_{index + 1}",
                0.035,
                1.0,
                (x, cy, 0.6),
                mats["fence_dark"],
                coll,
                vertices=8,
            )

    for x, y in ((-38.0, 5.0), (-21.8, 25.0)):
        add_floodlight(f"PickleLight_{x}_{y}", (x, y), 9.0, mats, coll)


def build_basketball(root: bpy.types.Collection, mats: dict) -> None:
    coll = collection("Basketball", root)
    block = rectangle_outline(-39.0, -20.8, -21.0, -0.4)
    ring_wall("BasketFence", block, 0.1, 3.4, mats["fence_net"], coll)
    ring_wall("BasketFenceTop", block, 3.4, 3.46, mats["fence_dark"], coll)
    for x in (-39.0, -20.8):
        for y in (-21.0, -0.4):
            add_cylinder("BasketFencePost", 0.06, 3.5, (x, y, 1.75), mats["fence_dark"], coll, vertices=8)

    compose_boxes(
        "BasketSlab",
        [box((-29.9, -10.7, 0.06), (20.0, 15.0, 0.12))],
        mats["basket_teal"],
        coll,
    )
    compose_boxes(
        "BasketCourt",
        [box((-29.9, -10.7, 0.13), (15.0, 11.0, 0.04))],
        mats["basket_blue"],
        coll,
    )
    cx, cy = -29.9, -10.7
    line = mats["line"]
    compose_boxes(
        "BasketOutline",
        [
            box((cx, cy + 5.5, 0.154), (15.0, 0.06, 0.01)),
            box((cx, cy - 5.5, 0.154), (15.0, 0.06, 0.01)),
            box((cx + 7.5, cy, 0.154), (0.06, 11.0, 0.01)),
            box((cx - 7.5, cy, 0.154), (0.06, 11.0, 0.01)),
            box((cx, cy, 0.154), (0.06, 11.0, 0.01)),
        ],
        line,
        coll,
    )
    flat_ring("BasketCentreCircle", (cx, cy), 1.8, 0.06, 0.155, line, coll, segments=40)

    for side in (-1, 1):
        hoop_x = cx + side * 7.5
        key_x = hoop_x - side * 2.9
        compose_boxes(
            f"BasketKey_{side}",
            [
                box((key_x, cy, 0.155), (5.8, 0.06, 0.01)),
                box((hoop_x - side * 2.9, cy + 2.45, 0.154), (0.06, 4.9, 0.01)),
                box((hoop_x - side * 2.9, cy - 2.45, 0.154), (0.06, 4.9, 0.01)),
            ],
            line,
            coll,
        )
        flat_ring(
            f"BasketFreeThrow_{side}",
            (hoop_x - side * 2.9, cy),
            1.8,
            0.06,
            0.155,
            line,
            coll,
            segments=40,
        )
        # Hoop: pole, backboard, rim.
        add_cylinder(
            f"BasketPole_{side}",
            0.09,
            3.4,
            (hoop_x + side * 1.2, cy, 1.7),
            mats["metal"],
            coll,
            vertices=10,
        )
        compose_boxes(
            f"BasketBoard_{side}",
            [box((hoop_x + side * 0.35, cy, 3.05), (0.08, 1.8, 1.05))],
            mats["board_white"],
            coll,
        )
        compose_boxes(
            f"BasketRim_{side}",
            [box((hoop_x - side * 0.05, cy, 3.05), (0.06, 1.05, 0.06))],
            mats["board_red"],
            coll,
        )

    for x, y in ((-39.0, -20.6), (-20.8, -0.8)):
        add_floodlight(f"BasketLight_{x}_{y}", (x, y), 9.5, mats, coll)


# ---------------------------------------------------------------------------
# Floodlights, buildings, trees
# ---------------------------------------------------------------------------
def add_floodlight(
    name: str,
    location: tuple[float, float],
    height: float,
    mats: dict,
    coll: bpy.types.Collection,
) -> None:
    x, y = location
    add_cylinder(f"{name}_Pole", 0.13, height, (x, y, height / 2), mats["metal"], coll, vertices=10)
    yaw = math.atan2(-y, -x)
    arm = 1.7
    add_cube(
        f"{name}_Arm",
        (x, y, height - 0.15),
        (arm * 2, 0.12, 0.12),
        (0.0, 0.0, yaw),
        mats["metal"],
        coll,
    )
    lamps = []
    for offset in (-1.25, -0.42, 0.42, 1.25):
        lamps.append(
            box(
                (
                    x + math.cos(yaw) * offset,
                    y + math.sin(yaw) * offset,
                    height - 0.34,
                ),
                (0.5, 0.34, 0.22),
            )
        )
    compose_boxes(f"{name}_Lamps", lamps, mats["lamp"], coll)


def build_floodlights(root: bpy.types.Collection, mats: dict) -> None:
    coll = collection("Floodlights", root)
    positions = [
        (-14.0, FENCE_W / 2 + 2.4),
        (14.0, FENCE_W / 2 + 2.4),
        (-14.0, -FENCE_W / 2 - 2.4),
        (14.0, -FENCE_W / 2 - 2.4),
        (FENCE_L / 2 + 2.4, -8.0),
        (FENCE_L / 2 + 2.4, 8.0),
        (-FENCE_L / 2 - 2.4, -8.0),
        (-FENCE_L / 2 - 2.4, 8.0),
    ]
    for index, position in enumerate(positions):
        add_floodlight(f"Floodlight_{index + 1:02d}", position, 15.5, mats, coll)


def build_buildings(root: bpy.types.Collection, mats: dict) -> None:
    coll = collection("Buildings", root)

    # Entrance pergola and steps at the south gate.
    compose_boxes(
        "EntranceSteps",
        [
            box((0, -FENCE_W / 2 - 1.2, 0.08), (6.0, 1.0, 0.16)),
            box((0, -FENCE_W / 2 - 2.2, 0.16), (6.0, 1.0, 0.32)),
            box((0, -FENCE_W / 2 - 3.2, 0.24), (6.0, 1.0, 0.48)),
        ],
        mats["apron"],
        coll,
    )
    pergola = []
    for x in (-2.6, 2.6):
        for y in (-FENCE_W / 2 - 2.4, -FENCE_W / 2 - 6.0):
            pergola.append(box((x, y, 1.35), (0.16, 0.16, 2.7)))
    pergola.append(box((0, -FENCE_W / 2 - 4.2, 2.75), (7.2, 3.8, 0.16)))
    compose_boxes("EntrancePergola", pergola, mats["roof"], coll)

    # Container office and store south-east of the gate.
    compose_boxes(
        "OfficeContainer",
        [
            box((13.0, -24.0, 1.3), (7.0, 2.6, 2.6)),
            box((13.0, -24.0, 2.66), (7.3, 2.9, 0.12)),
        ],
        mats["container"],
        coll,
    )
    compose_boxes(
        "OfficeDoor",
        [box((13.0, -25.32, 1.15), (0.9, 0.06, 2.1))],
        mats["fence_dark"],
        coll,
    )
    compose_boxes(
        "OfficeWindow",
        [box((10.8, -25.32, 1.55), (1.4, 0.06, 0.8))],
        mats["pickle_blue"],
        coll,
    )
    compose_boxes(
        "StoreContainer",
        [
            box((21.0, -26.0, 1.25), (5.0, 2.4, 2.5)),
            box((21.0, -26.0, 2.56), (5.2, 2.6, 0.1)),
        ],
        mats["container"],
        coll,
    )

    # Low warehouse to the north-west, matching the surrounding sheds.
    compose_boxes(
        "Warehouse",
        [
            box((-56.0, 28.0, 3.0), (24.0, 14.0, 6.0)),
            box((-56.0, 28.0, 6.15), (25.0, 15.0, 0.3)),
        ],
        mats["warehouse"],
        coll,
    )

    # Boundary wall along the eastern edge.
    compose_boxes(
        "BoundaryWall",
        [box((45.0, 0.0, 1.05), (0.3, 78.0, 2.1))],
        mats["apron"],
        coll,
    )


def build_dugouts(root: bpy.types.Collection, mats: dict) -> None:
    coll = collection("Benches", root)
    for side in (-1, 1):
        x = side * 11.5
        y = -HALF_W + 1.1
        parts = []
        for dx in (-1.5, 1.5):
            for dy in (-0.7, 0.7):
                parts.append(box((x + dx, y + dy, 1.05), (0.09, 0.09, 2.1)))
        parts.append(box((x, y, 2.14), (3.4, 1.8, 0.12)))
        parts.append(box((x, y, 0.52), (2.6, 0.55, 0.08)))
        parts.append(box((x, y + 0.3, 0.78), (2.6, 0.08, 0.5)))
        compose_boxes(f"Dugout_{'West' if side < 0 else 'East'}", parts, mats["board_blue"], coll)
        compose_boxes(
            f"Bench_{'West' if side < 0 else 'East'}",
            [box((x - side * 6.0, y, 0.5), (2.6, 0.45, 0.1))],
            mats["yellow"],
            coll,
        )


def palm_tree(
    name: str,
    location: tuple[float, float],
    height: float,
    mats: dict,
    coll: bpy.types.Collection,
) -> None:
    x, y = location
    add_cone(name + "_Trunk", 0.24, 0.15, height, (x, y, height / 2), mats["trunk"], coll, vertices=8)
    for index in range(9):
        angle = index * math.tau / 9
        droop = math.radians(18 if index % 2 == 0 else 26)
        material = mats["frond"] if index % 2 == 0 else mats["frond_light"]
        add_cube(
            f"{name}_Frond{index}",
            (
                x + math.cos(angle) * 1.55,
                y + math.sin(angle) * 1.55,
                height + 0.25 - math.sin(droop) * 0.5,
            ),
            (3.1, 0.42, 0.05),
            (0, droop, angle),
            material,
            coll,
        )
    add_cylinder(name + "_Crown", 0.32, 0.32, (x, y, height + 0.1), mats["trunk"], coll, vertices=8)


def build_trees(root: bpy.types.Collection, mats: dict) -> None:
    coll = collection("Trees", root)
    palms = [
        (36.5, 8.0, 9.5),
        (37.0, -4.0, 8.0),
        (32.0, -24.0, 7.5),
        (18.0, -36.0, 8.5),
        (2.0, -38.0, 7.0),
        (-14.0, -37.0, 8.0),
        (-42.0, -26.0, 7.5),
        (-46.0, -2.0, 9.0),
        (-44.0, 20.0, 8.0),
        (-12.0, 34.0, 9.5),
        (16.0, 35.0, 8.0),
    ]
    for index, (x, y, height) in enumerate(palms):
        palm_tree(f"Palm_{index + 1:02d}", (x, y), height, mats, coll)


# ---------------------------------------------------------------------------
# Lighting, camera and output
# ---------------------------------------------------------------------------
def build_lighting(root: bpy.types.Collection) -> None:
    lights = collection("Lighting", root)

    sun_data = bpy.data.lights.new("Sun", type="SUN")
    sun_data.energy = 4.2
    sun_data.angle = math.radians(4.0)
    sun_data.color = (1.0, 0.96, 0.88)
    sun = bpy.data.objects.new("Sun", sun_data)
    sun.rotation_euler = Euler((math.radians(52), 0.0, math.radians(38)), "XYZ")
    lights.objects.link(sun)

    fill_data = bpy.data.lights.new("Fill", type="AREA")
    fill_data.shape = "RECTANGLE"
    fill_data.size = 45.0
    fill_data.size_y = 35.0
    fill_data.energy = 4500.0
    fill_data.color = (0.82, 0.9, 1.0)
    fill = bpy.data.objects.new("Fill", fill_data)
    fill.location = (-12.0, -10.0, 32.0)
    lights.objects.link(fill)

    world = bpy.data.worlds.new("Sky")
    world.use_nodes = True
    background = world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (0.53, 0.67, 0.83, 1.0)
    background.inputs["Strength"].default_value = 0.62
    bpy.context.scene.world = world


def build_camera(root: bpy.types.Collection) -> bpy.types.Object:
    cams = collection("Cameras", root)
    data = bpy.data.cameras.new("Preview")
    data.lens = 30
    data.sensor_width = 36
    data.clip_start = 0.1
    data.clip_end = 500
    obj = bpy.data.objects.new("PreviewCamera", data)
    obj.location = (12.0, -72.0, 52.0)
    target = Vector((0.0, 0.0, 0.0))
    direction = target - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cams.objects.link(obj)
    bpy.context.scene.camera = obj
    return obj


def configure_render() -> None:
    scene = bpy.context.scene
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False

    try:
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 40
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 4
    except (AttributeError, TypeError):
        scene.render.engine = "BLENDER_EEVEE"
        scene.eevee.taa_render_samples = 48

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.0


def export_glb() -> Path:
    path = OUT / "oval-box.glb"
    bpy.ops.object.select_all(action="DESELECT")
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_cameras=False,
        export_lights=False,
        export_materials="EXPORT",
        export_animations=False,
    )
    return path


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    reset_scene()

    root = collection("OVAL_BOX")
    mats = {key: clay_material(f"Clay_{key.title()}", rgb) for key, rgb in PALETTE.items()}
    mats["netting"] = net_material("Net_Green", (0.05, 0.30, 0.10), 0.34)
    mats["fence_net"] = net_material("Net_Dark", (0.06, 0.10, 0.08), 0.34)
    mats["goal_net"] = net_material("Net_Goal", (0.92, 0.92, 0.90), 0.28)
    for key, (rgb, strength) in EMISSIVE.items():
        mats[key] = glow_material(f"Glow_{key.title()}", rgb, strength)

    build_ground(root, mats)
    build_turf(root, mats)
    build_pitch(root, mats)
    build_fence(root, mats)
    build_pickleball(root, mats)
    build_basketball(root, mats)
    build_floodlights(root, mats)
    build_buildings(root, mats)
    build_dugouts(root, mats)
    build_trees(root, mats)
    build_lighting(root)
    build_camera(root)

    # Netting must not throw solid shadows across the turf.
    net_materials = {mats["netting"], mats["fence_net"], mats["goal_net"]}
    for obj in bpy.context.scene.objects:
        if (
            obj.type == "MESH"
            and obj.data.materials
            and obj.data.materials[0] in net_materials
        ):
            obj.visible_shadow = False

    configure_render()

    blend_path = OUT / "oval-box.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    glb_path = export_glb()

    bpy.context.scene.render.filepath = str(OUT / "preview.png")
    bpy.ops.render.render(write_still=True)

    triangles = 0
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            triangles += sum(len(poly.vertices) - 2 for poly in obj.data.polygons)

    print("OVAL BOX model built")
    print(f"OVAL BOX objects={len(bpy.context.scene.objects)} tris={triangles}")
    print(
        f"OVAL BOX blend={blend_path} bytes="
        f"{blend_path.stat().st_size if blend_path.exists() else 'missing'}"
    )
    print(f"OVAL BOX glb={glb_path} bytes={glb_path.stat().st_size if glb_path.exists() else 'missing'}")


if __name__ == "__main__":
    main()
