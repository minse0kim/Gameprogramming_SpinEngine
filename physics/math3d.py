"""
math3d.py
회전 계산에 쓰는 수학 함수들 (numpy만 사용)

약속
- 벡터는 numpy 배열 (3,)
- 회전 행렬 R: 물체 좌표 -> 월드 좌표  (v_world = R @ v_body)
- R의 i번째 열 = 물체의 i번째 축이 월드에서 가리키는 방향
"""
import numpy as np


def normalize(v):
    """길이를 1로 만든다 (단위벡터)"""
    length = np.linalg.norm(v)
    if length < 1e-12:
        return np.zeros(3)
    return v / length


def skew(w):
    """
    외적 행렬 [w]x
    skew(w) @ v 와 np.cross(w, v) 가 같은 값이 되도록 만든 행렬.
    외적 성분식 (wy*vz - wz*vy, wz*vx - wx*vz, wx*vy - wy*vx) 을 행렬로 쓴 것.
    """
    wx, wy, wz = w
    return np.array([[0.0, -wz, wy],
                     [wz, 0.0, -wx],
                     [-wy, wx, 0.0]])


def orthonormalize(R):
    """
    그람-슈미트 정규직교화
    계산 오차로 조금씩 찌그러진 R의 세 열을 다시 '서로 수직 + 길이 1'로 맞춘다.
    1) 1열 정규화
    2) 2열에서 1열 방향 성분(내적)을 빼고 정규화
    3) 3열 = 1열 x 2열 (외적)
    """
    c1 = normalize(R[:, 0])
    c2 = normalize(R[:, 1] - np.dot(R[:, 1], c1) * c1)
    c3 = np.cross(c1, c2)
    return np.column_stack((c1, c2, c3))


def orthonormality_error(R):
    """R이 얼마나 찌그러졌는지:  || R^T R - I ||  (0이면 완벽한 회전 행렬)"""
    return np.linalg.norm(R.T @ R - np.identity(3))


def angle_between_deg(a, b):
    """두 벡터 사이 각도(도).  내적 cos(t) = a.b / (|a||b|)"""
    c = np.dot(normalize(a), normalize(b))
    c = min(1.0, max(-1.0, c))          # 계산 오차로 1을 살짝 넘는 경우 방지
    return np.degrees(np.arccos(c))
