"""
실험 2. 축별 안정성과 뒤집히는 시간 (중간축 정리 확인)
    실행:  python -m experiments.exp2_axis_stability

(a) x, y, z 축으로 4 rad/s 돌리고 20초 동안 축이 얼마나 기울었는지 + 자이로 끈 y축
    예상: x, z는 조금만 흔들림 / y는 180도 뒤집힘 / 자이로 끄면 안 뒤집힘
(b) 흔들림 eps를 바꾸며 첫 뒤집힘 시간을 잰다
    이론: t ~ (1/lambda) ln(1/eps)  ->  t 와 ln(1/eps) 직선의 기울기 = 1/lambda
(c) 회전 속도를 바꾸며 첫 뒤집힘 시간을 잰다 (흔들림도 같은 비율로)
    lambda 가 omega 에 비례하므로  t * omega 가 일정해야 한다

'첫 뒤집힘' = 돌리는 축이 처음 방향에서 90도 넘게 기운 순간
결과: results/exp2_tilt.csv, exp2_fliptime.csv, exp2_spin.csv
"""
import csv
import numpy as np
from experiments.common import make_thandle, growth_rate, r_squared, RESULTS
from physics.math3d import angle_between_deg

DT = 1.0 / 240.0


def first_flip_time(spin=4.0, eps=0.02):
    body = make_thandle(axis=1, spin=spin, eps=eps)
    start = body.axis_world(1)
    t = 0.0
    while t < 40.0:
        body.step(DT)
        t += DT
        if angle_between_deg(body.axis_world(1), start) > 90:
            return t
    return None


def part_a():
    names = ["x", "y", "z", "y_nogyro"]
    bodies = [make_thandle(axis=0), make_thandle(axis=1), make_thandle(axis=2),
              make_thandle(axis=1, use_gyro=False)]
    axes = [0, 1, 2, 1]
    starts = [b.axis_world(a) for b, a in zip(bodies, axes)]
    max_tilt = [0, 0, 0, 0]

    with open(f"{RESULTS}/exp2_tilt.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t"] + ["tilt_" + n for n in names])
        for k in range(1, 20 * 240 + 1):
            row = [k * DT]
            for i in range(4):
                bodies[i].step(DT)
                tilt = angle_between_deg(bodies[i].axis_world(axes[i]), starts[i])
                max_tilt[i] = max(max_tilt[i], tilt)
                row.append(tilt)
            if k % 4 == 0:                  # 60번에 한 번씩만 저장
                w.writerow(row)
    print("(a) 20초 동안 최대 기울기")
    for n, m in zip(names, max_tilt):
        print(f"    {n:9s} {m:7.2f}°")


def part_b():
    eps_list = [1e-1, 3e-2, 1e-2, 3e-3, 1e-3, 3e-4, 1e-4]
    xs, ys = [], []
    with open(f"{RESULTS}/exp2_fliptime.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["eps", "ln_inv_eps", "t_flip"])
        for eps in eps_list:
            t = first_flip_time(eps=eps)
            xs.append(np.log(1 / eps))
            ys.append(t)
            w.writerow([eps, np.log(1 / eps), t])
    slope, intercept = np.polyfit(xs, ys, 1)
    theory = 1 / growth_rate(4.0)
    err = abs(slope - theory) / theory * 100
    print(f"(b) 기울기 {slope:.4f} s  vs  이론 1/lambda {theory:.4f} s  "
          f"(차이 {err:.2f}%, R^2 = {r_squared(xs, ys, slope, intercept):.5f})")


def part_c():
    with open(f"{RESULTS}/exp2_spin.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["spin", "t_flip", "t_times_spin"])
        for spin in [2.0, 4.0, 8.0, 12.0]:
            t = first_flip_time(spin=spin, eps=0.02 * spin / 4.0)
            w.writerow([spin, t, t * spin])
            print(f"(c) omega {spin:4.1f} -> 첫 뒤집힘 {t:6.3f} s,  t*omega = {t * spin:.3f}")


def main():
    part_a()
    part_b()
    part_c()


if __name__ == "__main__":
    main()
