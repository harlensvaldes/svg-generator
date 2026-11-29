@echo off
setlocal
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"
py -3.12 -m studio.launcher
if errorlevel 1 (
  echo.
  echo No se pudo iniciar TrazoStudio. Revisa el mensaje anterior.
  pause
)
endlocal
