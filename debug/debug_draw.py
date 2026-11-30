"""
debug_draw.py
월드 좌표 기준으로 선·화살표를 그리는 디버그 도구.
물리 값(각운동량 L, 각속도 omega, 물체 축)을 눈으로 확인할 때 쓴다.
"""
import numpy as np
from OpenGL.GL import *


def begin_world(camera):
    """모델 행렬 없이 카메라(뷰) 행렬만 적용 -> 월드 좌표 그대로 그리기"""
    glPushMatrix()
    glLoadMatrixf(camera.get_VM())
    glDisable(GL_LIGHTING)


def end_world():
    glEnable(GL_LIGHTING)
    glPopMatrix()


def line(a, b, color, width=2.0):
    glLineWidth(width)
    glColor3fv(color)
    glBegin(GL_LINES)
    glVertex3fv(a)
    glVertex3fv(b)
    glEnd()


def arrow(origin, vec, color, width=3.0, head=0.15):
    """origin에서 vec 방향 화살표. 머리는 vec에 수직인 두 짧은 선."""
    o = np.array(origin, dtype=float)
    v = np.array(vec, dtype=float)
    tip = o + v
    line(o, tip, color, width)
    n = np.linalg.norm(v)
    if n < 1e-9:
        return
    d = v / n
    side = np.cross(d, (0.0, 1.0, 0.0))
    if np.linalg.norm(side) < 1e-6:
        side = np.cross(d, (1.0, 0.0, 0.0))
    side = side / np.linalg.norm(side)
    back = tip - d * head * 2
    line(tip, back + side * head, color, width)
    line(tip, back - side * head, color, width)


def axes(length=1.0, origin=(0, 0, 0)):
    """월드 x(빨강) y(초록) z(파랑) 축"""
    o = np.array(origin, dtype=float)
    line(o, o + (length, 0, 0), (0.85, 0.25, 0.25), 1.5)
    line(o, o + (0, length, 0), (0.25, 0.70, 0.30), 1.5)
    line(o, o + (0, 0, length), (0.25, 0.40, 0.85), 1.5)


def polyline(points, color, width=2.0):
    if len(points) < 2:
        return
    glLineWidth(width)
    glColor3fv(color)
    glBegin(GL_LINE_STRIP)
    for p in points:
        glVertex3fv(p)
    glEnd()

