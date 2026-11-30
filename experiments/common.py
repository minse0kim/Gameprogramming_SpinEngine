"""
common.py
실험들이 같이 쓰는 함수 (flip_scene과 같은 T자 손잡이 설정)
"""
import os
import numpy as np
from physics import inertia
from physics.rigidbody import RigidBody

RESULTS = "results"                     # 결과 저장 폴더 (SpinEngine 폴더에서 실행)
os.makedirs(RESULTS, exist_ok=True)

MASS, I_DIAG, SHAPES = inertia.t_handle()


def make_thandle(axis=1, spin=4.0, eps=0.02, integrator="rk4", use_gyro=True, reortho=True):
    """axis 축으로 spin(rad/s) 돌리고, 나머지 두 축에 eps만큼 흔들림을 준 T자 손잡이"""
    omega = [eps, eps, eps]
    omega[axis] = spin
    return RigidBody(MASS, I_DIAG, omega=omega, integrator=integrator,
                     use_gyro=use_gyro, reorthonormalize=reortho)


def growth_rate(spin):
    """
    중간축 흔들림이 커지는 속도 (오일러 회전 방정식을 선형화해서 나온 값)
        lambda = omega * sqrt((I2 - I1)(I3 - I2) / (I1 I3))
    흔들림이 e^(lambda t) 로 커지므로 뒤집히는 시간 ~ (1/lambda) * ln(1/eps)
    """
    I1, I2, I3 = sorted(I_DIAG)
    return spin * np.sqrt((I2 - I1) * (I3 - I2) / (I1 * I3))


def r_squared(x, y, slope, intercept):
    """직선 맞춤이 얼마나 잘 맞는지 (1이면 완벽)"""
    x, y = np.array(x), np.array(y)
    pred = slope * x + intercept
    return 1 - np.sum((y - pred) ** 2) / np.sum((y - np.mean(y)) ** 2)
