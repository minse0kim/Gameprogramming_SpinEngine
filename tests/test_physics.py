"""
test_physics.py
화면 없이 물리가 맞는지 확인하는 테스트 10개.
    실행:  python -m tests.test_physics
"""
import numpy as np
from physics import inertia
from physics.rigidbody import RigidBody
from physics.world import PhysicsWorld
from physics.collision import Plane, Box
from physics.math3d import angle_between_deg
from physics import forces

DT = 1.0 / 240.0
passed = 0
total = 0


def check(name, ok, detail=""):
    global passed, total
    total += 1
    if ok:
        passed += 1
    print(("[PASS] " if ok else "[FAIL] ") + name + "  " + detail)


def max_tilt(axis, use_gyro=True, seconds=10):
    M, I, shapes = inertia.t_handle()
    omega = [0.02, 0.02, 0.02]
    omega[axis] = 4.0
    body = RigidBody(M, I, omega=omega, integrator="rk4", use_gyro=use_gyro)
    start = body.axis_world(axis)
    biggest = 0
    for k in range(int(seconds / DT)):
        body.step(DT)
        biggest = max(biggest, angle_between_deg(body.axis_world(axis), start))
    return biggest


# 1. T자 손잡이 관성 순서
M, I, shapes = inertia.t_handle()
check("T자 손잡이 Ix < Iy < Iz", I[0] < I[1] < I[2], str(np.round(I, 4)))

# 2~4. 중간 축만 뒤집힘, 자이로 끄면 안 뒤집힘
tilt_x, tilt_y, tilt_z = max_tilt(0), max_tilt(1), max_tilt(2)
tilt_nogyro = max_tilt(1, use_gyro=False)
check("중간 축(y)은 뒤집힘 (> 150도)", tilt_y > 150, f"{tilt_y:.1f}도")
check("x, z 축은 안정 (< 5도)", tilt_x < 5 and tilt_z < 5, f"x {tilt_x:.2f}도, z {tilt_z:.2f}도")
check("자이로 끄면 y축도 안 뒤집힘 (< 5도)", tilt_nogyro < 5, f"{tilt_nogyro:.2f}도")

# 5. RK4가 Explicit보다 에너지를 훨씬 잘 지킴 (10초)
errs = {}
for integ in ["explicit", "rk4"]:
    body = RigidBody(M, I, omega=(0.02, 4.0, 0.02), integrator=integ)
    E0 = body.rotational_energy()
    for k in range(2400):
        body.step(DT)
    errs[integ] = abs(body.rotational_energy() - E0) / E0
check("RK4 에너지 오차 < 1e-8, Explicit보다 작음", errs["rk4"] < 1e-8 < errs["explicit"],
      f"explicit {errs['explicit']:.2e}, rk4 {errs['rk4']:.2e}")

# 6. 점에 힘을 주면 토크 = r x F
body = RigidBody(1.0, (1, 1, 1))
body.apply_force_at_point(np.array([0.0, 0.0, 1.0]), np.array([1.0, 0.0, 0.0]))
check("토크 = r x F", np.allclose(body.torque, [0, -1, 0]), str(body.torque))

# 7. 마그누스 방향: omega = +y, v = -z  ->  힘은 -x
ball = RigidBody(0.43, inertia.hollow_sphere(0.43, 0.11), omega=(0, 30, 0), velocity=(0, 0, -20))
F = forces.magnus(ball, 0.0025)
check("마그누스 방향 (+y 회전, -z 진행 -> -x)", F[0] < 0 and abs(F[1]) < 1e-12, str(np.round(F, 3)))

# 8. 벽 정면 충돌: v' = -e v
world = PhysicsWorld()
ball = RigidBody(0.43, inertia.hollow_sphere(0.43, 0.11), position=(0, 1, -1), velocity=(0, 0, -10), radius=0.11)
world.add(ball)
world.boxes.append(Box((0, 1, -3), (2, 2, 0.2), e=0.5))
for k in range(240):
    world.step(DT)
check("벽 반사 v' = -e v", abs(ball.velocity[2] - 5.0) < 1e-9, f"v_z = {ball.velocity[2]:.4f} (기대 5.0)")

# 9. 떨어뜨린 공은 e^2 * 높이 만큼 튀어 오름
world = PhysicsWorld()
ball = RigidBody(0.43, inertia.hollow_sphere(0.43, 0.11), position=(0, 1.0, 0), radius=0.11)
world.add(ball)
world.forces.append(forces.gravity)
world.planes.append(Plane((0, 0, 0), (0, 1, 0), e=0.6))
peak, bounced = 0, False
for k in range(480):
    world.step(DT)
    if ball.velocity[1] > 0:
        bounced = True
    if bounced:
        peak = max(peak, ball.position[1] - 0.11)
expect = 0.6 ** 2 * 0.89
check("바닥 반발 높이 = e^2 h", abs(peak - expect) < 0.03, f"{peak:.3f} m (기대 {expect:.3f} m)")

# 10. 미끄러지는 공 -> 마찰 때문에 굴러가게 된다 (v = omega r)
#     속 빈 공 이론값: v = v0 / (1 + I/(m r^2)) = 3 / (1 + 2/3) = 1.8 m/s
world = PhysicsWorld()
ball = RigidBody(0.43, inertia.hollow_sphere(0.43, 0.11), position=(0, 0.11, 0), velocity=(3, 0, 0), radius=0.11)
world.add(ball)
world.forces.append(forces.gravity)
world.planes.append(Plane((0, 0, 0), (0, 1, 0), e=0.0, mu=0.4))
for k in range(240):
    world.step(DT)
roll = -ball.omega_world()[2] * 0.11
check("마찰로 미끄러짐 -> 굴러감 (v = omega r = 1.8)", abs(ball.velocity[0] - 1.8) < 0.02 and abs(ball.velocity[0] - roll) < 0.02,
      f"v = {ball.velocity[0]:.3f}, omega r = {roll:.3f}")

print(f"\n{passed}/{total} 통과")
