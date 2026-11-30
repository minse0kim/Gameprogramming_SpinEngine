"""
integrators.py
오일러 회전 방정식 + 적분 방법 3가지 (Explicit, Semi-implicit, RK4)
"""
import numpy as np
from physics.math3d import skew, orthonormalize


def angular_acceleration(body, omega, torque_body):
    """
    오일러 회전 방정식 (물체 좌표)
        omega' = I^-1 ( tau - omega x (I omega) )
    I가 (Ix, Iy, Iz) 세 숫자라서 곱하기, 나누기를 같은 자리끼리 하면 된다.
    """
    L = body.inertia * omega                  # 각운동량 L = I omega
    if body.use_gyro:
        gyro = np.cross(omega, L)             # 자이로 항 omega x L  <- 중간축이 뒤집히는 원인
    else:
        gyro = np.zeros(3)
    return (torque_body - gyro) / body.inertia


def step_rotation(body, dt):
    """
    회전 한 스텝.
    자세 변화:  R' = R [omega]x   (omega가 물체 좌표라서 R의 오른쪽에 곱한다)
    """
    torque_body = body.R.T @ body.torque      # 월드 토크 -> 물체 좌표 토크
    I3 = np.identity(3)

    if body.integrator == "explicit":
        # 옛날 omega로 R과 omega를 둘 다 계산
        alpha = angular_acceleration(body, body.omega, torque_body)
        new_R = body.R @ (I3 + skew(body.omega) * dt)
        body.omega = body.omega + alpha * dt
        body.R = new_R

    elif body.integrator == "semi":
        # omega를 먼저 바꾸고, 새 omega로 R 계산 (LN04 'Update velocity first')
        alpha = angular_acceleration(body, body.omega, torque_body)
        body.omega = body.omega + alpha * dt
        body.R = body.R @ (I3 + skew(body.omega) * dt)

    elif body.integrator == "rk4":
        # 기울기를 4번 구해서 (k1 + 2k2 + 2k3 + k4) / 6 으로 평균
        R0, w0 = body.R, body.omega

        k1_R = R0 @ skew(w0)
        k1_w = angular_acceleration(body, w0, torque_body)

        R2, w2 = R0 + k1_R * dt / 2, w0 + k1_w * dt / 2
        k2_R = R2 @ skew(w2)
        k2_w = angular_acceleration(body, w2, torque_body)

        R3, w3 = R0 + k2_R * dt / 2, w0 + k2_w * dt / 2
        k3_R = R3 @ skew(w3)
        k3_w = angular_acceleration(body, w3, torque_body)

        R4, w4 = R0 + k3_R * dt, w0 + k3_w * dt
        k4_R = R4 @ skew(w4)
        k4_w = angular_acceleration(body, w4, torque_body)

        body.R = R0 + (k1_R + 2 * k2_R + 2 * k3_R + k4_R) * dt / 6
        body.omega = w0 + (k1_w + 2 * k2_w + 2 * k3_w + k4_w) * dt / 6

    # 계산 오차로 찌그러진 R을 다시 회전 행렬로 맞춘다
    if body.reorthonormalize:
        body.R = orthonormalize(body.R)


def step_translation(body, dt):
    """이동 한 스텝 (Semi-implicit):  a = F/m,  v += a dt,  x += v dt"""
    a = body.force / body.mass
    body.velocity = body.velocity + a * dt
    body.position = body.position + body.velocity * dt
