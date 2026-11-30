"""
thandle.py
T자 손잡이 모양. inertia.t_handle()이 준 치수를 그대로 써서
보이는 모양과 물리 관성이 같게 한다. 손잡이 끝에 빨간 큐브를 달아 뒤집힘이 잘 보이게 한다.
"""
from meshes.box_mesh import BoxMesh


def make_thandle_mesh(shapes):
    bar, stem = shapes
    sx, sy, sz = stem["size"]
    tip = sx * 1.6                                         # 빨간 큐브 한 변
    cx, cy, cz = stem["center"]
    boxes = [
        {"size": bar["size"], "center": bar["center"], "color": (0.78, 0.80, 0.84)},
        {"size": stem["size"], "center": stem["center"], "color": (0.45, 0.50, 0.58)},
        {"size": (tip, tip, tip), "center": (cx, cy + sy / 2 + tip / 2, cz), "color": (0.90, 0.20, 0.15)},
    ]
    return BoxMesh(boxes)
