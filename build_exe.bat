@echo off
rem SpinEngine 실행 파일(exe) 만들기
rem SpinEngine 폴더에서 이 파일을 더블클릭하거나, 터미널에서 build_exe.bat 를 실행한다
chcp 65001 > nul
cd /d "%~dp0"

rem python 명령이 없으면 py 런처를 쓴다
set PY=python
where python >nul 2>nul || set PY=py

%PY% -m pip install --upgrade pyinstaller numpy pygame PyOpenGL

rem --onefile : exe 파일 하나로
rem --windowed : 검은 콘솔 창 없이 게임 창만
rem --collect-submodules OpenGL : PyOpenGL이 실행 중에 불러오는 모듈까지 포함
rem --exclude-module matplotlib : 그래프용 라이브러리는 게임에 필요 없어서 제외 (용량 줄이기)
rem --exclude-module pkg_resources : 일부 환경에서 exe 실행 시 에러를 내는 모듈이라 제외
%PY% -m PyInstaller --noconfirm --onefile --windowed --name SpinEngine --collect-submodules OpenGL --exclude-module matplotlib --exclude-module pkg_resources main.py

echo.
echo 완료: dist\SpinEngine.exe
pause
