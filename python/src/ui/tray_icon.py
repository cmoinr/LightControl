"""
System tray integration.
"""

from PyQt5 import QtWidgets, QtGui


class TrayIcon(QtWidgets.QSystemTrayIcon):
    def __init__(self, main_window, app_controller):
        icon = main_window.style().standardIcon(QtWidgets.QStyle.SP_ComputerIcon)
        super().__init__(QtGui.QIcon(icon))

        self._main_window = main_window
        self._app_controller = app_controller

        menu = QtWidgets.QMenu()

        self.action_toggle_window = menu.addAction("Show/Hide")
        self.action_toggle_window.triggered.connect(self._toggle_window)

        self.action_increase = menu.addAction("Brightness +")
        self.action_increase.triggered.connect(self._app_controller.increase_brightness)

        self.action_decrease = menu.addAction("Brightness -")
        self.action_decrease.triggered.connect(self._app_controller.decrease_brightness)

        self.action_toggle = menu.addAction("Toggle Dimming")
        self.action_toggle.triggered.connect(self._app_controller.toggle_enabled)

        menu.addSeparator()

        self.action_quit = menu.addAction("Quit")
        self.action_quit.triggered.connect(self._app_controller.shutdown)

        self.setContextMenu(menu)
        self.activated.connect(self._on_activated)

    def _toggle_window(self):
        if self._main_window.isVisible():
            self._main_window.hide()
        else:
            self._main_window.show()
            self._main_window.raise_()
            self._main_window.activateWindow()

    def _on_activated(self, reason):
        if reason == QtWidgets.QSystemTrayIcon.Trigger:
            self._toggle_window()
