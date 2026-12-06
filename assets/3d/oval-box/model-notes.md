# Oval Box Arena: model notes

Reconstruction of the outdoor sports arena at Chandapura from the seven supplied
photographs and the published turf dimensions. It is published with
`accuracy="approximate"`. It is not a measured survey and must not be presented
as one.

## Files

| File | What it is |
| --- | --- |
| `oval-box.blend` | Editable Blender 5.2 project, collections for ground, turf, pitch, netting, pickleball, basketball, floodlights, buildings, benches, trees, lighting and cameras |
| `oval-box.glb` | Exported glTF 2.0 binary, 365 objects, about 9,000 triangles, 0.7 MB |
| `preview.png` | 1600 x 900 Cycles render from the preview camera |
| `../../scripts/blender/generate_oval_box.py` | The generator that produced all three |

## Dimensions

| Element | Value | Source |
| --- | --- | --- |
| Main turf | 140 x 108 ft (42.7 x 32.9 m) | Published venue specification |
| Enclosure | 40 ft (12.2 m) high | Published venue specification |
| Football pitch | 38 x 27 m with 5 m penalty areas | Scaled from the photographs |
| Cricket strip | 16 x 3 m across the middle | Scaled from the photographs |
| Pickleball courts | 3 courts, 6.1 x 13.4 m each | Scaled from the photographs and the published court count |
| Basketball court | 15 x 11 m, two hoops | Scaled from the photographs |
| Floodlights | 8 poles at 15.5 m around the turf, 4 more at the courts | Counted from the photographs |

## Layout

The main oval turf sits in the centre. The pickleball block is west of it, with
two courts side by side and the third below them. The 3x3 basketball court is
south-west of the pickleball block. The entrance, steps, pergola and container
office are south of the turf. A warehouse and boundary wall give the surrounding
context seen in the photographs. Palm trees follow the eastern and southern
edges.

## Accuracy

Confirmed by the photographs: the stadium-shaped netting enclosure, the yellow
top rail, the floodlight positions, the full-width mown stripes, the central
cricket strip and stumps, the two football goals, the blue pickleball courts,
the teal and blue basketball court, the container office and the surrounding
palms.

Approximate: exact ground levels, fence post spacing, the number of advertising
boards, the size and position of the office containers, the warehouse, the tree
positions and the surrounding terrain. The model does not include the trucks,
the unfinished apartment blocks or the wider industrial estate visible behind
the arena.

## Regenerating

```
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" ^
  --background --factory-startup --python scripts/blender/generate_oval_box.py
```

The script writes into `assets/3d/oval-box/` and prints object, triangle and
byte counts. It takes about a minute, most of it the Cycles render.
