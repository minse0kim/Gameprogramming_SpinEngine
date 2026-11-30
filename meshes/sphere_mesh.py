"""
sphere_mesh.py
공 그리기. 위도(stacks) x 경도(slices)로 나눈 사각형을 이어 붙인다.
    점 = r * (sin(phi) cos(theta), cos(phi), sin(phi) sin(theta))
    법선 = 점 / r  (중심에서 바깥 방향)
흰색/검은색 줄무늬를 칠해서 공이 도는 게 보이게 한다.
"""
import math
from OpenGL.GL import *


def sphere_point(phi, theta):
    return (math.sin(phi) * math.cos(theta), math.cos(phi), math.sin(phi) * math.sin(theta))


class SphereMesh:
    def __init__(self, radius, stacks=14, slices=20):
        self.radius = radius
        self.stacks = stacks
        self.slices = slices

    def draw(self):
        r = self.radius
        for i in range(self.stacks):
            phi1 = math.pi * i / self.stacks
            phi2 = math.pi * (i + 1) / self.stacks
            glBegin(GL_QUADS)
            for j in range(self.slices):
                theta1 = 2 * math.pi * j / self.slices
                theta2 = 2 * math.pi * (j + 1) / self.slices
                # 경도 방향으로 줄무늬 8개 (흰색, 검은색 번갈아)
                if (j * 8 // self.slices) % 2 == 0:
                    glColor3f(0.95, 0.95, 0.95)
                else:
                    glColor3f(0.15, 0.15, 0.18)
                for phi, theta in [(phi1, theta1), (phi2, theta1), (phi2, theta2), (phi1, theta2)]:
                    n = sphere_point(phi, theta)
                    glNormal3fv(n)
                    glVertex3f(n[0] * r, n[1] * r, n[2] * r)
            glEnd()
