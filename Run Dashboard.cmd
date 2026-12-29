@echo off
setlocal
cd /d "%~dp0"
set "RV32_RUNTIME=%LOCALAPPDATA%\RV32ArchitectureLab\Python312-v1"
set "RV32_ARCHIVE=%~dp0python-runtime-312.zip"
if exist "%RV32_RUNTIME%\python.exe" goto launch
if not exist "%RV32_ARCHIVE%" (
  echo Missing python-runtime-312.zip. Keep it next to this launcher.
  pause
  exit /b 1
)
echo Preparing the local Python runtime. This can take a minute on first launch.
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; [void][System.Reflection.Assembly]::LoadWithPartialName('System.IO.Compression.FileSystem'); [System.IO.Compression.ZipFile]::ExtractToDirectory($env:RV32_ARCHIVE,$env:RV32_RUNTIME)"
if errorlevel 1 goto failed
if not exist "%RV32_RUNTIME%\python.exe" goto failed
:launch
set "PYTHONHOME="
set "PYTHONPATH="
set "TCL_LIBRARY=%RV32_RUNTIME%\tcl\tcl8.6"
set "TK_LIBRARY=%RV32_RUNTIME%\tcl\tk8.6"
if /i "%~1"=="--check" goto check
"%RV32_RUNTIME%\python.exe" main.py
if errorlevel 1 (
  echo Dashboard failed to start.
  pause
  exit /b 1
)
exit /b 0
:check
"%RV32_RUNTIME%\python.exe" -c "import tkinter as tk; r=tk.Tk(); r.withdraw(); print('Tkinter ready:', tk.TkVersion); r.destroy()"
exit /b %errorlevel%
:failed
echo Could not prepare the local runtime. Check available disk space and try again.
pause
exit /b 1
