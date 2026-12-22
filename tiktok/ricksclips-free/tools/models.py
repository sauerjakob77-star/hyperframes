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


def rot(m, axis, deg):
    m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(deg), axis)); return m


def sewer():
    # a stone canal wall with an arched sewer mouth and a dark water channel in front
    BRICK, DARK, WATER = (176, 98, 74), (30, 22, 34), (52, 70, 66)
    add(box([11, 3.8, 1.0]), BRICK, (0, 1.9, 0))
    add(box([11.4, 0.3, 1.3]), STONE_D, (0, 3.95, 0))
    add(cylinder(1.55, 0.12, 28), STONE, (0, 1.6, 0.53), ((1, 0, 0), 0))
    add(cylinder(1.2, 0.14, 28), DARK, (0, 1.6, 0.58), ((1, 0, 0), 0))
    add(box([2.4, 1.6, 0.14]), DARK, (0, 0.8, 0.58))
    for x in (-1.37, 1.37): add(box([0.32, 1.6, 0.12]), STONE, (x, 0.8, 0.53))
    add(box([2.6, 0.06, 7]), WATER, (0, 0.03, 4.0))
    for x in (-1.45, 1.45): add(box([0.3, 0.18, 7]), STONE_D, (x, 0.09, 4.0))


def desk():
    # the bounty office table: top, legs, a ledger and a coin tray
    add(box([2.6, 0.12, 1.2]), WOOD, (0, 1.0, 0))
    for x in (-1.15, 1.15):
        for z in (-0.5, 0.5): add(box([0.12, 1.0, 0.12]), WOOD_D, (x, 0.5, z))
    add(box([0.9, 0.08, 0.6]), (240, 232, 214), (-0.6, 1.1, 0.0)); add(box([0.02, 0.09, 0.6]), (120, 90, 80), (-0.6, 1.11, 0.0))
    add(box([0.7, 0.1, 0.45]), (110, 70, 50), (0.65, 1.11, 0.1))
    for i in range(5): add(cylinder(0.07, 0.03, 12), GOLD, (0.5 + 0.07 * i, 1.18, 0.1 + 0.04 * (i % 2)), UP)


def pen():
    # a ramshackle wooden rat pen: posts, rails and a little shed roof
    for x in np.linspace(-2.2, 2.2, 6):
        for z in (-1.6, 1.6): add(box([0.14, 1.1, 0.14]), WOOD_D, (x, 0.55, z))
    for z in np.linspace(-1.6, 1.6, 4):
        for x in (-2.2, 2.2): add(box([0.14, 1.1, 0.14]), WOOD_D, (x, 0.55, z))
    for y in (0.35, 0.85):
        for z in (-1.6, 1.6): add(box([4.5, 0.12, 0.06]), WOOD, (0, y, z))
        for x in (-2.2, 2.2): add(box([0.06, 0.12, 3.3]), WOOD, (x, y, 0))
    add(box([4.6, 0.05, 3.4]), (120, 92, 60), (0, 0.03, 0))


def palm():
    for i in range(7): add(cylinder(0.2 - 0.012 * i, 0.78, 10), (122, 92, 64) if i % 2 else (104, 78, 56), (0.05 * i * i * 0.2, 0.39 + 0.78 * i, 0), UP)
    top = (0.05 * 36 * 0.2, 5.5, 0)
    for k in range(8):
        f = box([2.6, 0.06, 0.55]); f.apply_translation((1.3, 0, 0))
        rot(f, (0, 0, 1), -28 - 6 * (k % 2)); rot(f, (0, 1, 0), k * 45 + 10)
        add(f, (70, 132, 74) if k % 2 else (92, 154, 82), top)


def barn():
    BARN, TRIM = (168, 58, 48), (240, 232, 214)
    add(box([7, 4.2, 6]), BARN, (0, 2.1, 0))
    add(prism(7.6, 2.6, 6.4), (84, 70, 74), (0, 4.2, 0))
    add(box([2.6, 3.0, 0.08]), (120, 40, 36), (0, 1.5, 3.02))
    for dx in (-1.3, 1.3, 0): add(box([0.14, 3.0, 0.1]), TRIM, (dx, 1.5, 3.06))
    add(box([2.6, 0.14, 0.1]), TRIM, (0, 3.0, 3.06))
    add(box([1.0, 1.0, 0.08]), TRIM, (0, 4.8, 3.04))
    add(box([0.8, 0.8, 0.1]), (60, 44, 50), (0, 4.8, 3.06))


def kettle():
    # soap kettle: black cauldron on a fire
    add(cylinder(0.75, 0.9, 20), (52, 48, 56), (0, 0.95, 0), UP)
    add(cylinder(0.82, 0.12, 20), (40, 36, 44), (0, 1.42, 0), UP)
    add(cylinder(0.62, 0.05, 20), (230, 222, 190), (0, 1.46, 0), UP)
    for k in range(3):
        a = k / 3 * 2 * np.pi; add(box([0.1, 0.6, 0.1]), (40, 36, 44), (0.6 * np.cos(a), 0.3, 0.6 * np.sin(a)))
    for k in range(6):
        a = k / 6 * 2 * np.pi; add(box([0.9, 0.12, 0.14]), WOOD_D, (0.25 * np.cos(a), 0.08, 0.25 * np.sin(a)), ((0, 1, 0), np.degrees(a)))
    for k, (dx, dz, h) in enumerate(((0, 0, 0.55), (0.18, 0.1, 0.4), (-0.18, -0.08, 0.42))):
        add(cone(0.2, h, 8), (248, 150, 50) if k else (250, 200, 80), (dx, 0.15 + h / 2, dz), ((1, 0, 0), -90))


def microscope():
    BR, DK = (196, 156, 64), (60, 52, 62)
    add(box([0.5, 0.08, 0.4]), DK, (0, 0.04, 0))
    add(box([0.12, 0.7, 0.12]), DK, (-0.12, 0.4, -0.1))
    add(box([0.32, 0.04, 0.3]), DK, (0.04, 0.32, 0))
    add(cylinder(0.07, 0.5, 14), BR, (0.04, 0.68, 0.0), ((1, 0, 0), 90))
    add(cylinder(0.09, 0.12, 14), DK, (0.04, 0.96, 0.0), UP)
    add(box([0.16, 0.02, 0.12]), (200, 70, 76), (0.04, 0.35, 0))


def fence():
    for x in np.linspace(-5, 5, 6): add(box([0.16, 1.2, 0.16]), WOOD_D, (x, 0.6, 0))
    for y in (0.45, 0.95): add(box([10.3, 0.12, 0.06]), WOOD, (0, y, 0))


def chateau():
    CREAM, SLATE, WIN = (232, 218, 188), (92, 104, 132), (70, 84, 130)
    add(box([14, 6, 5]), CREAM, (0, 3, 0))
    add(prism(14.4, 3.0, 5.4), SLATE, (0, 6, 0), ((0, 1, 0), 0))
    for x in (-8.2, 8.2):
        add(box([3.4, 8, 3.4]), CREAM, (x, 4, 0.4)); add(cone(2.6, 3.6, 4), SLATE, (x, 9.8, 0.4), ((1, 0, 0), -90))
    for row, y in enumerate((1.6, 4.2)):
        for x in np.linspace(-5.4, 5.4, 7):
            if row == 0 and abs(x) < 0.1: continue
            add(box([0.9, 1.5, 0.08]), WIN, (x, y, 2.52))
    add(box([1.6, 2.6, 0.1]), (96, 60, 52), (0, 1.3, 2.53))
    add(box([16, 0.3, 1.6]), STONE_D, (0, 0.15, 3.2))


if __name__ == "__main__":
    out = os.path.join(sys.argv[1], "models"); os.makedirs(out, exist_ok=True)
    stage(); flush(os.path.join(out, "stage.glb"))
    chapel(); flush(os.path.join(out, "chapel.glb"))
    spire(); flush(os.path.join(out, "cathedral.glb"))
    vat(); flush(os.path.join(out, "vat.glb"))
    sewer(); flush(os.path.join(out, "sewer.glb"))
    desk(); flush(os.path.join(out, "desk.glb"))
    pen(); flush(os.path.join(out, "pen.glb"))
    palm(); flush(os.path.join(out, "palm.glb"))
    barn(); flush(os.path.join(out, "barn.glb"))
    kettle(); flush(os.path.join(out, "kettle.glb"))
    microscope(); flush(os.path.join(out, "microscope.glb"))
    fence(); flush(os.path.join(out, "fence.glb"))
    chateau(); flush(os.path.join(out, "chateau.glb"))
    print(sorted(os.listdir(out)))
