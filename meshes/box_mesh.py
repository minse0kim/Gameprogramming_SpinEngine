"""
box_mesh.py
직육면체 여러 개로 된 모양을 그린다.
boxes = [{"size": (가로, 세로, 깊이), "center": (x, y, z), "color": (r, g, b)}, ...]
좌표는 물체 좌표 (무게중심이 원점). 위치와 회전은 Transform이 맡는다.
"""
from OpenGL.GL import *

# 상자의 6면: (법선, 네 꼭짓점의 부호)
FACES = [
    ((1, 0, 0), [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)]),
    ((-1, 0, 0), [(-1, -1, 1), (-1, 1, 1), (-1, 1, -1), (-1, -1, -1)]),
    ((0, 1, 0), [(-1, 1, -1), (-1, 1, 1), (1, 1, 1), (1, 1, -1)]),
    ((0, -1, 0), [(-1, -1, 1), (-1, -1, -1), (1, -1, -1), (1, -1, 1)]),
    ((0, 0, 1), [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]),
    ((0, 0, -1), [(1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)]),
]


def corner(box, sign):
    sx, sy, sz = box["size"]
    cx, cy, cz = box["center"]
    return (cx + sign[0] * sx / 2, cy + sign[1] * sy / 2, cz + sign[2] * sz / 2)


class BoxMesh:
    def __init__(self, boxes, outline=True):
        self.boxes = boxes
        self.outline = outline

    def draw(self):
        # 면 (조명 적용, 법선 필요)
        for box in self.boxes:
            glColor3fv(box["color"])
            glBegin(GL_QUADS)
            for normal, corners in FACES:
                glNormal3fv(normal)
                for s in corners:
                    glVertex3fv(corner(box, s))
            glEnd()
        # 테두리 (조명 끄고 검은 선)
        if self.outline:
            glDisable(GL_LIGHTING)
            glColor3f(0.1, 0.1, 0.1)
            for box in self.boxes:
                for normal, corners in FACES:
                    glBegin(GL_LINE_LOOP)
                    for s in corners:
                        glVertex3fv(corner(box, s))
                    glEnd()
            glEnable(GL_LIGHTING)
