"""
rigidbody.py
강체 하나의 물리 상태. Object에 부품(component)으로 붙여 쓴다.
OpenGL을 쓰지 않으므로 실험 코드에서 화면 없이도 쓸 수 있다.

상태
  position, velocity : 위치, 속도 (월드 좌표)
  R                  : 자세 (물체 좌표 -> 월드 좌표 회전 행렬)
  omega              : 각속도 (물체 좌표)
  inertia            : 관성 (Ix, Iy, Iz), 물체 좌표

한 스텝:  apply_force / apply_torque 로 힘을 모으고 -> step(dt) -> 힘 초기화
"""
import numpy as np
from physics import integrators


class RigidBody:
    def __init__(self, mass, inertia, omega=(0, 0, 0), position=(0, 0, 0), velocity=(0, 0, 0),
                 integrator="semi", use_gyro=True, reorthonormalize=True, radius=0.0):
        self.mass = mass
        self.inertia = np.array(inertia, dtype=float)
        self.position = np.array(position, dtype=float)
        self.velocity = np.array(velocity, dtype=float)
        self.R = np.identity(3)
        self.omega = np.array(omega, dtype=float)

        self.integrator = integrator          # "explicit", "semi", "rk4"
        self.use_gyro = use_gyro              # 자이로 항 켜기/끄기 (실험용)
        self.reorthonormalize = reorthonormalize
        self.radius = radius                  # 0보다 크면 공으로 보고 충돌 검사

        self.force = np.zeros(3)              # 이번 스텝에 모인 힘 (월드)
        self.torque = np.zeros(3)             # 이번 스텝에 모인 토크 (월드)

    # ---------- 힘 넣기 ----------
    def apply_force(self, F):
        self.force = self.force + F

    def apply_torque(self, tau):
        self.torque = self.torque + tau

    def apply_force_at_point(self, F, point):
        """한 점에 힘을 주면 이동 + 회전.  토크 = r x F  (r = 작용점 - 무게중심)"""
        r = point - self.position
        self.apply_force(F)
        self.apply_torque(np.cross(r, F))

    # ---------- 한 스텝 ----------
    def step(self, dt):
        integrators.step_translation(self, dt)
        integrators.step_rotation(self, dt)
        self.force = np.zeros(3)
        self.torque = np.zeros(3)

    # ---------- 확인용 값 ----------
    def rotational_energy(self):
        """회전 에너지 E = 1/2 * (Ix wx^2 + Iy wy^2 + Iz wz^2)"""
        return 0.5 * np.sum(self.inertia * self.omega ** 2)

    def angular_momentum_world(self):
        """월드 좌표 각운동량 L = R (I omega)"""
        return self.R @ (self.inertia * self.omega)

    def omega_world(self):
        """월드 좌표 각속도 = R omega"""
        return self.R @ self.omega

    def axis_world(self, i):
        """물체의 i번째 축(0=x, 1=y, 2=z)이 지금 월드에서 가리키는 방향 = R의 i번째 열"""
        return self.R[:, i].copy()
