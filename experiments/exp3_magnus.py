"""
실험 3. 마그누스 효과 확인
    실행:  python -m experiments.exp3_magnus

(a) 방향: 회전 4방향 + 회전 없음 + 마그누스 끔. 0.5초 뒤 공이 밀린 방향이
    F = S (omega x v) 의 방향과 같은지
(b) 마그누스만 있을 때 (중력, 공기 저항 없음): 20 m 지점에서 옆으로 휜 거리
    이론 1 (정확): 마그누스 힘은 항상 속도에 수직, 크기 일정 -> 등속 원운동
        반지름 R = m v / (S omega),  휜 거리 x = R - sqrt(R^2 - L^2)
    이론 2 (근사, 많이 안 휠 때):  x = S L^2 omega / (2 m v)
(c) 실제 조건 (중력 + 공기 저항, 게임과 같은 18도): 휜 거리가 회전에 비례하는지
결과: results/exp3_direction.csv, exp3_deflection.csv
"""
import csv
import math
import numpy as np
from experiments.common import r_squared, RESULTS
from physics.world import PhysicsWorld
from physics import forces
from game.curveball_scene import make_ball, BALL_MASS, MAGNUS_S, DRAG_K

DT = 1.0 / 240.0
SPEED = 22.0
DIST = 20.0


def fly(pitch, side, back, magnus_on=True, other_forces=True, seconds=None):
    """
    공을 날린다. seconds가 있으면 그 시간 뒤 위치,
    없으면 z = -20 m 를 지나는 순간의 위치를 돌려준다.
    """
    ball = make_ball(0, pitch, SPEED, side, back)
    ball.position = np.zeros(3)
    ball.radius = 0                       # 충돌 없이 (바닥 없음)

    def ball_forces(body):
        if other_forces:
            forces.gravity(body)
            forces.drag(body, DRAG_K)
        if magnus_on:
            forces.magnus(body, MAGNUS_S)

    world = PhysicsWorld(DT)
    world.add(ball)
    world.forces.append(ball_forces)
    while True:
        before = ball.position.copy()
        world.step(DT)
        if seconds is not None and world.time >= seconds:
            return ball.position
        if ball.position[2] <= -DIST:
            # 직전 위치와 지금 위치 사이에서 z = -20 인 지점을 비례로 구한다
            s = (-DIST - before[2]) / (ball.position[2] - before[2])
            return before + s * (ball.position - before)


def circle_theory(side):
    """이론 1: 등속 원운동으로 계산한 휜 거리"""
    if side == 0:
        return 0.0
    R = BALL_MASS * SPEED / (MAGNUS_S * abs(side))
    x = R - math.sqrt(R * R - DIST * DIST)
    return x if side > 0 else -x


def part_a():
    no_spin = fly(0, 0, 0, other_forces=False, seconds=0.5)
    cases = [("옆회전 +40", 40, 0, "+x 오른쪽"),
             ("옆회전 -40", -40, 0, "-x 왼쪽"),
             ("백스핀 +40", 0, 40, "+y 위"),
             ("탑스핀 -40", 0, -40, "-y 아래")]
    with open(f"{RESULTS}/exp3_direction.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["case", "dx", "dy", "expected"])
        for name, side, back, expected in cases:
            d = fly(0, side, back, other_forces=False, seconds=0.5) - no_spin
            w.writerow([name, d[0], d[1], expected])
            print(f"(a) {name}: dx {d[0]:+.3f}  dy {d[1]:+.3f}   기대 {expected}")
        d = fly(0, 80, 0, magnus_on=False, other_forces=False, seconds=0.5) - no_spin
        w.writerow(["마그누스 끔 + 옆회전 80", d[0], d[1], "0"])
        print(f"(a) 마그누스 끔 + 옆회전 80: dx {d[0]:+.3f}  dy {d[1]:+.3f}   기대 0")


def part_bc():
    spins = [-80, -60, -40, -20, 0, 20, 40, 60, 80]
    only, real = [], []
    with open(f"{RESULTS}/exp3_deflection.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["side_spin", "x_magnus_only", "x_circle_theory", "x_small_angle", "x_real"])
        for s in spins:
            x1 = fly(0, s, 0, other_forces=False)[0]
            x2 = fly(18, s, 0, other_forces=True)[0]
            small = MAGNUS_S * DIST ** 2 * s / (2 * BALL_MASS * SPEED)
            only.append(x1)
            real.append(x2)
            w.writerow([s, x1, circle_theory(s), small, x2])

    max_err = max(abs(x - circle_theory(s)) for s, x in zip(spins, only))
    print(f"(b) 마그누스만: 원운동 이론과 최대 차이 {max_err * 1000:.1f} mm "
          f"(옆회전 80: 시뮬 {only[-1]:.3f} m, 원운동 {circle_theory(80):.3f} m, "
          f"근사식 {MAGNUS_S * DIST ** 2 * 80 / (2 * BALL_MASS * SPEED):.3f} m)")
    slope, intercept = np.polyfit(spins, real, 1)
    print(f"(c) 실제 조건: 기울기 {slope * 100:.2f} cm/(rad/s), R^2 = {r_squared(spins, real, slope, intercept):.5f}, "
          f"옆회전 80 -> {real[-1]:.2f} m")


def main():
    part_a()
    part_bc()


if __name__ == "__main__":
    main()
