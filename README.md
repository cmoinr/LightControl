# LightControl 🌙

Control avanzado de brillo para Windows que permite oscurecer la pantalla más allá de los límites nativos del sistema operativo. Ideal para reducir la fatiga ocular durante sesiones nocturnas de trabajo o lectura.

## Características

- **Oscurecimiento avanzado** — Dimming más allá del límite nativo de Windows
- **Atajos de teclado globales** — Control sin necesidad de abrir la aplicación
- **Multi-monitor** — Soporte completo para múltiples pantallas
- **Auto-inicio** — Se inicia automáticamente con Windows
- **Sistema tray** — Acceso rápido desde la bandeja del sistema
- **Bajo consumo** — <1% de uso de CPU cuando está inactivo

## Arquitectura

LightControl usa una arquitectura híbrida para máximo rendimiento:

- **C++ Core** — Gestión de overlays transparentes y gamma ramp usando Win32 API
- **Python UI** — Interfaz gráfica con PyQt5
- **ctypes Bridge** — Integración entre C++ y Python

### Métodos de Dimming

1. **Overlay** — Ventana transparente layered sobre el escritorio (principal)
2. **Gamma Ramp** — Ajuste de curva gamma como fallback

## Requisitos

- Windows 10/11 (64-bit)
- Visual Studio 2022 con C++ Desktop Development (para compilar)
- CMake 3.15+
- Python 3.8+

## Instalación

### Instalación Automática (Recomendado)

```bash
INSTALL.bat
```

Este script compila el C++ DLL, crea el ejecutable Python y configura el auto-inicio en Windows.

### Instalación Manual

Ver [BUILD.md](BUILD.md) para instrucciones detalladas de compilación manual.

## Uso

### Atajos de Teclado (Por Defecto)

- **Ctrl + Alt + +** — Incrementar brillo
- **Ctrl + Alt + -** — Decrementar brillo
- **Ctrl + Alt + D** — Toggle dimming

### Interfaz

- **Sistema Tray** — Haz clic derecho en el icono para acceder a las opciones
- **Ventana Principal** — Controles deslizantes para ajuste fino del brillo

## Estructura del Proyecto

```
LightControl/
├── cpp/                  # C++ Core (DLL)
│   ├── include/          # Headers
│   ├── src/              # Implementación
│   └── CMakeLists.txt    # Configuración CMake
├── python/               # Python UI
│   ├── src/              # Código fuente
│   │   ├── core/         # Wrappers y lógica
│   │   └── ui/           # Interfaz PyQt5
│   └── requirements.txt  # Dependencias Python
├── build/                # Scripts de build
└── config/               # Configuración
```

## Desarrollo

### Ejecutar en Modo Desarrollo

```bash
cd python
python src/main.py
```

### Compilar C++ DLL

```bash
build\build.bat
```

### Crear Ejecutable

```bash
build\package.bat
```

El ejecutable estará en `python/dist/LightControl.exe`

## Licencia

Este proyecto está bajo licencia MIT. Ver el archivo LICENSE para más detalles.

## Contribuciones

Las contribuciones son bienvenidas. Por favor, abre un issue primero para discutir los cambios que te gustaría hacer.
- Programación C++ de sistema (Windows API)
- Integración C++/Python via ctypes
- Desarrollo de UI con PyQt5
- CMake build systems
- Empaquetado de aplicaciones Windows

Si este proyecto te ayudó, considera darle una ⭐!
