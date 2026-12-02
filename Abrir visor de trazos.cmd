@echo off
setlocal
chcp 65001 >nul
set "VISOR=%~dp0studio\herramientas\trazos-deterministas\viewer\index.html"
if not exist "%VISOR%" (
  echo.
  echo No se encuentra el visor de trazos:
  echo   %VISOR%
  pause
  exit /b 1
)
start "" "%VISOR%"
endlocal
