# Sri Krishna Convention Center: model notes

Conceptual reconstruction of the main convention hall at Sri Krishna Convention
Center, Attibele. It is built from the five supplied photographs and from assumed
dimensions. It is not a surveyed replica and must not be presented as one.

## Files

| File | What it is |
| --- | --- |
| `sri-krishna.blend` | Editable Blender 5.2 project, collections for architecture, balcony, stage, mandap, carpet, furniture, lighting and cameras |
| `sri-krishna.glb` | Exported glTF 2.0 binary, 57 meshes, 13 materials, 32,364 triangles, 1.6 MB |
| `preview.png` | 1600 x 900 Cycles clay render from the preview camera |
| `../../scripts/blender/generate_sri_krishna.py` | The generator that produced all three |

## Regenerating

```
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" ^
  --background --factory-startup --python scripts/blender/generate_sri_krishna.py
```

The script writes into `assets/3d/sri-krishna/` and prints object, triangle and
byte counts. It takes about a minute and a half, most of it the Cycles render. If
Blender is not on `PATH`, use the full path above.

## Geometry

Units are metres, Z up in Blender, and the glTF export converts to Y up.

| Element | Built as |
| --- | --- |
| Hall | 30.0 m deep, 22.0 m wide, 7.0 m to the ceiling soffit |
| Floor | Single slab, top face at z = 0 |
| Walls | 0.3 m thick, openings cut by rectangle splitting rather than booleans |
| Windows | 2.0 x 1.8 m upper windows at a 3.9 m sill, six per long wall, plus a side door |
| Ceiling | Slab, beam grid and a raised central coffer with green and violet cove strips |
| Columns | Six 0.5 m gold columns at x = +/-9.6, y = -6 / 2 / 10 |
| Stage | 16.0 x 5.0 m platform, 0.9 m high, three treads, red and gold backdrop |
| Mandap | 4.8 m raised platform with a four-post canopy and a maroon drape |
| Balcony | 2.9 m deep slab on the east wall with a gold baluster railing |
| Carpet | Red aisle, cross aisle, stage apron and mandap surround |
| Seating | 18 rows of 10 gold chairs in two blocks, facing the stage |
| Tables | Two 2.2 m rear tables for registration and gifts |

Every element is a named object inside a collection, so a human can move, delete or
re-proportion it in Blender without touching the script.

## Materials

Thirteen flat clay materials, no textures and no image maps: floor, carpet, wall,
ceiling, column, stage, drape, seat, table, fixture, marble, green and warm white
emission for the cove lights and chandeliers. Roughness is 0.9 to keep the surfaces
matte. Gold seats, red carpet, cream walls and a red and gold stage follow the
photographs.

## Lighting

Cycles, 48 samples with denoising, a key area light over the mandap, fill lights on
both sides and at the rear, a stage wash, two long ceiling-wash uplights, and a
neutral world at 0.35 strength. AgX with medium-high contrast, exposure -0.15.

The GLB carries no lights and no camera, so the web viewer lights the model itself.

## What is assumed, not measured

Every dimension, the column grid, the balcony extent, the seating layout and the
rear tables are estimates chosen to fit the reported capacity of 1,000 floating and
500 seated. The photographs establish the venue's identity, the central mandap, the
yellow chairs, the red carpet, the stage backdrop, the right-side balcony, the
chandeliers and the upper windows. They do not establish any measurement.

## Publishing rules

The model ships as a development prototype, accuracy `conceptual`. The customer UI
labels the result as a conceptual reconstruction wherever it appears. Replacing it
with a measured model should raise the accuracy value through the Super Admin panel
at the same time as the new file is uploaded.
