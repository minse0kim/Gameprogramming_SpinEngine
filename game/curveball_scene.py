"""
curveball_scene.py
장면 2: 마그누스 커브볼 (프리킥)
공에 회전을 줘서 차고, 수비벽을 피해 뒤쪽 판의 과녁을 맞힌다.

조작
  ← / →   : 차는 방향 (좌우)          ↑ / ↓ : 차는 각도 (위아래)
  [ / ]   : 세기
  Z / X   : 옆 회전 (Z = 왼쪽으로 휨, X = 오른쪽으로 휨)
  C / V   : 위아래 회전 (C = 탑스핀: 떨어짐, V = 백스핀: 떠오름)
  0       : 회전 없애기
  SPACE   : 차기
  F       : 마그누스 힘 켜기/끄기 (끄면 회전을 줘도 안 휨)
  T       : 공기 저항 켜기/끄기
  R       : 공 다시 놓기

화면
  회색 화살표: 차는 방향    주황 화살표: 공의 회전(omega)    보라 화살표: 마그누스 힘
  주황 선: 공이 날아간 길

공 값 (축구공과 비슷하게): 질량 0.43 kg, 반지름 0.11 m, 속 빈 공 관성 2/3 m r^2
마그누스 상수 S = 0.0025, 공기 저항 k = 0.0057
"""
import math
import numpy as np
import pygame

from engine.Object import Object
from engine.Transform import Transform
from meshes.box_mesh import BoxMesh
from meshes.sphere_mesh import SphereMesh
from physics import inertia, forces
from physics.rigidbody import RigidBody
from physics.world import PhysicsWorld
from physics.collision import Plane, Box
from debug import debug_draw as dd

BALL_MASS = 0.43
BALL_R = 0.11
MAGNUS_S = 0.0025
DRAG_K = 0.0057

BOARD_CENTER, BOARD_HALF = (0.0, 2.5, -20.2), (6.0, 2.5, 0.2)     # 과녁 판 (앞면 z = -20)
WALL_CENTER, WALL_HALF = (-0.9, 0.9, -9.15), (1.5, 0.9, 0.25)     # 수비벽
TARGET = (-1.6, 1.3)                                                # 과녁 중심 (x, y)


def make_ball(yaw, pitch, power, side, back):
    """
    차는 값으로 공 강체를 만든다. (실험 3에서도 이 함수를 쓴다)
    yaw: 좌우 각도(도, +면 오른쪽), pitch: 위 각도(도), power: 속력(m/s)
    side: 옆 회전 (+면 오른쪽으로 휨), back: 백스핀 (+면 떠오름)
    """
    y = math.radians(yaw)
    p = math.radians(pitch)
    velocity = power * np.array([math.sin(y) * math.cos(p), math.sin(p), -math.cos(y) * math.cos(p)])
    # 처음엔 R = 단위행렬이라 물체 좌표 = 월드 좌표.
    # omega_y < 0 이면 (omega x v)의 x가 + -> 오른쪽으로 휨,  omega_x > 0 이면 위로 뜸
    omega = (back, -side, 0.0)
    return RigidBody(BALL_MASS, inertia.hollow_sphere(BALL_MASS, BALL_R), omega=omega,
                     position=(0.0, BALL_R, 0.0), velocity=velocity, radius=BALL_R)


class CurveballScene:
    # 카메라: 공 뒤쪽 높은 곳 (-0.5, 8, 9)에서 내려다봄
    camera_pose = ((0.5, -8.0, -9.0), 21.5, 0.0)

    def __init__(self):
        self.yaw, self.pitch, self.power = 0.0, 18.0, 22.0
        self.side, self.back = 0.0, 0.0
        self.magnus_on = True
        self.drag_on = True
        self.score = 0
        self.shots = 0
        self.message = "조준하고 SPACE로 차기"
        self.trail = []
        self.make_world()

    # ---------- 장면 만들기 ----------
    def make_world(self):
        self.world = PhysicsWorld()
        self.world.forces.append(self.apply_forces)
        self.world.planes.append(Plane((0, 0, 0), (0, 1, 0), e=0.6, mu=0.5, name="floor"))
        self.world.boxes.append(Box(BOARD_CENTER, BOARD_HALF, e=0.5, mu=0.4, name="board"))
        self.world.boxes.append(Box(WALL_CENTER, WALL_HALF, e=0.4, mu=0.4, name="wall"))

        ground = Object("Ground")
        ground.add_component(Transform())
        ground.add_component(BoxMesh([{"size": (60, 0.05, 60), "center": (0, -0.025, -10),
                                       "color": (0.52, 0.64, 0.50)}], outline=False))

        board = Object("Board")
        board.add_component(Transform())
        board.add_component(BoxMesh([{"size": (12, 5, 0.4), "center": BOARD_CENTER, "color": (0.86, 0.87, 0.89)}]))

        # 수비벽: 사람 4명 (상자 4개로 그림)
        people = []
        for i in range(4):
            x = WALL_CENTER[0] - 1.5 + 0.75 * (i + 0.5)
            people.append({"size": (0.68, 1.8, 0.5), "center": (x, 0.9, WALL_CENTER[2]), "color": (0.30, 0.32, 0.36)})
        wall = Object("Wall")
        wall.add_component(Transform())
        wall.add_component(BoxMesh(people))

        # 공 = Transform + SphereMesh + RigidBody
        self.ball = make_ball(0, 0, 0, 0, 0)
        ball_obj = Object("Ball")
        transform = ball_obj.add_component(Transform())
        ball_obj.add_component(SphereMesh(BALL_R))
        ball_obj.add_component(self.ball)
        self.world.add(self.ball, transform)

        self.objects = [ground, board, wall, ball_obj]
        self.put_ball()

    def apply_forces(self, body):
        """월드가 매 스텝 부르는 힘 함수"""
        forces.gravity(body)
        if self.magnus_on:
            forces.magnus(body, MAGNUS_S)
        if self.drag_on:
            forces.drag(body, DRAG_K)

    def put_ball(self):
        """공을 처음 자리에 놓고 조준 상태로"""
        self.state = "aim"
        self.ball.position = np.array([0.0, BALL_R, 0.0])
        self.ball.velocity = np.zeros(3)
        self.ball.omega = np.zeros(3)
        self.ball.R = np.identity(3)
        self.world.paused = True
        self.world.sync()

    def shoot(self):
        if self.state != "aim":
            return
        new = make_ball(self.yaw, self.pitch, self.power, self.side, self.back)
        self.ball.velocity = new.velocity
        self.ball.omega = new.omega
        self.state = "flying"
        self.flight_time = 0.0
        self.hit = False
        self.trail = [self.ball.position.copy()]
        self.shots += 1
        self.message = "날아가는 중..."
        self.world.paused = False

    # ---------- 입력 ----------
    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_SPACE:
            self.shoot()
        elif event.key == pygame.K_r:
            self.put_ball()
        elif event.key == pygame.K_f:
            self.magnus_on = not self.magnus_on
        elif event.key == pygame.K_t:
            self.drag_on = not self.drag_on
        elif event.key == pygame.K_0:
            self.side, self.back = 0.0, 0.0
        elif event.key == pygame.K_LEFTBRACKET:
            self.power = max(8.0, self.power - 1.0)
        elif event.key == pygame.K_RIGHTBRACKET:
            self.power = min(35.0, self.power + 1.0)

    def held_keys(self, frame_dt):
        """누르고 있는 동안 계속 바뀌는 값 (조준 중에만)"""
        if self.state != "aim":
            return
        key = pygame.key.get_pressed()
        turn = 12.0 * frame_dt          # 초당 12도
        spin = 30.0 * frame_dt          # 초당 30 rad/s
        if key[pygame.K_LEFT]:
            self.yaw = max(-25.0, self.yaw - turn)
        if key[pygame.K_RIGHT]:
            self.yaw = min(25.0, self.yaw + turn)
        if key[pygame.K_UP]:
            self.pitch = min(40.0, self.pitch + turn)
        if key[pygame.K_DOWN]:
            self.pitch = max(0.0, self.pitch - turn)
        if key[pygame.K_z]:
            self.side = max(-80.0, self.side - spin)
        if key[pygame.K_x]:
            self.side = min(80.0, self.side + spin)
        if key[pygame.K_c]:
            self.back = max(-80.0, self.back - spin)
        if key[pygame.K_v]:
            self.back = min(80.0, self.back + spin)

    # ---------- 갱신 ----------
    def update(self, frame_dt):
        self.held_keys(frame_dt)
        self.world.update(frame_dt)
        if self.state != "flying":
            return
        self.flight_time += frame_dt
        self.trail.append(self.ball.position.copy())

        # 점수: 공이 처음 닿은 곳이 판이면 과녁까지 거리로, 수비벽이면 막힘
        for name, pos in self.world.hits:
            if self.hit or name == "floor":
                continue
            self.hit = True
            if name == "wall":
                self.message = "수비벽에 막힘!"
            elif name == "board":
                d = math.hypot(pos[0] - TARGET[0], pos[1] - TARGET[1])
                if d <= 0.35:
                    points = 100
                elif d <= 0.7:
                    points = 50
                elif d <= 1.1:
                    points = 20
                else:
                    points = 0
                self.score += points
                self.message = f"과녁에서 {d:.2f} m  +{points}점"

        if self.flight_time > 4.0:          # 4초 뒤 다시 조준
            if not self.hit:
                self.message = "빗나감"
            self.put_ball()

    def status(self):
        magnus = "ON" if self.magnus_on else "OFF"
        drag = "ON" if self.drag_on else "OFF"
        return (f"Curveball | 점수 {self.score} ({self.shots}회) | {self.message} | "
                f"방향 {self.yaw:+.0f}° 각도 {self.pitch:.0f}° 세기 {self.power:.0f}m/s | "
                f"옆회전 {self.side:+.0f} 위아래 {self.back:+.0f} rad/s | 마그누스 {magnus} 공기저항 {drag}")

    # ---------- 디버그 그리기 ----------
    def draw_debug(self, camera):
        dd.begin_world(camera)
        # 바닥 격자 (1 m 간격)
        for x in range(-7, 8):
            dd.line((x, 0.002, 2), (x, 0.002, -20), (0.45, 0.56, 0.44), 1.0)
        for z in range(2, -21, -1):
            dd.line((-7, 0.002, z), (7, 0.002, z), (0.45, 0.56, 0.44), 1.0)
        # 과녁 동그라미 3개
        for r, color in [(0.35, (0.85, 0.15, 0.12)), (0.7, (0.2, 0.2, 0.22)), (1.1, (0.45, 0.45, 0.48))]:
            circle = []
            for i in range(41):
                t = 2 * math.pi * i / 40
                circle.append((TARGET[0] + r * math.cos(t), TARGET[1] + r * math.sin(t), -19.99))
            dd.polyline(circle, color, 3.0)
        # 날아간 길
        dd.polyline(self.trail, (0.98, 0.55, 0.10), 3.0)

        p = self.ball.position
        if self.state == "aim":
            aim = make_ball(self.yaw, self.pitch, self.power, self.side, self.back)
            dd.arrow(p, aim.velocity / self.power * 2.0, (0.4, 0.4, 0.4), width=2.0, head=0.1)
            dd.arrow(p, aim.omega / 80.0 * 0.8, (0.98, 0.60, 0.10), width=2.5, head=0.06)
        else:
            dd.arrow(p, self.ball.omega_world() / 80.0 * 0.8, (0.98, 0.60, 0.10), width=2.5, head=0.06)
            if self.magnus_on:
                F = MAGNUS_S * np.cross(self.ball.omega_world(), self.ball.velocity)
                dd.arrow(p, F * 0.5, (0.60, 0.25, 0.85), width=3.0, head=0.06)
        dd.end_world()
