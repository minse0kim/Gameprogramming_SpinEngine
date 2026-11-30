"""
collision.py
공(구)과 움직이지 않는 바닥(평면), 벽(상자) 사이의 충돌.

감지
  구-평면: 거리 = n.(c - p),  겹친 깊이 = r - 거리
  구-상자: 상자 안에서 공 중심과 가장 가까운 점 q = clamp(c, 상자 최소, 상자 최대)
           |c - q| < r 이면 충돌,  법선 n = (c - q) / |c - q|
반응 (충격량)
  1) 법선 방향: 강의의 반사 공식  v = v - (1 + e)(v.n) n
  2) 마찰: 접촉점이 미끄러지는 반대 방향으로 충격량 J를 준다 (쿨롱 마찰 |J| <= mu * 법선 충격량)
     접촉점에 힘이 생기므로 토크 r x J 가 생겨서 공의 회전이 바뀐다
"""
import numpy as np


class Plane:
    """바닥처럼 무한히 넓은 평면.  point를 지나고 normal 방향이 바깥"""
    def __init__(self, point, normal, e=0.6, mu=0.5, name="floor"):
        self.point = np.array(point, dtype=float)
        self.normal = np.array(normal, dtype=float)
        self.e = e          # 반발 계수
        self.mu = mu        # 마찰 계수
        self.name = name


class Box:
    """축에 나란한 상자 (AABB). 벽, 장애물용.  half = 각 방향 반 길이"""
    def __init__(self, center, half, e=0.5, mu=0.4, name="box"):
        self.center = np.array(center, dtype=float)
        self.half = np.array(half, dtype=float)
        self.e = e
        self.mu = mu
        self.name = name


def sphere_plane(ball, plane):
    """충돌하면 (법선, 겹친 깊이), 아니면 None"""
    dist = np.dot(plane.normal, ball.position - plane.point)
    depth = ball.radius - dist
    if depth > 0:
        return plane.normal, depth
    return None


def sphere_box(ball, box):
    """충돌하면 (법선, 겹친 깊이), 아니면 None"""
    c = ball.position
    q = np.clip(c, box.center - box.half, box.center + box.half)   # 상자 위 가장 가까운 점
    d = c - q
    dist = np.linalg.norm(d)
    if 0 < dist < ball.radius:
        return d / dist, ball.radius - dist
    return None


def bounce(ball, normal, depth, e, mu):
    """겹친 만큼 밀어내고, 다가오는 중이면 반사 + 마찰 충격량을 준다"""
    ball.position = ball.position + normal * depth
    vn = np.dot(ball.velocity, normal)
    if vn >= 0:                 # 이미 멀어지는 중
        return
    if -vn < 0.4:               # 아주 느리면 튀지 않게 (바닥에 가만히 놓이도록)
        e = 0.0

    # 1) 법선 방향 반사.  충격량 크기 jn = m * (속도 변화량)
    jn = -(1 + e) * vn * ball.mass
    ball.velocity = ball.velocity + (jn / ball.mass) * normal

    # 2) 마찰 충격량
    r = -normal * ball.radius                                   # 공 중심 -> 접촉점
    v_contact = ball.velocity + np.cross(ball.omega_world(), r) # 접촉점 속도 = v + omega x r
    v_slide = v_contact - np.dot(v_contact, normal) * normal    # 미끄러지는 성분 (바닥과 나란한 방향)
    slide_speed = np.linalg.norm(v_slide)
    if slide_speed < 1e-9:
        return

    I = ball.inertia[0]          # 공은 세 축 관성이 같다
    # 충격량 J를 주면 접촉점 속도는 J * (1/m + r^2/I) 만큼 바뀐다
    # -> 미끄러짐을 딱 멈추는 크기 = slide_speed / (1/m + r^2/I)
    jt = slide_speed / (1 / ball.mass + ball.radius ** 2 / I)
    jt = min(jt, mu * jn)                                       # 쿨롱 마찰 한계
    J = -jt * v_slide / slide_speed                             # 미끄러지는 반대 방향

    ball.velocity = ball.velocity + J / ball.mass               # 이동: v += J / m
    omega_world = ball.omega_world() + np.cross(r, J) / I       # 회전: omega += (r x J) / I  (충격량 토크)
    ball.omega = ball.R.T @ omega_world                         # 물체 좌표로 바꿔 저장
