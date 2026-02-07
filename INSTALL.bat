@echo off
REM Script ONE-CLICK para instalar LightControl
REM Este script:
REM   1. Compila el C++ DLL (si no existe)
REM   2. Crea el ejecutable Python
REM   3. Configura auto-inicio en Windows

setlocal enabledelayedexpansion

REM Obtener directorio del script
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

echo.
echo.
echo    ███╗   ███╗██╗       ██╗ ██████╗██╗  ██╗████████╗██████╗ ██╗
echo    ████╗ ████║██║       ██║██╔════╝██║  ██║╚══██╔══╝██╔══██╗██║
echo    ██╔████╔██║██║       ██║██║     ███████║   ██║   ██████╔╝██║
echo    ██║╚██╔╝██║██║       ██║██║     ██╔══██║   ██║   ██╔══██╗██║
echo    ██║ ╚═╝ ██║███████╗  ██║╚██████╗██║  ██║   ██║   ██║  ██║███████╗
echo    ╚═╝     ╚═╝╚══════╝  ╚═╝ ╚═════╝╚═╝  ╚═╝   ╚═╝   ╚═╝  ╚═╝╚══════╝
echo.
echo  LightControl Installation Script
echo.

REM Paso 1: Compilar C++
echo [1/3] Verificando C++ DLL...
if not exist "cpp\build\Release\LightControlCore.dll" (
    echo      DLL no encontrado, compilando...
    call "%SCRIPT_DIR%build\build.bat"
    if errorlevel 1 (
        echo ERROR: Compilacion C++ falló
        pause
        exit /b 1
    )
) else (
    echo      DLL encontrado OK!
)

REM Paso 2: Compilar ejecutable Python
echo.
echo [2/3] Creando ejecutable Python...
call "%SCRIPT_DIR%build\package.bat"
if errorlevel 1 (
    echo ERROR: Compilacion Python falló
    pause
    exit /b 1
)

REM Paso 3: Configurar auto-inicio
echo.
echo [3/3] Configurando auto-inicio...
call "%SCRIPT_DIR%build\setup_autostart.bat" "%CD%\python\dist\LightControl.exe"
if errorlevel 1 (
    echo ERROR: Fallo configurar auto-inicio
    pause
    exit /b 1
)

echo.
echo ========================================
echo INSTALACION COMPLETADA!
echo ========================================
echo.
echo El ejecutable esta en:
echo   %CD%\python\dist\LightControl.exe
echo.
echo Puedes:
echo   1. Ejecutarlo ahora: python\dist\LightControl.exe
echo   2. Crear un acceso directo en el escritorio
echo   3. Se iniciara automaticamente al arrancar Windows
echo.
echo Hotkeys disponibles:
echo   Ctrl + Alt + +  : Aumentar brillo
echo   Ctrl + Alt + -  : Disminuir brillo
echo   Ctrl + Alt + D  : Toggle encendido/apagado
echo.
pause
