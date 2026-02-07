"""
Auto-start manager for Windows registry.
Handles adding/removing the application from Windows startup.
"""

import winreg
import sys
import os
from typing import Optional


class AutoStartManager:
    """
    Manages Windows registry auto-start entry.

    Adds/removes the application from Windows startup via the Run registry key.
    """

    REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
    APP_NAME = "LightControl"

    @staticmethod
    def is_enabled() -> bool:
        """
        Check if auto-start is enabled.

        Returns:
            True if auto-start entry exists, False otherwise
        """
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                AutoStartManager.REG_PATH,
                0,
                winreg.KEY_READ
            )
            try:
                value, _ = winreg.QueryValueEx(key, AutoStartManager.APP_NAME)
                winreg.CloseKey(key)
                return True
            except FileNotFoundError:
                winreg.CloseKey(key)
                return False
        except OSError:
            return False

    @staticmethod
    def enable(minimized: bool = True) -> bool:
        """
        Enable auto-start.

        Args:
            minimized: If True, starts the app minimized to tray

        Returns:
            True if successful, False otherwise
        """
        try:
            # Get executable path
            exe_path = AutoStartManager._get_exe_path()
            if not exe_path:
                print("Error: Could not determine executable path")
                return False

            # Build command with optional --minimized flag
            command = f'"{exe_path}"'
            if minimized:
                command += ' --minimized'

            # Open registry key
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                AutoStartManager.REG_PATH,
                0,
                winreg.KEY_WRITE
            )

            # Set value
            winreg.SetValueEx(
                key,
                AutoStartManager.APP_NAME,
                0,
                winreg.REG_SZ,
                command
            )

            winreg.CloseKey(key)
            return True

        except OSError as e:
            print(f"Error enabling auto-start: {e}")
            return False

    @staticmethod
    def disable() -> bool:
        """
        Disable auto-start.

        Returns:
            True if successful, False otherwise
        """
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                AutoStartManager.REG_PATH,
                0,
                winreg.KEY_WRITE
            )

            try:
                winreg.DeleteValue(key, AutoStartManager.APP_NAME)
                winreg.CloseKey(key)
                return True
            except FileNotFoundError:
                # Entry doesn't exist - that's fine
                winreg.CloseKey(key)
                return True

        except OSError as e:
            print(f"Error disabling auto-start: {e}")
            return False

    @staticmethod
    def get_command() -> Optional[str]:
        """
        Get the current auto-start command.

        Returns:
            Command string if auto-start is enabled, None otherwise
        """
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                AutoStartManager.REG_PATH,
                0,
                winreg.KEY_READ
            )
            try:
                value, _ = winreg.QueryValueEx(key, AutoStartManager.APP_NAME)
                winreg.CloseKey(key)
                return value
            except FileNotFoundError:
                winreg.CloseKey(key)
                return None
        except OSError:
            return None

    @staticmethod
    def _get_exe_path() -> Optional[str]:
        """
        Get the path to the application executable.

        Returns:
            Path to executable or None if cannot be determined
        """
        # If frozen (PyInstaller)
        if getattr(sys, 'frozen', False):
            return sys.executable

        # If running from script
        # Note: For development, we can't auto-start the script directly
        # We'd need to create a shortcut to python.exe with the script path
        script_path = os.path.abspath(sys.argv[0])
        if script_path.endswith('.py'):
            # Return path wrapped in python.exe call
            python_exe = sys.executable
            return f'"{python_exe}" "{script_path}"'

        return sys.executable
