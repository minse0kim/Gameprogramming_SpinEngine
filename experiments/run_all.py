"""
실험 1~3을 차례로 돌리고 그래프까지 만든다.
    실행:  python -m experiments.run_all
"""
from experiments import exp1_conservation, exp2_axis_stability, exp3_magnus, plot_results

print("===== 실험 1. 보존량 =====")
exp1_conservation.main()
print("\n===== 실험 2. 축 안정성 =====")
exp2_axis_stability.main()
print("\n===== 실험 3. 마그누스 =====")
exp3_magnus.main()
print("\n===== 그래프 =====")
plot_results.main()
