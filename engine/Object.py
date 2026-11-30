from OpenGL.GL import *
from engine.Transform import Transform
from engine.Camera import Camera


class Object:
    """
    게임 오브젝트 = 부품(component)을 담는 그릇  (Practice 10)
    예) 공 = Transform + SphereMesh + RigidBody
    [수정] 그리기: 원본은 Mesh3D만 그렸는데, draw()가 있는 부품이면 그리도록 바꿨다.
    """
    def __init__(self, obj_name):
        self.name = obj_name
        self.components = []
        self.scene_angle = 0

    def add_component(self, component):
        if isinstance(component, Transform):
            # [수정] 원본: self.components.insert(0, self.components) -> 리스트 자신을 넣는 버그
            self.components.insert(0, component)
        else:
            self.components.append(component)
        return component                    # [추가] 붙인 부품을 바로 받아 쓸 수 있게

    def get_component(self, class_type):
        for c in self.components:
            if type(c) is class_type:
                return c
        return None

    def update(self, camera: Camera, events=None):
        glPushMatrix()
        for c in self.components:
            if isinstance(c, Transform):
                glLoadMatrixf(c.get_MVM() * camera.get_VM())
            elif hasattr(c, "draw"):        # [수정] BoxMesh, SphereMesh 등
                c.draw()
        glPopMatrix()
