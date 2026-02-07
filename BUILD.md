# Guía de Compilación Detallada

Esta guía proporciona instrucciones paso a paso para compilar LightControl desde el código fuente.

## Tabla de Contenidos

- [Requisitos Previos](#requisitos-previos)
- [Instalación de Dependencias](#instalación-de-dependencias)
- [Compilación del C++ Core](#compilación-del-c-core)
- [Configuración del Entorno Python](#configuración-del-entorno-python)
- [Testing](#testing)
- [Empaquetado](#empaquetado)
- [Troubleshooting](#troubleshooting)

## Requisitos Previos

### Windows

- **Sistema Operativo**: Windows 10 (64-bit) o posterior
- **RAM**: Mínimo 4GB (8GB recomendado)
- **Espacio en Disco**: ~2GB para herramientas de desarrollo + ~500MB para el proyecto

### Herramientas de Desarrollo

1. **Visual Studio 2022**
   - Descarga: https://visualstudio.microsoft.com/downloads/
   - Versión: Community Edition (gratis) o superior
   - Workload requerido: "Desktop development with C++"

2. **CMake**
   - Descarga: https://cmake.org/download/
   - Versión mínima: 3.15
   - Durante instalación, marca "Add CMake to system PATH"

3. **Python**
   - Descarga: https://www.python.org/downloads/
   - Versión: 3.8 o superior (recomendado 3.10+)
   - Durante instalación, marca "Add Python to PATH"

4. **Git**
   - Descarga: https://git-scm.com/download/win
   - Opcional pero recomendado para control de versiones

## Instalación de Dependencias

### 1. Verificar Instalaciones

Abre PowerShell o Command Prompt y verifica:

```bash
# Verificar Visual Studio
"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"

# Verificar CMake
cmake --version

# Verificar Python
python --version

# Verificar pip
pip --version
```

### 2. Instalar Visual Studio C++ Tools

Si no tienes Visual Studio instalado:

1. Descarga el instalador de Visual Studio 2022 Community
2. Ejecuta el instalador
3. Selecciona "Desktop development with C++"
4. Asegúrate de que estos componentes estén marcados:
   - MSVC v143 - VS 2022 C++ x64/x86 build tools
   - Windows 10 SDK (última versión)
   - CMake tools for Windows
5. Instala (puede tomar 30-60 minutos)

### 3. Alternativa: Visual Studio Build Tools

Si no quieres instalar el IDE completo:

1. Descarga "Build Tools for Visual Studio 2022"
2. Durante instalación, selecciona "C++ build tools"
3. Incluye: MSVC, Windows SDK, CMake

## Compilación del C++ Core

### Método 1: Script Automático (Recomendado)

```bash
# Desde el directorio raíz del proyecto
cd LightControl
build\build.bat
```

El script hará:
1. Crear directorio `cpp/build`
2. Generar archivos de proyecto con CMake
3. Compilar en modo Release
4. Colocar el DLL en `cpp/build/Release/LightControlCore.dll`

### Método 2: Compilación Manual

```bash
cd LightControl\cpp

# Crear directorio de build
mkdir build
cd build

# Generar archivos de proyecto (Visual Studio 2022, x64)
cmake .. -G "Visual Studio 17 2022" -A x64

# Compilar en Release
cmake --build . --config Release

# Verificar output
dir Release\LightControlCore.dll
```

### Método 3: Usando Visual Studio IDE

```bash
cd LightControl\cpp
mkdir build
cd build
cmake .. -G "Visual Studio 17 2022" -A x64
```

Luego abre `LightControlCore.sln` con Visual Studio y compila (F7).

### Verificar Compilación Exitosa

Deberías ver:

```
cpp/
└── build/
    └── Release/
        └── LightControlCore.dll  (tamaño ~50-100 KB)
```

## Configuración del Entorno Python

### 1. Crear Entorno Virtual (Opcional pero Recomendado)

```bash
cd LightControl\python

# Crear venv
python -m venv venv

# Activar venv
venv\Scripts\activate

# Verificar
where python  # Debería mostrar la ruta dentro de venv
```

### 2. Instalar Dependencias

```bash
# Con venv activado (o sin venv)
pip install -r requirements.txt
```

Esto instalará:
- PyQt5 (framework UI)
- PyInstaller (para empaquetado)

### 3. Verificar Instalación

```python
python -c "from PyQt5.QtWidgets import QApplication; print('PyQt5 OK')"
python -c "import PyInstaller; print('PyInstaller OK')"
```

## Testing

### Probar el C++ DLL

Nota: Actualmente no hay tests unitarios C++, pero puedes verificar que el DLL carga correctamente:

```bash
cd LightControl\python

# Test básico de carga
python -c "from src.core.dimmer_wrapper import DimmerCore; dimmer = DimmerCore(); print(f'Monitores: {dimmer.get_monitor_count()}'); dimmer.cleanup()"
```

Si ves el número de monitores detectados, ¡funciona!

### Probar los Componentes Python

```python
# Test config manager
python -c "from src.core.config_manager import ConfigManager; cfg = ConfigManager(); print(cfg.settings)"

# Test hotkey manager (sin registrar hotkeys)
python -c "from src.core.hotkey_manager import HotkeyManager; hk = HotkeyManager(); print('HotkeyManager OK')"

# Test autostart manager
python -c "from src.core.autostart_manager import AutoStartManager; print(f'Auto-start: {AutoStartManager.is_enabled()}')"
```

## Empaquetado

### Crear Ejecutable Standalone

**Nota importante**: Antes de empaquetar, asegúrate de haber implementado completamente:
- `python/src/main.py` (entry point)
- `python/src/app.py` (QApplication setup)
- UI components (main_window.py, tray_icon.py, etc.)

Una vez implementado, usa:

```bash
# Desde el directorio raíz
build\package.bat
```

O manualmente:

```bash
cd LightControl

# Crear spec file
python -m PyInstaller --name=LightControl --onefile --windowed --add-binary="cpp/build/Release/LightControlCore.dll;." python/src/main.py

# Empaquetar
pyinstaller --clean LightControl.spec
```

El ejecutable estará en `dist/LightControl.exe`

### Verificar el Ejecutable

```bash
# Ejecutar
dist\LightControl.exe

# Verificar tamaño (debería ser ~20-50 MB)
dir dist\LightControl.exe
```

## Troubleshooting

### Error: "cmake no se reconoce como comando"

**Solución 1**: Agregar CMake al PATH manualmente

1. Busca la instalación de CMake (típicamente `C:\Program Files\CMake\bin`)
2. Panel de Control → Sistema → Configuración avanzada del sistema
3. Variables de entorno → Path (en System variables)
4. Agregar → `C:\Program Files\CMake\bin`
5. OK → Reiniciar terminal

**Solución 2**: Reinstalar CMake y marcar "Add to PATH"

### Error: "No suitable Visual Studio found"

Verifica que Visual Studio 2022 esté instalado con C++ tools:

```bash
# Listar generadores disponibles
cmake --help

# Debería incluir "Visual Studio 17 2022"
```

Si no aparece:
1. Abre Visual Studio Installer
2. Modify → Workloads
3. Marca "Desktop development with C++"
4. Install

### Error: "Python.h not found" o errores de PyQt5

Reinstala Python asegurándote de incluir:
- py launcher
- pip
- Add to PATH

Luego:

```bash
python -m pip install --upgrade pip
pip install --upgrade PyQt5
```

### Error: "LightControlCore.dll not found"

El wrapper Python busca el DLL en varias ubicaciones. Verifica:

```bash
# Desde python/src/core/
python -c "from dimmer_wrapper import DimmerCore; print('Buscando DLL...'); DimmerCore()"
```

Si falla, copia manualmente:

```bash
copy cpp\build\Release\LightControlCore.dll python\src\
```

### Error de Permisos al Compilar

Ejecuta Command Prompt o PowerShell como Administrador.

### Compilación Lenta

- Primera compilación: 2-5 minutos (normal)
- Compilaciones incrementales: 10-30 segundos
- Si es muy lento, cierra otras apps y verifica antivirus

### PyInstaller: "Failed to execute script"

Esto suele ocurrir por:
1. Falta el DLL en el paquete
2. Falta algún módulo Python
3. Error en main.py

Debug:

```bash
# Ejecutar sin --windowed para ver errores
pyinstaller --onefile --add-binary="cpp/build/Release/LightControlCore.dll;." python/src/main.py

# Ejecutar desde terminal
dist\main.exe
```

## Build Completo (All-in-One)

Script para build completo desde cero:

```bash
@echo off
echo ========================================
echo  LightControl Full Build Pipeline
echo ========================================

echo Step 1: Building C++ DLL...
call build\build.bat
if %errorlevel% neq 0 exit /b %errorlevel%

echo.
echo Step 2: Installing Python dependencies...
cd python
pip install -r requirements.txt
cd ..
if %errorlevel% neq 0 exit /b %errorlevel%

echo.
echo Step 3: Testing components...
python -c "from python.src.core.dimmer_wrapper import DimmerCore; print('DLL OK')"
if %errorlevel% neq 0 exit /b %errorlevel%

echo.
echo ========================================
echo  Build Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Implement remaining UI components
echo 2. Run: python python\src\main.py
echo 3. Package: build\package.bat
echo.
pause
```

Guarda esto como `build\full_build.bat`

## Siguiente Paso

Después de una compilación exitosa, el siguiente paso es implementar los componentes UI:

1. `python/src/main.py` - Entry point
2. `python/src/app.py` - QApplication setup
3. `python/src/ui/main_window.py` - Ventana principal
4. `python/src/ui/tray_icon.py` - System tray
5. `python/src/ui/styles/minecraft.qss` - Estilos

Ver el plan de implementación en `.claude/plans/cached-mixing-swan.md` para detalles.

---

**¿Problemas?** Abre un issue en GitHub o consulta la documentación de las herramientas:
- CMake: https://cmake.org/documentation/
- Visual Studio: https://docs.microsoft.com/en-us/visualstudio/
- PyQt5: https://www.riverbankcomputing.com/static/Docs/PyQt5/
- PyInstaller: https://pyinstaller.org/en/stable/
