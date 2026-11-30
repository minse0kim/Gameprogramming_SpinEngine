"""
flip_scene.py
장면 1: 무중력 공간에서 T자 손잡이가 저절로 뒤집힌다 (중간축 정리 / 자니베코프 효과)

조작
  1 / 2 / 3   : x(가장 작은 축) / y(중간 축) / z(가장 큰 축)으로 다시 돌리기
  G           : 자이로 항 켜기/끄기 (끄면 중간 축이어도 안 뒤집힘)
  I           : 적분 방법 바꾸기 (explicit -> semi -> rk4)
  UP / DOWN   : 회전 속도 올리기/내리기
  R           : 처음부터 다시
  SPACE       : 일시정지

화면
  파란 화살표 : 각운동량 L (토크가 없으니 변하면 안 됨)
  주황 화살표 : 각속도 omega
  빨간 큐브   : 손잡이 끝. 이게 위아래로 뒤집히는 것이 자니베코프 효과
"""
import numpy as np
import pygame

from engine.Object import Object
from engine.Transform import Transform
from meshes.thandle import make_thandle_mesh
from physics import inertia
from physics.rigidbody import RigidBody
from physics.world import PhysicsWorld
from physics.math3d import angle_between_deg
from debug import debug_draw as dd

AXIS_NAMES = ["x (가장 작은 축)", "y (중간 축)", "z (가장 큰 축)"]
INTEGRATORS = ["explicit", "semi", "rk4"]


class FlipScene:
    # 카메라 시작 위치: (뷰 이동값, 아래로 숙이는 각도, 좌우 각도)
    camera_pose = ((0.0, -0.4, -5.0), 0.0, 0.0)

    def __init__(self):
        self.spin = 4.0          # 주 회전 속도 (rad/s)
        self.perturb = 0.02      # 다른 두 축에 주는 작은 흔들림 (rad/s)
        self.axis = 1            # 처음엔 중간 축
        self.use_gyro = True
        self.integrator = "rk4"
        self.mass, self.I, self.shapes = inertia.t_handle()
        self.reset()

    def reset(self):
        omega = [self.perturb, self.perturb, self.perturb]
        omega[self.axis] = self.spin
        self.world = PhysicsWorld()             # 무중력, 힘 없음

        # 부품 조립: Transform + 모양 + 강체
        self.body = RigidBody(self.mass, self.I, omega=omega,
                              integrator=self.integrator, use_gyro=self.use_gyro)
        self.obj = Object("THandle")
        transform = self.obj.add_component(Transform())
        self.obj.add_component(make_thandle_mesh(self.shapes))
        self.obj.add_component(self.body)
        self.world.add(self.body, transform)
        self.world.sync()

        self.objects = [self.obj]
        self.E0 = self.body.rotational_energy()
        self.L0 = self.body.angular_momentum_world()
        self.start_axis = self.body.axis_world(self.axis)

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_1:
            self.axis = 0
            self.reset()
        elif event.key == pygame.K_2:
            self.axis = 1
            self.reset()
        elif event.key == pygame.K_3:
            self.axis = 2
            self.reset()
        elif event.key == pygame.K_g:
            self.use_gyro = not self.use_gyro
            self.reset()
        elif event.key == pygame.K_i:
            i = INTEGRATORS.index(self.integrator)
            self.integrator = INTEGRATORS[(i + 1) % 3]
            self.reset()
        elif event.key == pygame.K_UP:
            self.spin = min(self.spin + 1.0, 15.0)
            self.reset()
        elif event.key == pygame.K_DOWN:
            self.spin = max(self.spin - 1.0, 1.0)
            self.reset()
        elif event.key == pygame.K_r:
            self.reset()
        elif event.key == pygame.K_SPACE:
            self.world.paused = not self.world.paused

    def update(self, frame_dt):
        self.world.update(frame_dt)

    def status(self):
        """창 제목에 띄울 글자"""
        E_err = abs(self.body.rotational_energy() - self.E0) / self.E0 * 100
        tilt = angle_between_deg(self.body.axis_world(self.axis), self.start_axis)
        gyro = "ON" if self.use_gyro else "OFF"
        text = (f"Flip | 축 {AXIS_NAMES[self.axis]} | 자이로 {gyro} | {self.integrator} | "
                f"t={self.world.time:5.1f}s | 기울기 {tilt:5.1f}° | E오차 {E_err:.4f}%")
        if self.world.paused:
            text += " | 일시정지"
        return text

    def draw_debug(self, camera):
        dd.begin_world(camera)
        dd.axes(0.6, origin=(-2.6, -1.6, 0))
        L = self.body.angular_momentum_world()
        dd.arrow((0, 0, 0), L / np.linalg.norm(self.L0) * 1.8, (0.15, 0.45, 0.95))
        w = self.body.omega_world()
        dd.arrow((0, 0, 0), w / self.spin * 1.4, (0.98, 0.60, 0.10), width=2.0)
        dd.end_world()
