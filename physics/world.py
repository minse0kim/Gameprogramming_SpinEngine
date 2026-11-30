"""
world.py
PhysicsWorld: 강체들을 고정 dt로 진행시키고, 결과를 화면(Transform)에 넘긴다.

고정 dt 루프 (LN02의 lag 방식)
    lag += 지난 프레임 시간
    while lag >= dt:
        물리 한 스텝
        lag -= dt
-> 컴퓨터 속도가 달라도 물리 결과는 항상 같다.

한 스텝 순서:  1) 힘  2) 적분  3) 충돌
"""
from physics.collision import sphere_plane, sphere_box, bounce


class PhysicsWorld:
    def __init__(self, dt=1.0 / 240.0):
        self.dt = dt
        self.bodies = []        # RigidBody 목록
        self.transforms = []    # 각 강체와 짝이 되는 Transform (화면 없으면 None)
        self.forces = []        # 매 스텝 부를 힘 함수들  f(body)
        self.planes = []        # 바닥
        self.boxes = []         # 벽
        self.hits = []          # 이번 프레임에 일어난 충돌 (상대 이름, 공 위치)
        self.lag = 0.0
        self.time = 0.0
        self.paused = False

    def add(self, body, transform=None):
        self.bodies.append(body)
        self.transforms.append(transform)

    def step(self, dt):
        # 1) 힘
        for body in self.bodies:
            for f in self.forces:
                f(body)
        # 2) 적분
        for body in self.bodies:
            body.step(dt)
        # 3) 충돌 (공만)
        for body in self.bodies:
            if body.radius <= 0:
                continue
            for plane in self.planes:
                hit = sphere_plane(body, plane)
                if hit:
                    bounce(body, hit[0], hit[1], plane.e, plane.mu)
                    self.hits.append((plane.name, body.position.copy()))
            for box in self.boxes:
                hit = sphere_box(body, box)
                if hit:
                    bounce(body, hit[0], hit[1], box.e, box.mu)
                    self.hits.append((box.name, body.position.copy()))
        self.time += dt

    def update(self, frame_dt):
        """매 프레임 한 번 부른다"""
        self.hits = []
        if not self.paused:
            self.lag += frame_dt
            count = 0
            while self.lag >= self.dt and count < 24:   # 너무 밀리면 24번까지만
                self.step(self.dt)
                self.lag -= self.dt
                count += 1
        self.sync()

    def sync(self):
        """물리 결과(R, 위치)를 Transform에 넣는다"""
        for body, transform in zip(self.bodies, self.transforms):
            if transform is not None:
                transform.set_pose(body.R, body.position)
