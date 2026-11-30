import pygame
import math
import numpy as np


class Transform:
    def __init__(self):
        self.MVM = np.identity(4)

    def get_MVM(self):
        return self.MVM

    def get_position(self):
        position = pygame.Vector3(self.MVM[0, 3], self.MVM[1, 3], self.MVM[2, 3])
        return position

    def get_scale(self):
        sx = pygame.Vector3(self.MVM[0, 0], self.MVM[1, 0], self.MVM[2, 0])
        sy = pygame.Vector3(self.MVM[0, 1], self.MVM[1, 1], self.MVM[2, 1])
        sz = pygame.Vector3(self.MVM[0, 2], self.MVM[1, 2], self.MVM[2, 2])
        return pygame.Vector3(sx.magnitude(), sy.magnitude(), sz.magnitude())

    def get_rotation(self):
        scale = self.get_scale()
        rotation = np.identity(4)
        rotation[0, 0] = self.MVM[0, 0] / scale.x
        rotation[0, 1] = self.MVM[0, 1] / scale.x
        rotation[0, 2] = self.MVM[0, 2] / scale.x
        rotation[1, 0] = self.MVM[1, 0] / scale.y
        rotation[1, 1] = self.MVM[1, 1] / scale.y
        rotation[1, 2] = self.MVM[1, 2] / scale.y
        rotation[2, 0] = self.MVM[2, 0] / scale.z
        rotation[2, 1] = self.MVM[2, 1] / scale.z
        rotation[2, 2] = self.MVM[2, 2] / scale.z
        return rotation  # [수정] 원본에는 return이 없었음

    def update_position(self, position: pygame.Vector3, local=True):
        if local:
            self.MVM = self.MVM @ np.matrix([[1, 0, 0, 0],
                                             [0, 1, 0, 0],
                                             [0, 0, 1, 0],
                                             [position.x, position.y, position.z, 1]])
        else:
            self.MVM = np.matrix([[1, 0, 0, 0],
                                  [0, 1, 0, 0],
                                  [0, 0, 1, 0],
                                  [position.x, position.y, position.z, 1]]) @ self.MVM

    def update_scale(self, amount: pygame.Vector3):
        self.scale = amount
        self.MVM = self.MVM @ np.matrix([
            [amount.x, 0, 0, 0],
            [0, amount.y, 0, 0],
            [0, 0, amount.z, 0],
            [0, 0, 0, 1]
        ])

    def rotate_x(self, amount, local=True):
        amount = math.radians(amount)
        if local:
            self.MVM = self.MVM @ np.matrix([
                 [1, 0, 0, 0],
                 [0, math.cos(amount), math.sin(amount), 0],
                 [0, -math.sin(amount), math.cos(amount), 0],
                 [0, 0, 0, 1]])
        else:
            self.MVM = np.matrix([
                [1, 0, 0, 0],
                [0, math.cos(amount), math.sin(amount), 0],
                [0, -math.sin(amount), math.cos(amount), 0],
                [0, 0, 0, 1]]) @ self.MVM

    def rotate_y(self, amount, local=True):
        amount = math.radians(amount)
        if local:
            self.MVM = self.MVM @ np.matrix([
                 [math.cos(amount), 0, -math.sin(amount), 0],
                 [0, 1, 0, 0],
                 [math.sin(amount), 0, math.cos(amount), 0],
                 [0, 0, 0, 1]])
        else:
            self.MVM = np.matrix([
                [math.cos(amount), 0, -math.sin(amount), 0],
                [0, 1, 0, 0],
                [math.sin(amount), 0, math.cos(amount), 0],
                [0, 0, 0, 1]]) @ self.MVM



    # [추가] 물리 결과(R, 위치)를 통째로 넣는 함수  (설계서 수식 17)
    def set_pose(self, R, position):
        """
        R: 3x3 회전 행렬 (물체 좌표 -> 월드 좌표, 열벡터 방식)
        position: 월드 위치 (3,)
        이 엔진은 '행벡터 방식'이라 (이동값이 맨 아래 줄)
        왼쪽 위 3x3 칸에는 R의 전치(R^T)를 넣어야 같은 회전이 된다.
        (rotate_y 행렬이 강의 슬라이드 회전 행렬의 전치 형태인 것과 같은 이유)
        """
        M = np.identity(4)
        M[:3, :3] = np.asarray(R).T
        M[3, :3] = np.asarray(position)
        self.MVM = np.matrix(M)
