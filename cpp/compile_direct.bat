@echo off
setlocal enabledelayedexpansion

echo ========================================
echo  LightControl C++ Direct Compilation
echo ========================================
echo.

REM Buscar vcvars64.bat
set VCVARS64=C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat

if not exist "%VCVARS64%" (
    echo ERROR: No se encontro vcvars64.bat
    echo Buscando en: %VCVARS64%
    pause
    exit /b 1
)

echo Configurando variables de Visual Studio...
call "%VCVARS64%" >nul 2>&1

cd /d "%~dp0"

echo Verificando que cl.exe este disponible...
where cl.exe >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: cl.exe no esta en el PATH
    pause
    exit /b 1
)

echo.
echo Compilando...
echo.

cl.exe /LD ^
    /Iinclude ^
    src/dimmer_core.cpp ^
    src/overlay_manager.cpp ^
    src/gamma_manager.cpp ^
    src/monitor_utils.cpp ^
    gdi32.lib user32.lib dwmapi.lib ^
    /Fe:LightControlCore.dll ^
    /W4 ^
    /D_CRT_SECURE_NO_WARNINGS ^
    /DUNICODE ^
    /D_UNICODE

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo  COMPILACION EXITOSA!
    echo  DLL generado: %cd%\LightControlCore.dll
    echo ========================================
    
    if not exist "build\Release" mkdir "build\Release"
    copy /Y "LightControlCore.dll" "build\Release\LightControlCore.dll"
    echo DLL copiado a: build\Release\LightControlCore.dll
) else (
    echo.
    echo ERROR en compilacion! (error code: %errorlevel%)
)

pause

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo  COMPILACION EXITOSA!
    echo  DLL generado: %cd%\LightControlCore.dll
    echo ========================================
    
    if not exist "build\Release" mkdir "build\Release"
    copy /Y "LightControlCore.dll" "build\Release\LightControlCore.dll"
    echo DLL copiado a: build\Release\LightControlCore.dll
) else (
    echo.
    echo ERROR en compilacion! (error code: %errorlevel%)
)

pause
