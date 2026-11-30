"""
실험 1. 보존량으로 적분 방법 비교
    실행:  python -m experiments.exp1_conservation

토크가 없으면 회전 에너지 E와 각운동량 L은 변하면 안 된다.
적분 방법과 dt에 따라 오차가 얼마나 생기는지 잰다.

설정: T자 손잡이, 중간 축(y) 4 rad/s + 흔들림 0.02, 20초
      방법 = explicit, semi, rk4 (모두 직교화)  +  explicit 직교화 끔
      dt = 1/30, 1/60, 1/120, 1/240
결과: results/exp1_summary.csv  (방법 x dt 표)
      results/exp1_timeseries.csv  (dt = 1/60일 때 시간별 오차)
"""
import csv
import time
import numpy as np
from experiments.common import make_thandle, RESULTS
from physics.math3d import orthonormality_error

SECONDS = 20.0
DT_LIST = [30, 60, 120, 240]            # 1초에 몇 스텝 (dt = 1/이 값)
METHODS = [("explicit", True), ("semi", True), ("rk4", True), ("explicit", False)]


def main():
    summary = open(f"{RESULTS}/exp1_summary.csv", "w", newline="")
    series = open(f"{RESULTS}/exp1_timeseries.csv", "w", newline="")
    sw = csv.writer(summary)
    tw = csv.writer(series)
    sw.writerow(["method", "steps_per_s", "E_err_max", "L_err_max", "ortho_end", "us_per_step"])
    tw.writerow(["method", "t", "E_err", "L_err"])

    results = {}                         # 수렴 차수 계산용
    for integrator, reortho in METHODS:
        name = integrator if reortho else integrator + "-noortho"
        results[name] = []
        for n in DT_LIST:
            dt = 1.0 / n
            body = make_thandle(axis=1, integrator=integrator, reortho=reortho)
            E0 = body.rotational_energy()
            L0 = body.angular_momentum_world()
            E_max, L_max = 0.0, 0.0
            steps = int(SECONDS * n)
            start = time.time()
            for k in range(1, steps + 1):
                body.step(dt)
                E_err = abs(body.rotational_energy() - E0) / E0
                L_err = np.linalg.norm(body.angular_momentum_world() - L0) / np.linalg.norm(L0)
                E_max = max(E_max, E_err)
                L_max = max(L_max, L_err)
                if n == 60:
                    tw.writerow([name, k * dt, E_err, L_err])
            us = (time.time() - start) / steps * 1e6
            ortho = orthonormality_error(body.R)
            sw.writerow([name, n, E_max, L_max, ortho, us])
            results[name].append((dt, E_max))
            print(f"{name:17s} dt=1/{n:<4d} E오차 {E_max:9.2e}  L오차 {L_max:9.2e}  직교 {ortho:8.1e}  {us:6.1f} us")

    # 수렴 차수: log(오차)와 log(dt)의 직선 기울기. Explicit은 1, RK4는 4가 이론값
    print("\n수렴 차수 (log E오차 vs log dt 기울기)")
    with open(f"{RESULTS}/exp1_order.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["method", "order"])
        for name, rows in results.items():
            dts = [r[0] for r in rows]
            errs = [r[1] for r in rows]
            slope = np.polyfit(np.log(dts), np.log(errs), 1)[0]
            w.writerow([name, slope])
            print(f"  {name:17s} {slope:.2f}")
    summary.close()
    series.close()


if __name__ == "__main__":
    main()
