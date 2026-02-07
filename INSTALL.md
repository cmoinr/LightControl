# 📦 Guía de Instalación - LightControl

## Instalación Rápida (Recomendado)

### Opción 1: ONE-CLICK installer (Más fácil)

```bash
cd LightControl
INSTALL.bat
```

Este script hará todo automáticamente:
1. ✅ Compila el C++ DLL (si falta)
2. ✅ Crea el ejecutable Python
3. ✅ Configura auto-inicio en Windows

**Listo!** El programa se iniciará automáticamente en cada reinicio.

---

## Instalación Manual (Si prefieres paso a paso)

### Paso 1: Compilar el C++ DLL

```bash
build\build.bat
```

**Resultado esperado:**
```
cpp\build\Release\LightControlCore.dll ✓
```

### Paso 2: Crear el Ícono

```bash
python build\create_icon.py
```

**Resultado esperado:**
```
python\resources\icons\icon.ico ✓
python\resources\icons\icon.png ✓
```

### Paso 3: Compilar Ejecutable Python

```bash
build\package.bat
```

**Resultado esperado:**
```
python\dist\LightControl.exe ✓
```

### Paso 4: Configurar Auto-Inicio

```bash
build\setup_autostart.bat "C:\ruta\completa\python\dist\LightControl.exe"
```

O simplemente ejecuta:
```bash
python\dist\LightControl.exe
```

Luego desde la app: `Menú > Configuración > Auto-iniciar con Windows`

---

## Uso Post-Instalación

### Ejecutar la Aplicación

```bash
python\dist\LightControl.exe
```

O busca **LightControl** en el Menú de Inicio.

### Hotkeys Globales

| Atajo | Acción |
|-------|--------|
| `Ctrl + Alt + +` | Aumentar brillo |
| `Ctrl + Alt + -` | Disminuir brillo |
| `Ctrl + Alt + D` | Toggle On/Off |

### Desabilitar Auto-Inicio

1. Abre **Task Manager** (`Ctrl + Shift + Esc`)
2. Ve a la pestaña **Startup**
3. Busca **LightControl**
4. Click derecho → **Disable**

O manualmente:

```bash
reg delete "HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run" /v "LightControl" /f
```

---

## Solución de Problemas

### "No se encuentra Python"
```bash
python --version
```
Si no funciona, instala Python desde [python.org](https://www.python.org)

### "No se encuentra Visual Studio"
El DLL se compiló en desarrollo. En producción no es necesario recompilar.

### El programa no inicia
1. Verifica que `LightControlCore.dll` existe en `python\dist\`
2. Ejecuta desde terminal para ver errores:
```bash
python\dist\LightControl.exe
```

### No funciona el dimming
- Si tienes multi-monitor, intenta en cada pantalla
- Algunos drivers gráficos requieren actualizarse
- El overlay podría no estar soportado (usará gamma fallback)

---

## Archivos Importantes Post-Instalación

```
python/dist/
├── LightControl.exe          ← Ejecutable principal
├── LightControlCore.dll      ← Core C++ (necesario)
└── [otras dependencias]

~/.lightcontrol/
└── settings.json             ← Configuración guardada
```

---

## Para Desarrolladores

### Reconstruir Después de Cambios en Python

```bash
build\package.bat
```

### Reconstruir Después de Cambios en C++

```bash
build\build.bat
```

### Develop Mode (Sin compilar)

```bash
cd python
python src\main.py
```

---

## Soporte

Si encuentras problemas:
1. Revisa `STATUS.md` para estado del proyecto
2. Verifica `BUILD.md` para compilación C++
3. Abre un issue en GitHub con:
   - Windows version (`ver`)
   - Python version (`python --version`)
   - Mensaje de error completo
