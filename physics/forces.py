"""
forces.py
공에 작용하는 힘들. 각 함수는 힘을 계산해서 body에 더하고, 그 힘을 돌려준다.
"""
import numpy as np

GRAVITY = np.array([0.0, -9.81, 0.0])


def gravity(body):
    """중력 F = m g"""
    F = body.mass * GRAVITY
    body.apply_force(F)
    return F


def magnus(body, S):
    """
    마그누스 힘 F = S (omega_world x v)
    회전축과 진행 방향에 모두 수직인 방향으로 공이 휜다.
    S는 공 크기, 공기 밀도를 묶은 상수 (클수록 많이 휨)
    """
    F = S * np.cross(body.omega_world(), body.velocity)
    body.apply_force(F)
    return F


def drag(body, k):
    """공기 저항 F = -k |v| v  (속도 반대 방향, 속도 제곱에 비례)"""
    F = -k * np.linalg.norm(body.velocity) * body.velocity
    body.apply_force(F)
    return F
