@echo off
setlocal enabledelayedexpansion

REM Compilar archivos .cpp directamente con cl.exe
set SOURCES=src\dimmer_core.cpp src\overlay_manager.cpp src\gamma_manager.cpp src\monitor_utils.cpp
set HEADERS=/Iinclude

REM Librerias Windows
set LIBS=gdi32.lib user32.lib dwmapi.lib

REM Directorios del SDK de Windows (reemplaza con tu versión)
REM Intenta detectar automaticamente
for /f "tokens=*" %%A in ('dir /s "C:\Program Files (x86)\Windows Kits\*" /B /D 2^>nul ^| findstr /R ".*" ^| head -1') do (
    set SDK_PATH=%%A
)

cd /d "%~dp0"
echo Compilando C++ directamente...
echo.

REM Intenta compilar (las variables INCLUDE y LIB ya deben estar en el PATH de x64 Native Tools)
cl.exe /LD %HEADERS% %SOURCES% %LIBS% /Fe:LightControlCore.dll /W4 /permissive-

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo  Compilacion exitosa!
    echo  DLL generado: %cd%\LightControlCore.dll
    echo ========================================
    
    REM Copiar DLL a carpeta build\Release para compatibilidad
    if not exist "build\Release" mkdir "build\Release"
    copy /Y "LightControlCore.dll" "build\Release\LightControlCore.dll"
    echo DLL copiado a: build\Release\LightControlCore.dll
) else (
    echo.
    echo ERROR en compilacion!
    echo asegurate de ejecutar este script desde:
    echo "x64 Native Tools Command Prompt for VS 2022"
    echo.
)

pause