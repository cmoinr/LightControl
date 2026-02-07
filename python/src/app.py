"""
Application bootstrap and orchestration.
"""

import sys
import os
from pathlib import Path

from PyQt5 import QtWidgets, QtCore

from core.config_manager import ConfigManager
from core.dimmer_wrapper import DimmerCore

from ui.main_window import MainWindow
from ui.tray_icon import TrayIcon


def get_resource_path(relative_path):
    """Get absolute path to resource, works for dev and PyInstaller"""
    try:
        # PyInstaller crea una carpeta temporal y guarda el path en _MEIPASS
        base_path = sys._MEIPASS
    except AttributeError:
        # En desarrollo, usar el directorio del script
        base_path = Path(__file__).parent
    
    return os.path.join(base_path, relative_path)


class LightControlApp:
    def __init__(self, start_minimized=False):
        self._start_minimized = start_minimized
        self._app = QtWidgets.QApplication(sys.argv)
        self._app.setApplicationName("LightControl")

        self._load_stylesheet()

        self.config = ConfigManager()
        self.dimmer = DimmerCore()
        self.monitor_count = self.dimmer.get_monitor_count()

        self.enabled = True
        self.use_gamma = not self.dimmer.is_overlay_supported()
        self.brightness = self.config.get_brightness()

        self._init_dimmer()
        self._init_ui()

    def _init_dimmer(self):
        for index in range(self.monitor_count):
            if self.use_gamma:
                if self.dimmer.is_gamma_supported(index):
                    self.dimmer.set_gamma_brightness(index, self.brightness)
            else:
                self.dimmer.create_overlay(index)
                self.dimmer.show_overlay(index, True)
                self.dimmer.set_brightness(index, self.brightness)

    def _init_ui(self):
        self.main_window = MainWindow(
            brightness=self.brightness,
            monitor_count=self.monitor_count,
            on_brightness_change=self.set_brightness,
            on_toggle=self.toggle_enabled,
            on_quit=self.shutdown,
        )

        self.tray_icon = TrayIcon(self.main_window, self)
        self.tray_icon.show()

        if self._start_minimized or self.config.settings.get("start_minimized"):
            self.main_window.hide()
        else:
            self.main_window.show()

        window_pos = self.config.get_window_position()
        if window_pos:
            self.main_window.move(window_pos["x"], window_pos["y"])

    def _load_stylesheet(self):
        style_path = get_resource_path(os.path.join("ui", "styles", "main.qss"))
        if os.path.exists(style_path):
            with open(style_path, 'r', encoding='utf-8') as f:
                self._app.setStyleSheet(f.read())
        else:
            print(f"WARNING: Stylesheet not found at {style_path}")

    def apply_brightness(self):
        for index in range(self.monitor_count):
            if self.use_gamma:
                if self.enabled:
                    self.dimmer.set_gamma_brightness(index, self.brightness)
                else:
                    self.dimmer.restore_gamma(index)
            else:
                self.dimmer.show_overlay(index, self.enabled)
                if self.enabled:
                    self.dimmer.set_brightness(index, self.brightness)

    def set_brightness(self, value):
        # Clamp brightness to 40%-100% range (0.4-1.0)
        self.brightness = max(0.4, min(1.0, value))
        self.config.set_brightness(self.brightness)
        self.config.save()
        if self.enabled:
            self.apply_brightness()
        self.main_window.update_brightness(self.brightness)

    def increase_brightness(self):
        """Increase brightness by 5%"""
        self.set_brightness(self.brightness + 0.05)

    def decrease_brightness(self):
        """Decrease brightness by 5%"""
        self.set_brightness(self.brightness - 0.05)

    def toggle_enabled(self):
        self.enabled = not self.enabled
        self.apply_brightness()
        self.main_window.update_enabled(self.enabled)

    def shutdown(self):
        try:
            if self.use_gamma:
                for index in range(self.monitor_count):
                    self.dimmer.restore_gamma(index)
            else:
                for index in range(self.monitor_count):
                    self.dimmer.destroy_overlay(index)
        finally:
            self.dimmer.cleanup()

        pos = self.main_window.pos()
        self.config.set_window_position(pos.x(), pos.y())
        self.config.save()

        QtCore.QTimer.singleShot(0, self._app.quit)

    def run(self):
        return self._app.exec_()


if __name__ == "__main__":
    raise SystemExit(LightControlApp().run())
