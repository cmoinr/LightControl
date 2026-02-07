"""
Main UI window — Minecraft / Pixel Neon style.
"""

from PyQt5 import QtWidgets, QtCore, QtGui


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, brightness, monitor_count, on_brightness_change, on_toggle, on_quit):
        super().__init__()

        self._on_brightness_change = on_brightness_change
        self._on_toggle = on_toggle
        self._on_quit = on_quit
        self._enabled = True

        self.setWindowTitle("LightControl")
        self.setFixedSize(500, 420)

        central = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(16)
        central.setLayout(layout)
        self.setCentralWidget(central)

        # ── Title ──
        self.title_label = QtWidgets.QLabel("LIGHTCONTROL")
        self.title_label.setObjectName("title")
        self.title_label.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(self.title_label)

        # ── Big brightness value ──
        self.value_label = QtWidgets.QLabel("")
        self.value_label.setObjectName("value")
        self.value_label.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(self.value_label)

        # ── Slider ──
        self.slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.slider.setMinimum(40)
        self.slider.setMaximum(100)
        self.slider.setMinimumHeight(32)
        self.slider.valueChanged.connect(self._on_slider_changed)
        layout.addWidget(self.slider)

        # ── Presets label ──
        presets_label = QtWidgets.QLabel("[ PRESETS ]")
        presets_label.setObjectName("presets-label")
        layout.addWidget(presets_label)

        # ── Preset buttons row ──
        presets_row = QtWidgets.QHBoxLayout()
        presets_row.setSpacing(8)

        self.preset_buttons = {}
        presets = [
            ("NOCTURNO", 0.4, "preset"),
            ("NOCHE",    0.55, "preset-magenta"),
            ("NORMAL",   0.75, "preset"),
            ("TRABAJO",  1.0, "preset-magenta"),
        ]

        for label, value, style_id in presets:
            btn = QtWidgets.QPushButton(label)
            btn.setObjectName(style_id)
            btn.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
            btn.clicked.connect(lambda checked, v=value: self._set_preset(v))
            presets_row.addWidget(btn)
            self.preset_buttons[label] = (btn, value)

        layout.addLayout(presets_row)

        # ── Action buttons row ──
        button_row = QtWidgets.QHBoxLayout()
        button_row.setSpacing(12)

        self.toggle_button = QtWidgets.QPushButton("ESTADO: ON")
        self.toggle_button.setObjectName("toggle-btn")
        self.toggle_button.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
        self.toggle_button.clicked.connect(self._on_toggle_clicked)
        button_row.addWidget(self.toggle_button)

        self.quit_button = QtWidgets.QPushButton("SALIR")
        self.quit_button.setObjectName("quit-btn")
        self.quit_button.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
        self.quit_button.clicked.connect(self._on_quit)
        button_row.addWidget(self.quit_button)

        layout.addLayout(button_row)

        # ── Apply initial state ──
        self.update_brightness(brightness)
        self.update_enabled(self._enabled)

    # ── Slots / helpers ──

    def _on_slider_changed(self, value):
        # Convert slider value (40-100) to brightness fraction (0.4-1.0)
        brightness = value / 100.0
        self.value_label.setText(f"{value}%")
        self._on_brightness_change(brightness)
        self._refresh_preset_highlights()

    def _set_preset(self, value):
        self._on_brightness_change(value)

    def _on_toggle_clicked(self):
        self._on_toggle()

    def _refresh_preset_highlights(self):
        """Highlight the preset button that matches the current slider value."""
        current = self.slider.value()
        for _label, (btn, value) in self.preset_buttons.items():
            is_active = int(round(value * 100)) == current
            btn.setProperty("active", is_active)
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def update_brightness(self, brightness):
        # Map brightness fraction (0.0-1.0) to slider range (40-100)
        # Minimum brightness is 40%, so clamp values below 0.4 to 0.4
        clamped_brightness = max(0.4, min(1.0, brightness))
        percent = int(round(clamped_brightness * 100))
        self.slider.blockSignals(True)
        self.slider.setValue(percent)
        self.slider.blockSignals(False)
        self.value_label.setText(f"{percent}%")
        self._refresh_preset_highlights()

    def update_enabled(self, enabled):
        self._enabled = enabled
        state = "ON" if enabled else "OFF"
        self.toggle_button.setText(f"ESTADO: {state}")
        self.toggle_button.setProperty("active", enabled)
        self.toggle_button.style().unpolish(self.toggle_button)
        self.toggle_button.style().polish(self.toggle_button)

    def closeEvent(self, event):
        self.hide()
        event.ignore()
