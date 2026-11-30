"""
inertia.py
모양별 관성 모멘트 (Ix, Iy, Iz)
관성 모멘트 = 그 축으로 돌리기 어려운 정도
"""
import numpy as np


def box(mass, a, b, c):
    """직육면체 (x 길이 a, y 길이 b, z 길이 c):  I = m/12 * (b^2+c^2, a^2+c^2, a^2+b^2)"""
    return mass / 12.0 * np.array([b * b + c * c, a * a + c * c, a * a + b * b])


def hollow_sphere(mass, r):
    """속이 빈 공 (축구공):  I = 2/3 m r^2  (세 축 모두 같음)"""
    v = 2.0 / 3.0 * mass * r * r
    return np.array([v, v, v])


def t_handle():
    """
    T자 손잡이 = 가로 막대(x 방향) + 세로 손잡이(+y 방향)
    두 조각을 합칠 때 '평행축 정리'를 쓴다:
        I = I_조각 + m * d^2      (d = 조각 중심에서 회전축까지 거리)

    반환: 질량, 관성 (Ix, Iy, Iz), 그리기용 조각 정보
    이 모양은 Ix < Iy < Iz 라서 y축(손잡이 방향)이 중간 축이다.
    """
    bar_m, bar_len = 1.0, 2.0
    stem_m, stem_len = 0.6, 1.2
    thick = 0.15
    M = bar_m + stem_m

    # 조각 중심 위치 (y값만 다름)
    bar_y = 0.0
    stem_y = thick / 2 + stem_len / 2
    # 전체 무게중심
    cm_y = (bar_m * bar_y + stem_m * stem_y) / M

    # 각 조각의 자기 중심 기준 관성
    I_bar = box(bar_m, bar_len, thick, thick)
    I_stem = box(stem_m, thick, stem_len, thick)

    # 평행축 정리: 무게중심에서 y 방향으로 d 떨어져 있으면 x축, z축 관성에 m d^2 이 더해진다
    d_bar = bar_y - cm_y
    d_stem = stem_y - cm_y
    I = I_bar + I_stem
    I[0] += bar_m * d_bar ** 2 + stem_m * d_stem ** 2
    I[2] += bar_m * d_bar ** 2 + stem_m * d_stem ** 2

    # 그리기용: 무게중심을 원점으로 옮긴 조각 위치
    shapes = [
        {"size": (bar_len, thick, thick), "center": (0.0, d_bar, 0.0)},
        {"size": (thick, stem_len, thick), "center": (0.0, d_stem, 0.0)},
    ]
    return M, I, shapes
