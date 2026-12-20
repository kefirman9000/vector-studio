@echo off
cd /d "%~dp0"
where py >nul 2>nul && (set PY=py) || (set PY=python)
%PY% -m pip install -q -r requirements.txt pyinstaller
%PY% -m PyInstaller --noconfirm --onefile --splash assets\splash.png --windowed --name VectorStudio --collect-data sv_ttk --collect-submodules keyring --hidden-import paramiko --hidden-import pyclipper --collect-all imageio_ffmpeg --collect-all cairo app.py
echo.
echo Built dist\VectorStudio.exe
pause
