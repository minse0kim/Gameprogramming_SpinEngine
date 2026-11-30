# Spin Physics Engine

중간축 정리(자니베코프 효과)와 마그누스 효과를 재현하는 3D 강체 회전 엔진.
Practice 10 미니 엔진(Object · Transform · Camera)을 바탕으로 만들었다.

## 실행
SpinEngine 폴더에서 터미널을 연다.

    pip install -r requirements.txt
    python main.py                 # 게임 (TAB으로 장면 바꾸기)
    python -m tests.test_physics   # 물리 테스트 10개
    python -m experiments.run_all  # 실험 1~3 + 그래프 (결과는 results 폴더)

## 실행 파일(exe)
- 다운로드: GitHub 저장소의 Releases에서 `SpinEngine.exe`를 받아 더블클릭한다 (파이썬 설치 필요 없음)
- 직접 만들기: Windows에서 SpinEngine 폴더의 `build_exe.bat`를 실행하면 `dist/SpinEngine.exe`가 생긴다

## 공통 조작
| 키 | 기능 |
| --- | --- |
| TAB | 장면 바꾸기 (Flip ↔ Curveball) |
| W S A D, Q E | 카메라 이동, 회전 |
| M | 마우스로 둘러보기 |
| F12 | 스크린샷 저장 |
| ESC | 종료 |

## 장면 1: Flip (중간축 정리)
| 키 | 기능 |
| --- | --- |
| 1 / 2 / 3 | x(가장 작은 축) / y(중간 축) / z(가장 큰 축)으로 돌리기 |
| G | 자이로 항 켜기/끄기 (끄면 안 뒤집힘) |
| I | 적분 방법 바꾸기 explicit → semi → rk4 |
| UP / DOWN | 회전 속도 |
| R / SPACE | 처음부터 / 일시정지 |

파란 화살표 = 각운동량 L (변하면 안 됨), 주황 화살표 = 각속도 ω.
창 제목에 축, 자이로, 적분 방법, 기울기, 에너지 오차가 나온다.

## 장면 2: Curveball (마그누스 효과)
| 키 | 기능 |
| --- | --- |
| ← / → , ↑ / ↓ | 차는 방향, 각도 |
| [ / ] | 세기 |
| Z / X | 옆 회전 (왼쪽 / 오른쪽으로 휨) |
| C / V | 탑스핀 / 백스핀 |
| 0 | 회전 없애기 |
| SPACE | 차기 |
| F / T | 마그누스 힘 / 공기 저항 켜기·끄기 |
| R | 공 다시 놓기 |

성공 예시: 방향 +4°, 각도 18°, 세기 22, 옆회전 -50 (F로 마그누스를 끄면 빗나감)

## 폴더
| 폴더 | 내용 |
| --- | --- |
| physics/ | 물리 (OpenGL 없음): math3d, inertia, rigidbody, integrators, forces, collision, world |
| engine/ | Practice 10 엔진: Object, Transform, Camera (`[수정]`, `[추가]` 주석 표시) |
| meshes/ | 그리기: box_mesh, sphere_mesh, thandle |
| game/ | 장면: flip_scene, curveball_scene |
| debug/ | 화살표·축 그리기 |
| experiments/ | 실험 1~3, 그래프 |
| tests/ | 물리 테스트 |
| results/ | 실험 결과 CSV, 그래프 PNG |

## 실험
| 파일 | 내용 | 그래프 |
| --- | --- | --- |
| exp1_conservation | 적분 방법·dt별 에너지·각운동량 오차, 수렴 차수, 직교화 효과 | fig1, fig2 |
| exp2_axis_stability | 축별 기울기, 자이로 끄기, 뒤집히는 시간 vs ln(1/ε) | fig3, fig4 |
| exp3_magnus | 휘는 방향, 휜 거리 vs 회전 (등속 원운동 이론과 비교) | fig5 |
