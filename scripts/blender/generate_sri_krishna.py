"""Generate the Sri Krishna Convention Center interior prototype.

Conceptual reconstruction built from the supplied photographs. It is not a
measured survey and is published with accuracy="conceptual".

Run headless:
    blender --background --factory-startup --python scripts/blender/generate_sri_krishna.py

Coordinates: x is width (across the hall), y is length (stage at -y, entrance at
+y), z is height. Units are metres.
"""

import math
from pathlib import Path

import bpy
from mathutils import Vector

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "assets" / "3d" / "sri-krishna"

# ---------------------------------------------------------------------------
# Assumed dimensions (metres), read off the photographs.
# ---------------------------------------------------------------------------
HALL_LENGTH = 30.0
HALL_WIDTH = 22.0
CEILING = 7.0
WALL = 0.3
STAGE_DEPTH = 5.0
STAGE_WIDTH = 16.0
STAGE_HEIGHT = 0.9
BACKDROP_WIDTH = 13.0
BACKDROP_HEIGHT = 4.6
COLUMN_SIZE = 0.5
COLUMN_X = 9.6
COLUMN_Y = (-6.0, 2.0, 10.0)
MANDAP_SIZE = 4.8
MANDAP_HEIGHT = 0.45
MANDAP_CANOPY = 3.55
ROWS = 18
ROW_START = -8.5
ROW_PITCH = 1.0
SEATS_PER_BLOCK = 10
SEAT_PITCH = 0.55
BLOCK_CENTRE = 6.2
BALCONY_DEPTH = 2.9
BALCONY_HEIGHT = 3.1

HALF_W = HALL_WIDTH / 2
HALF_L = HALL_LENGTH / 2

# Flat clay palette, warm and close to the photographs. No textures.
PALETTE = {
    "floor": (0.66, 0.59, 0.47),
    "carpet": (0.40, 0.06, 0.07),
    "wall": (0.84, 0.80, 0.70),
    "ceiling": (0.88, 0.87, 0.83),
    "column": (0.80, 0.66, 0.36),
    "stage": (0.46, 0.36, 0.24),
    "drape": (0.45, 0.07, 0.09),
    "seat": (0.86, 0.68, 0.16),
    "seat_frame": (0.52, 0.42, 0.16),
    "table": (0.52, 0.42, 0.30),
    "fixture": (0.16, 0.16, 0.15),
    "marble": (0.86, 0.84, 0.80),
    "green": (0.20, 0.55, 0.26),
}

EMISSIVE = {
    "warm_light": ((1.0, 0.93, 0.78), 3.0),
    "green_light": ((0.15, 1.0, 0.35), 2.2),
    "violet_light": ((0.55, 0.20, 1.0), 2.2),
}


# ---------------------------------------------------------------------------
# Scene helpers (same approach as the Sowbhagya generator)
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


def clay_material(name: str, rgb: tuple[float, float, float], roughness: float = 0.9):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    elif "Specular" in bsdf.inputs:
        bsdf.inputs["Specular"].default_value = 0.22
    mat.diffuse_color = (*rgb, 1.0)
    return mat


def glow_material(name: str, rgb: tuple[float, float, float], strength: float):
    mat = clay_material(name, rgb, roughness=0.4)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Emission Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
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


def box(
    centre: tuple[float, float, float],
    size: tuple[float, float, float],
) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    return (centre, size)


# ---------------------------------------------------------------------------
# Architecture
# ---------------------------------------------------------------------------
def wall_solids(
    span: tuple[float, float],
    height: float,
    openings: list[dict],
) -> list[tuple[float, float, float, float]]:
    cuts = {0.0, height}
    for opening in openings:
        cuts.add(opening["sill"])
        cuts.add(opening["sill"] + opening["height"])
    cuts = sorted(c for c in cuts if 0.0 <= c <= height)

    solids: list[tuple[float, float, float, float]] = []
    for z0, z1 in zip(cuts, cuts[1:]):
        if z1 - z0 < 1e-4:
            continue
        holes = sorted(
            (
                opening["centre"] - opening["width"] / 2,
                opening["centre"] + opening["width"] / 2,
            )
            for opening in openings
            if opening["sill"] <= z0 + 1e-6 and opening["sill"] + opening["height"] >= z1 - 1e-6
        )
        cursor = span[0]
        pieces: list[tuple[float, float]] = []
        for hole_start, hole_end in holes:
            if hole_start > cursor:
                pieces.append((cursor, min(hole_start, span[1])))
            cursor = max(cursor, hole_end)
        if cursor < span[1]:
            pieces.append((cursor, span[1]))
        for p0, p1 in pieces:
            if p1 - p0 > 1e-4:
                solids.append((p0, p1, z0, z1))
    return solids


def wall_parts(
    along: str,
    fixed: float,
    span: tuple[float, float],
    height: float,
    thickness: float,
    solids: list[tuple[float, float, float, float]],
) -> list[tuple[tuple[float, float, float], tuple[float, float, float]]]:
    parts = []
    for a0, a1, z0, z1 in solids:
        mid = (a0 + a1) / 2
        if along == "x":
            parts.append(box((mid, fixed, (z0 + z1) / 2), (a1 - a0, thickness, z1 - z0)))
        else:
            parts.append(box((fixed, mid, (z0 + z1) / 2), (thickness, a1 - a0, z1 - z0)))
    return parts


def build_architecture(root: bpy.types.Collection, mats: dict) -> None:
    arch = collection("Architecture", root)

    span_x = (-HALF_W, HALF_W)
    span_y = (-HALF_L, HALF_L)

    compose_boxes(
        "Floor",
        [box((0, 0, -0.05), (HALL_WIDTH, HALL_LENGTH, 0.1))],
        mats["floor"],
        arch,
    )

    # Upper windows, six per long wall, matching the tall hall in the photo.
    windows = [
        {"centre": y, "width": 2.0, "sill": 3.9, "height": 1.8}
        for y in (-9.0, -4.5, 0.0, 4.5, 9.0, 13.5)
    ]
    for side, sign in (("East", 1), ("West", -1)):
        openings = list(windows)
        if side == "East":
            openings.insert(0, {"centre": 12.6, "width": 1.6, "sill": 0.0, "height": 2.7})
        solids = wall_solids(span_y, CEILING, openings)
        compose_boxes(
            f"Wall_{side}",
            wall_parts("y", sign * (HALF_W + WALL / 2), span_y, CEILING, WALL, solids),
            mats["wall"],
            arch,
        )

    rear_solids = wall_solids(
        span_x,
        CEILING,
        [{"centre": 0.0, "width": 3.2, "sill": 0.0, "height": 2.7}],
    )
    compose_boxes(
        "Wall_Rear",
        wall_parts("x", HALF_L + WALL / 2, span_x, CEILING, WALL, rear_solids),
        mats["wall"],
        arch,
    )
    compose_boxes(
        "Wall_Front",
        wall_parts("x", -(HALF_L + WALL / 2), span_x, CEILING, WALL, wall_solids(span_x, CEILING, [])),
        mats["wall"],
        arch,
    )

    # Ceiling slab, major beams and a raised central coffer.
    ceiling_parts = [box((0, 0, CEILING + 0.15), (HALL_WIDTH, HALL_LENGTH, 0.3))]
    for y in (-11.0, -5.5, 0.0, 5.5, 11.0):
        ceiling_parts.append(box((0, y, CEILING - 0.25), (HALL_WIDTH, 0.35, 0.5)))
    for x in (-COLUMN_X, 0.0, COLUMN_X):
        ceiling_parts.append(box((x, 0, CEILING - 0.18), (0.3, HALL_LENGTH, 0.36)))
    compose_boxes("Ceiling", ceiling_parts, mats["ceiling"], arch)

    # Cove lighting strips in green and violet, set just below the soffit.
    compose_boxes(
        "CoveLight_Green_West",
        [box((-6.35, 0, CEILING - 0.06), (0.14, 17.0, 0.08))],
        mats["green_light"],
        arch,
    )
    compose_boxes(
        "CoveLight_Green_East",
        [box((6.35, 0, CEILING - 0.06), (0.14, 17.0, 0.08))],
        mats["green_light"],
        arch,
    )
    compose_boxes(
        "CoveLight_Violet",
        [box((0, -8.35, CEILING - 0.06), (12.8, 0.14, 0.08))],
        mats["violet_light"],
        arch,
    )

    # Gold columns on the two grid lines.
    column_parts = []
    for side in (-1, 1):
        for y in COLUMN_Y:
            column_parts.append(box((side * COLUMN_X, y, CEILING / 2), (COLUMN_SIZE, COLUMN_SIZE, CEILING)))
            column_parts.append(box((side * COLUMN_X, y, 0.35), (COLUMN_SIZE + 0.3, COLUMN_SIZE + 0.3, 0.7)))
            column_parts.append(box((side * COLUMN_X, y, 4.9), (COLUMN_SIZE + 0.26, COLUMN_SIZE + 0.26, 0.3)))
            column_parts.append(box((side * COLUMN_X, y, CEILING - 0.35), (COLUMN_SIZE + 0.34, COLUMN_SIZE + 0.34, 0.5)))
    compose_boxes("Columns", column_parts, mats["column"], arch)

    # Chandeliers: a warm cluster over the mandap and two over the aisles.
    fixtures = []
    for x, y in ((0.0, -1.5), (-6.0, -6.0), (6.0, -6.0), (0.0, 8.0)):
        fixtures.append(box((x, y, 6.35), (0.06, 0.06, 1.3)))
        fixtures.append(box((x, y, 5.62), (1.5, 1.5, 0.12)))
        fixtures.append(box((x, y, 5.4), (0.9, 0.9, 0.3)))
        fixtures.append(box((x, y, 5.15), (0.5, 0.5, 0.24)))
    compose_boxes("Chandeliers", fixtures, mats["warm_light"], arch)


def build_balcony(root: bpy.types.Collection, mats: dict) -> None:
    balcony = collection("Balcony", root)
    parts = [box((HALF_W - BALCONY_DEPTH / 2, 0.0, BALCONY_HEIGHT), (BALCONY_DEPTH, 20.0, 0.25))]
    for x in (HALF_W - BALCONY_DEPTH + 0.35, HALF_W - 0.35):
        for y in (-8.0, -2.0, 4.0, 9.0):
            parts.append(box((x, y, (BALCONY_HEIGHT - 0.25) / 2), (0.25, 0.25, BALCONY_HEIGHT - 0.25)))
    compose_boxes("BalconySlab", parts, mats["marble"], balcony)

    rail = []
    rail.append(box((HALF_W - BALCONY_DEPTH + 0.15, 0.0, BALCONY_HEIGHT + 1.05), (0.08, 20.0, 0.1)))
    rail.append(box((HALF_W - BALCONY_DEPTH + 0.15, 0.0, BALCONY_HEIGHT + 0.55), (0.06, 20.0, 0.06)))
    for index in range(41):
        y = -10.0 + index * 0.5
        rail.append(box((HALF_W - BALCONY_DEPTH + 0.15, y, BALCONY_HEIGHT + 0.6), (0.05, 0.05, 0.95)))
    compose_boxes("BalconyRailing", rail, mats["column"], balcony)


def build_stage(root: bpy.types.Collection, mats: dict) -> None:
    stage = collection("Stage", root)
    parts = [
        box((0, -(HALF_L - STAGE_DEPTH / 2), STAGE_HEIGHT / 2), (STAGE_WIDTH, STAGE_DEPTH, STAGE_HEIGHT)),
        box((0, -(HALF_L - 0.15), STAGE_HEIGHT + BACKDROP_HEIGHT / 2), (BACKDROP_WIDTH, 0.18, BACKDROP_HEIGHT)),
    ]
    # Gold trim panels either side of the red backdrop.
    for side in (-1, 1):
        parts.append(
            box(
                (side * (BACKDROP_WIDTH / 2 + 0.9), -(HALF_L - 0.1), STAGE_HEIGHT + 2.2),
                (1.6, 0.16, 4.4),
            )
        )
        parts.append(
            box(
                (side * (BACKDROP_WIDTH / 2 + 0.9), -(HALF_L - 0.35), STAGE_HEIGHT + 2.2),
                (0.5, 0.4, 4.4),
            )
        )
    # Header beam and side pillars framing the stage.
    parts.append(box((0, -(HALF_L - 0.2), STAGE_HEIGHT + BACKDROP_HEIGHT + 0.35), (STAGE_WIDTH, 0.4, 0.7)))
    for side in (-1, 1):
        parts.append(
            box((side * (STAGE_WIDTH / 2 - 0.3), -(HALF_L - 0.5), (STAGE_HEIGHT + BACKDROP_HEIGHT) / 2), (0.6, 0.6, STAGE_HEIGHT + BACKDROP_HEIGHT))
        )
    for index, top in enumerate((0.3, 0.6, 0.9)):
        centre_y = -HALF_L + STAGE_DEPTH + 0.18 + index * 0.32
        parts.append(box((0, centre_y, top / 2), (8.0, 0.32, top)))
    compose_boxes("Stage", parts, mats["stage"], stage)

    compose_boxes(
        "StageBackdrop",
        [box((0, -(HALF_L - 0.26), STAGE_HEIGHT + BACKDROP_HEIGHT / 2), (BACKDROP_WIDTH - 0.4, 0.06, BACKDROP_HEIGHT - 0.3))],
        mats["drape"],
        stage,
    )


def build_mandap(root: bpy.types.Collection, mats: dict) -> None:
    mandap = collection("Mandap", root)
    parts = [
        box((0, -1.5, MANDAP_HEIGHT / 2), (MANDAP_SIZE, MANDAP_SIZE, MANDAP_HEIGHT)),
        box((0, -1.5, MANDAP_HEIGHT / 2 + 0.01), (MANDAP_SIZE + 0.4, MANDAP_SIZE + 0.4, MANDAP_HEIGHT - 0.04)),
    ]
    for index, top in enumerate((0.15, 0.3, 0.45)):
        parts.append(box((0, -1.5 + MANDAP_SIZE / 2 + 0.18 + index * 0.22, top / 2), (3.4, 0.22, top)))
    compose_boxes("MandapPlatform", parts, mats["marble"], mandap)

    posts = []
    for dx in (-2.0, 2.0):
        for dy in (-2.0, 2.0):
            posts.append(box((dx, -1.5 + dy, (MANDAP_HEIGHT + MANDAP_CANOPY) / 2), (0.22, 0.22, MANDAP_CANOPY - MANDAP_HEIGHT)))
            posts.append(box((dx, -1.5 + dy, MANDAP_HEIGHT + 0.18), (0.42, 0.42, 0.3)))
            posts.append(box((dx, -1.5 + dy, MANDAP_CANOPY - 0.18), (0.4, 0.4, 0.26)))
    posts.append(box((0, -1.5, MANDAP_CANOPY + 0.12), (5.0, 5.0, 0.24)))
    posts.append(box((0, -1.5, MANDAP_CANOPY + 0.4), (3.4, 3.4, 0.3)))
    posts.append(box((0, -1.5, MANDAP_CANOPY + 0.72), (0.4, 0.4, 0.5)))
    compose_boxes("MandapCanopy", posts, mats["column"], mandap)

    compose_boxes(
        "MandapDrape",
        [box((0, -1.5, MANDAP_CANOPY + 0.26), (5.2, 5.2, 0.1))],
        mats["drape"],
        mandap,
    )


def build_carpet(root: bpy.types.Collection, mats: dict) -> None:
    carpet = collection("Carpet", root)
    compose_boxes(
        "Carpet_Aisle",
        [
            box((0, 1.0, 0.012), (3.6, 25.0, 0.024)),
            box((0, 7.0, 0.028), (18.0, 2.4, 0.024)),
            box((0, -9.5, 0.044), (19.0, 2.2, 0.024)),
            box((0, -1.5, 0.06), (7.2, 7.2, 0.026)),
        ],
        mats["carpet"],
        carpet,
    )


# ---------------------------------------------------------------------------
# Furniture
# ---------------------------------------------------------------------------
def chair_parts(centre_x: float, centre_y: float) -> list:
    """Gold banquet chair facing -y: seat, backrest and four legs."""
    cx, cy = centre_x, centre_y
    parts = [
        box((cx, cy, 0.45), (0.44, 0.44, 0.07)),
        box((cx, cy + 0.2, 0.68), (0.42, 0.06, 0.4)),
        box((cx, cy + 0.19, 0.88), (0.42, 0.04, 0.06)),
    ]
    for dx in (-0.18, 0.18):
        for dy in (-0.18, 0.18):
            parts.append(box((cx + dx, cy + dy, 0.21), (0.045, 0.045, 0.42)))
    return parts


def build_furniture(root: bpy.types.Collection, mats: dict) -> None:
    furniture = collection("Furniture", root)

    for row in range(ROWS):
        y = ROW_START + row * ROW_PITCH
        for side, sign in (("Left", -1), ("Right", 1)):
            parts = []
            for seat in range(SEATS_PER_BLOCK):
                offset = (seat - (SEATS_PER_BLOCK - 1) / 2) * SEAT_PITCH
                parts.extend(chair_parts(sign * BLOCK_CENTRE + offset, y))
            compose_boxes(f"Seats_Row{row + 1:02d}_{side}", parts, mats["seat"], furniture)

    # Two rear tables for registration and gifts.
    for index, (x, y) in enumerate(((-7.6, 12.4), (7.6, 12.4))):
        parts = [box((x, y, 0.74), (2.2, 0.8, 0.06))]
        for dx in (-1.0, 1.0):
            for dy in (-0.32, 0.32):
                parts.append(box((x + dx, y + dy, 0.36), (0.06, 0.06, 0.72)))
        compose_boxes(f"Table_{index + 1}", parts, mats["table"], furniture)


# ---------------------------------------------------------------------------
# Lighting and camera
# ---------------------------------------------------------------------------
def area_light(
    name: str,
    location: tuple[float, float, float],
    size: tuple[float, float],
    power: float,
    coll: bpy.types.Collection,
    point_up: bool = False,
) -> None:
    data = bpy.data.lights.new(name, type="AREA")
    data.shape = "RECTANGLE"
    data.size, data.size_y = size
    data.energy = power
    data.color = (1.0, 0.985, 0.96)
    obj = bpy.data.objects.new(name, data)
    obj.location = location
    obj.rotation_euler = (math.radians(180) if point_up else 0.0, 0.0, 0.0)
    coll.objects.link(obj)


def build_lighting(root: bpy.types.Collection) -> None:
    lights = collection("Lighting", root)
    area_light("Key", (0, -3.0, 6.3), (6.0, 7.0), 520, lights)
    area_light("Fill_West", (-7.0, 6.0, 5.6), (3.2, 4.0), 130, lights)
    area_light("Fill_East", (7.0, 6.0, 5.6), (3.2, 4.0), 130, lights)
    area_light("Fill_Rear", (0, 12.0, 5.2), (4.0, 3.0), 190, lights)
    area_light("Stage", (0, -12.0, 4.2), (5.0, 2.0), 260, lights)
    area_light("Uplight_West", (-5.5, 0.0, 6.2), (5.0, 20.0), 340, lights, point_up=True)
    area_light("Uplight_East", (5.5, 0.0, 6.2), (5.0, 20.0), 340, lights, point_up=True)

    world = bpy.data.worlds.new("ClayWorld")
    world.use_nodes = True
    background = world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (0.93, 0.92, 0.89, 1.0)
    background.inputs["Strength"].default_value = 0.35
    bpy.context.scene.world = world


def build_camera(root: bpy.types.Collection) -> bpy.types.Object:
    cams = collection("Cameras", root)
    data = bpy.data.cameras.new("Preview")
    data.lens = 19
    data.sensor_width = 36
    data.clip_start = 0.1
    data.clip_end = 140
    obj = bpy.data.objects.new("PreviewCamera", data)
    # Rear of the hall at balcony height, centred enough to clear the columns.
    obj.location = (6.4, 14.4, 5.0)
    target = Vector((-1.4, -4.2, 1.1))
    direction = target - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cams.objects.link(obj)
    bpy.context.scene.camera = obj
    return obj


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------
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
        scene.cycles.samples = 48
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 4
    except (AttributeError, TypeError):
        scene.render.engine = "BLENDER_EEVEE"
        scene.eevee.taa_render_samples = 48

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = -0.15


def export_glb() -> Path:
    path = OUT / "sri-krishna.glb"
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

    root = collection("SRI_KRISHNA")
    mats = {key: clay_material(f"Clay_{key.title()}", rgb) for key, rgb in PALETTE.items()}
    for key, (rgb, strength) in EMISSIVE.items():
        mats[key] = glow_material(f"Glow_{key.title()}", rgb, strength)

    build_architecture(root, mats)
    build_balcony(root, mats)
    build_stage(root, mats)
    build_mandap(root, mats)
    build_carpet(root, mats)
    build_furniture(root, mats)
    build_lighting(root)
    build_camera(root)

    configure_render()

    blend_path = OUT / "sri-krishna.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    glb_path = export_glb()

    bpy.context.scene.render.filepath = str(OUT / "preview.png")
    bpy.ops.render.render(write_still=True)

    tris = 0
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            tris += sum(len(poly.vertices) - 2 for poly in obj.data.polygons)

    print("SRI KRISHNA model built")
    print(f"SRI KRISHNA objects={len(bpy.context.scene.objects)} tris={tris}")
    print(f"SRI KRISHNA blend={blend_path} bytes={blend_path.stat().st_size if blend_path.exists() else 'missing'}")
    print(f"SRI KRISHNA glb={glb_path} bytes={glb_path.stat().st_size if glb_path.exists() else 'missing'}")


if __name__ == "__main__":
    main()
