"""
main.py
Spin Physics Engine 실행 파일 (Practice 10의 BackFaceCulling.py를 바탕으로 만듦)

실행:  SpinEngine 폴더에서  python main.py
조작:  TAB 장면 바꾸기 (Flip <-> Curveball)
       W/S/A/D 카메라 이동, Q/E 카메라 회전, M 마우스로 둘러보기, F12 스크린샷, ESC 종료
       장면별 조작키는 game/flip_scene.py, game/curveball_scene.py 맨 위 참고

게임 루프 (LN02):  입력 -> 갱신(카메라, 물리) -> 그리기 -> 화면 교체
"""
import pygame
from pygame.locals import DOUBLEBUF, OPENGL
from OpenGL.GL import *

from engine.Camera import Camera
from engine.Transform import Transform
from game.flip_scene import FlipScene
from game.curveball_scene import CurveballScene

WIDTH, HEIGHT = 1000, 700


def setup_opengl():
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_NORMALIZE)
    # [중요] 조명이 켜져 있으면 glColor가 무시되므로, glColor를 재질 색으로 쓰게 한다
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
    glLightfv(GL_LIGHT0, GL_AMBIENT, (0.35, 0.35, 0.35, 1.0))
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.85, 0.85, 0.85, 1.0))
    glClearColor(0.93, 0.94, 0.96, 1.0)


def begin_frame(camera):
    glViewport(0, 0, WIDTH, HEIGHT)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glMatrixMode(GL_PROJECTION)
    glLoadMatrixf(camera.get_PPM())
    glMatrixMode(GL_MODELVIEW)
    # 빛 방향을 월드에 고정: 뷰 행렬을 넣은 뒤 빛 위치를 정한다 (w=0 이면 방향광)
    glLoadMatrixf(camera.get_VM())
    glLightfv(GL_LIGHT0, GL_POSITION, (0.4, 1.0, 0.7, 0.0))


def reset_camera(camera, scene):
    """장면마다 정해 둔 카메라 위치로 되돌린다"""
    (x, y, z), pitch, yaw = scene.camera_pose
    camera.transform = Transform()
    camera.transform.update_position(pygame.Vector3(x, y, z))   # 1) 세상을 카메라 반대로 옮기고
    camera.transform.rotate_y(yaw)                              # 2) 좌우로 돌리고
    camera.transform.rotate_x(pitch)                            # 3) 아래로 숙인다


def save_screenshot(path):
    data = glReadPixels(0, 0, WIDTH, HEIGHT, GL_RGB, GL_UNSIGNED_BYTE)
    image = pygame.image.fromstring(data, (WIDTH, HEIGHT), "RGB", True)
    pygame.image.save(image, path)


def main():
    pygame.init()
    pygame.display.set_mode((WIDTH, HEIGHT), DOUBLEBUF | OPENGL)
    setup_opengl()

    camera = Camera(50, WIDTH / HEIGHT, 0.1, 100.0)
    scenes = [FlipScene(), CurveballScene()]
    index = 0
    scene = scenes[index]
    reset_camera(camera, scene)

    clock = pygame.time.Clock()
    shot_count = 0
    take_shot = False
    done = False
    while not done:
        # 1. 입력
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                done = True
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                done = True
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_TAB:
                index = (index + 1) % len(scenes)
                scene = scenes[index]
                reset_camera(camera, scene)
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                grab = pygame.mouse.get_visible()
                pygame.event.set_grab(grab)
                pygame.mouse.set_visible(not grab)
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F12:
                take_shot = True
            else:
                scene.handle_event(event)

        # 2. 갱신
        frame_dt = min(clock.tick(60) / 1000.0, 0.1)
        camera.update()
        scene.update(frame_dt)

        # 3. 그리기
        begin_frame(camera)
        for obj in scene.objects:
            obj.update(camera)
        scene.draw_debug(camera)
        pygame.display.set_caption(scene.status())
        if take_shot:                      # 다 그린 뒤, 화면 교체 전에 저장
            shot_count += 1
            save_screenshot(f"screenshot_{shot_count}.png")
            take_shot = False

        # 4. 화면 교체
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
