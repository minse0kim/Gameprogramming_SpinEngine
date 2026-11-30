"""
plot_results.py
results 폴더의 CSV를 읽어서 그래프 5개(PNG)를 만든다.
    실행:  python -m experiments.plot_results     (먼저 실험 1~3을 돌려야 함)
    필요:  pip install matplotlib
"""
import csv
import matplotlib
matplotlib.use("Agg")                    # 창 없이 파일로만 저장
import matplotlib.pyplot as plt
from experiments.common import growth_rate, RESULTS


def read_csv(name):
    with open(f"{RESULTS}/{name}") as f:
        return list(csv.DictReader(f))


def column(rows, key):
    return [float(r[key]) for r in rows]


def fig1():
    """실험 1a: 시간에 따른 에너지 오차 (dt = 1/60)"""
    rows = read_csv("exp1_timeseries.csv")
    plt.figure(figsize=(6, 3.5))
    for method, style in [("explicit", "-"), ("semi", "--"), ("rk4", "-")]:
        r = [x for x in rows if x["method"] == method]
        plt.semilogy(column(r, "t"), column(r, "E_err"), style, label=method)
    plt.xlabel("time (s)")
    plt.ylabel("energy error |E-E0|/E0")
    plt.title("Exp 1a  Energy error, dt = 1/60 s")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{RESULTS}/fig1_energy_error.png", dpi=150)
    plt.close()


def fig2():
    """실험 1b: dt에 따른 최대 오차 (log-log) + 직교화 효과"""
    rows = read_csv("exp1_summary.csv")
    plt.figure(figsize=(9, 3.5))

    plt.subplot(1, 2, 1)
    for method, marker in [("explicit", "o"), ("semi", "s"), ("rk4", "o")]:
        r = [x for x in rows if x["method"] == method]
        dts = [1 / v for v in column(r, "steps_per_s")]
        plt.loglog(dts, column(r, "E_err_max"), marker=marker, label=method)
    plt.xlabel("dt (s)")
    plt.ylabel("max energy error")
    plt.title("Exp 1b  Error vs dt")
    plt.legend()
    plt.grid(True, alpha=0.3)

    plt.subplot(1, 2, 2)
    for method, label in [("explicit", "with re-orthonormalize"), ("explicit-noortho", "without")]:
        r = [x for x in rows if x["method"] == method]
        dts = [1 / v for v in column(r, "steps_per_s")]
        plt.loglog(dts, column(r, "L_err_max"), marker="o", label=label)
    plt.xlabel("dt (s)")
    plt.ylabel("max angular momentum error")
    plt.title("Exp 1c  Re-orthonormalization (explicit)")
    plt.legend()
    plt.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(f"{RESULTS}/fig2_convergence.png", dpi=150)
    plt.close()


def fig3():
    """실험 2a: 축별 기울기"""
    rows = read_csv("exp2_tilt.csv")
    t = column(rows, "t")
    plt.figure(figsize=(7, 3.5))
    plt.plot(t, column(rows, "tilt_x"), label="x axis (smallest I)")
    plt.plot(t, column(rows, "tilt_y"), label="y axis (middle I)")
    plt.plot(t, column(rows, "tilt_z"), label="z axis (largest I)")
    plt.plot(t, column(rows, "tilt_y_nogyro"), label="y axis, gyro term off")
    plt.xlabel("time (s)")
    plt.ylabel("tilt of spin axis (deg)")
    plt.title("Exp 2a  Only the middle axis flips")
    plt.legend(loc="upper right")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{RESULTS}/fig3_axis_tilt.png", dpi=150)
    plt.close()


def fig4():
    """실험 2b: 뒤집히는 시간 vs ln(1/eps), 기울기 = 1/lambda"""
    rows = read_csv("exp2_fliptime.csv")
    x = column(rows, "ln_inv_eps")
    y = column(rows, "t_flip")
    theory = 1 / growth_rate(4.0)
    mean_x, mean_y = sum(x) / len(x), sum(y) / len(y)
    plt.figure(figsize=(5, 3.5))
    plt.plot(x, y, "o", label="simulation")
    plt.plot(x, [mean_y + theory * (v - mean_x) for v in x], "--", color="gray",
             label=f"theory slope 1/lambda = {theory:.3f} s")
    plt.xlabel("ln(1/eps)")
    plt.ylabel("first flip time (s)")
    plt.title("Exp 2b  Flip time vs perturbation")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{RESULTS}/fig4_flip_time.png", dpi=150)
    plt.close()


def fig5():
    """실험 3: 휜 거리 vs 옆회전"""
    rows = read_csv("exp3_deflection.csv")
    s = column(rows, "side_spin")
    plt.figure(figsize=(5.5, 3.5))
    plt.plot(s, column(rows, "x_circle_theory"), "--", color="gray", label="theory (uniform circle)")
    plt.plot(s, column(rows, "x_magnus_only"), "o", label="sim: Magnus only")
    plt.plot(s, column(rows, "x_real"), "s-", label="sim: + gravity + drag")
    plt.xlabel("side spin (rad/s)")
    plt.ylabel("sideways deflection at 20 m (m)")
    plt.title("Exp 3  Magnus deflection")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{RESULTS}/fig5_magnus.png", dpi=150)
    plt.close()


def main():
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    print("results 폴더에 그래프 5개를 저장했습니다.")


if __name__ == "__main__":
    main()
