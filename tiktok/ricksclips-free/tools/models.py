"""Low-poly hero props as GLB, built in code with trimesh (stand-in for image-to-3D).
usage: python3 models.py <library_dir>
"""
import os, sys
import numpy as np
import trimesh
from trimesh.creation import box, cylinder, cone

parts = []


def add(m, col, at=(0, 0, 0), rot=None):
    if rot is not None: m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(rot[1]), rot[0]))
    m.apply_translation(at); m.visual.face_colors = list(col) + [255]; parts.append(m)


def flush(path):
    global parts
    scene = trimesh.Scene(); [scene.add_geometry(p) for p in parts]
    scene.export(path); parts = []


def prism(w, h, d):
    """Gable roof: triangle w x h extruded d along z, base at y=0."""
    v = np.array([[-w / 2, 0, -d / 2], [w / 2, 0, -d / 2], [0, h, -d / 2], [-w / 2, 0, d / 2], [w / 2, 0, d / 2], [0, h, d / 2]])
    f = [[0, 2, 1], [3, 4, 5], [0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4], [2, 0, 3], [2, 3, 5]]
    return trimesh.Trimesh(v, f)


WOOD, WOOD_D, WOOD_L = (150, 98, 58), (104, 64, 42), (184, 130, 80)
RED, GOLD, STONE, STONE_D, ROOF = (176, 52, 48), (222, 176, 62), (198, 160, 150), (150, 112, 116), (168, 76, 56)


def stage():
    # 6 wide, 4 deep, 1 high platform on posts, with steps, a back rail and two banner poles
    add(box([6.0, 0.18, 4.0]), WOOD_L, (0, 1.0, 0))
    for i in range(7): add(box([0.03, 0.02, 4.0]), WOOD_D, (-3 + i, 1.1, 0))           # plank seams
    add(box([6.0, 0.9, 0.08]), WOOD, (0, 0.47, 2.0))                                     # front skirt
    for x in (-2.9, -1, 1, 2.9):
        for z in (-1.9, 1.9): add(box([0.22, 1.0, 0.22]), WOOD_D, (x, 0.5, z))
    for i in range(3): add(box([1.2, 0.3, 0.45]), WOOD, (2.2, 0.15 + i * 0.3, 2.45 - i * 0.45 + 0.45 * 0))
    for i, x in enumerate(np.linspace(-2.6, 2.6, 6)): add(box([0.09, 0.8, 0.09]), WOOD_D, (x, 1.5, -1.9))
    add(box([5.6, 0.12, 0.14]), WOOD, (0, 1.9, -1.9))
    for x in (-3.1, 3.1):
        add(cylinder(0.07, 4.2, 8), WOOD_D, (x, 2.1, -1.9), ((1, 0, 0), 90))
        add(box([0.05, 1.3, 0.75]), RED if x < 0 else GOLD, (x, 3.5, -1.5))                 # pennants
    add(box([6.3, 0.35, 0.05]), RED, (0, 0.82, 2.05))                                     # bunting band
    for i, x in enumerate(np.linspace(-2.8, 2.8, 8)): add(cone(0.22, 0.45, 3), GOLD if i % 2 else RED, (x, 0.42, 2.07), ((1, 0, 0), 180))


def chapel():
    add(box([3.2, 2.6, 4.2]), STONE, (0, 1.3, 0))
    roof = prism(3.8, 1.9, 4.6); add(roof, ROOF, (0, 2.6, 0))
    add(box([1.0, 1.7, 0.1]), (70, 44, 50), (0, 0.85, 2.12))                             # door
    add(box([1.3, 0.25, 0.14]), STONE_D, (0, 1.82, 2.12))
    add(box([1.0, 1.0, 1.0]), STONE_D, (0, 4.9, 1.6)); add(cone(0.75, 1.3, 4), ROOF, (0, 5.4, 1.6), ((0, 1, 0), 45))
    add(box([0.12, 0.9, 0.12]), GOLD, (0, 6.95, 1.6)); add(box([0.5, 0.12, 0.12]), GOLD, (0, 7.15, 1.6))
    for x in (-1.0, 1.0): add(box([0.35, 0.7, 0.08]), (90, 120, 190), (x, 1.6, 2.12))   # windows


def spire():
    # a tall gothic cathedral front with one spire, for the far set
    add(box([9, 14, 4]), STONE, (0, 7, 0))
    add(cone(1.6, 2.6, 3), STONE_D, (0, 14.0, 2.05), ((1, 0, 0), 0))
    add(cylinder(1.6, 0.25, 24), (220, 190, 200), (0, 9, 2.02), ((1, 0, 0), 90))          # rose window
    add(cylinder(1.2, 0.3, 24), (120, 110, 180), (0, 9, 2.1), ((1, 0, 0), 90))
    add(box([3.2, 9, 3.2]), STONE, (-2.6, 18.5, 0))
    add(cone(1.9, 12, 8), STONE_D, (-2.6, 23, 0))
    for x in (-3.2, 0, 3.2): add(box([1.4, 3.2, 0.2]), (80, 54, 64), (x, 1.6, 2.05))


UP = ((1, 0, 0), 90)   # trimesh cylinders run along z: stand them up


def vat():
    # a 7 m porter vat: wooden staves held by iron hoops, on a low plinth
    add(cylinder(2.3, 0.4, 24), STONE_D, (0, 0.2, 0), UP)
    add(cylinder(2.2, 6.6, 28), WOOD, (0, 3.7, 0), UP)
    for i in range(14):
        a = i / 14 * 2 * np.pi; add(box([0.06, 6.6, 0.06]), WOOD_D, (2.21 * np.cos(a), 3.7, 2.21 * np.sin(a)))
    for y in (1.0, 2.2, 3.4, 4.6, 5.8, 6.8):
        add(cylinder(2.27, 0.16, 28), (58, 50, 60), (0, y, 0), UP)
    add(cylinder(2.25, 0.12, 28), WOOD_D, (0, 7.05, 0), UP)
    add(box([0.3, 7.6, 0.3]), WOOD_D, (2.6, 3.8, 0.6)); add(box([0.3, 0.3, 2.0]), WOOD_D, (2.6, 7.4, 0.0))   # ladder post


if __name__ == "__main__":
    out = os.path.join(sys.argv[1], "models"); os.makedirs(out, exist_ok=True)
    stage(); flush(os.path.join(out, "stage.glb"))
    chapel(); flush(os.path.join(out, "chapel.glb"))
    spire(); flush(os.path.join(out, "cathedral.glb"))
    vat(); flush(os.path.join(out, "vat.glb"))
    print(sorted(os.listdir(out)))
