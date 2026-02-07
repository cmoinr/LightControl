"""
Configuration manager for LightControl settings.
Handles loading, saving, and managing user preferences.
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional


class ConfigManager:
    """
    Manages application configuration and settings persistence.

    Configuration is stored in JSON format at ~/.lightcontrol/settings.json
    """

    DEFAULT_CONFIG = {
        "brightness": 0.7,
        "auto_start": False,
        "ui_theme": "minecraft",
        "monitor_settings": {},  # Per-monitor brightness: {"0": 0.7, "1": 0.5}
        "window_position": None,  # {"x": 100, "y": 100}
        "start_minimized": False
    }

    def __init__(self, config_path: Optional[Path] = None):
        """
        Initialize the configuration manager.

        Args:
            config_path: Optional custom path to config file.
                        If None, uses default ~/.lightcontrol/settings.json
        """
        if config_path is None:
            self.config_dir = Path.home() / ".lightcontrol"
            self.config_file = self.config_dir / "settings.json"
        else:
            self.config_file = Path(config_path)
            self.config_dir = self.config_file.parent

        # Ensure config directory exists
        self.config_dir.mkdir(parents=True, exist_ok=True)

        # Load configuration
        self.settings = self._load()

    def _load(self) -> Dict[str, Any]:
        """
        Load configuration from file.

        Returns:
            Configuration dictionary
        """
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)

                # Merge with defaults to ensure all keys exist
                config = self.DEFAULT_CONFIG.copy()
                self._deep_update(config, loaded_config)
                return config

            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: Failed to load config from {self.config_file}: {e}")
                print("Using default configuration.")

        # Return default config if file doesn't exist or loading failed
        return self.DEFAULT_CONFIG.copy()

    def _deep_update(self, base: Dict, update: Dict) -> None:
        """
        Recursively update base dictionary with values from update dictionary.

        Args:
            base: Base dictionary to update
            update: Dictionary with new values
        """
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_update(base[key], value)
            else:
                base[key] = value

    def save(self) -> None:
        """
        Save current configuration to file.

        Raises:
            IOError: If save fails
        """
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Error: Failed to save config to {self.config_file}: {e}")
            raise

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value.

        Args:
            key: Configuration key (supports dot notation, e.g. "hotkeys.increase")
            default: Default value if key not found

        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.settings

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def set(self, key: str, value: Any) -> None:
        """
        Set a configuration value.

        Args:
            key: Configuration key (supports dot notation, e.g. "hotkeys.increase")
            value: Value to set
        """
        keys = key.split('.')
        config = self.settings

        for k in keys[:-1]:
            if k not in config or not isinstance(config[k], dict):
                config[k] = {}
            config = config[k]

        config[keys[-1]] = value

    def get_brightness(self, monitor_index: Optional[int] = None) -> float:
        """
        Get brightness setting for a monitor or global brightness.

        Args:
            monitor_index: Monitor index (0-based), or None for global brightness

        Returns:
            Brightness value (0.0 - 1.0)
        """
        if monitor_index is not None:
            monitor_key = str(monitor_index)
            if monitor_key in self.settings["monitor_settings"]:
                return self.settings["monitor_settings"][monitor_key]

        return self.settings["brightness"]

    def set_brightness(self, brightness: float, monitor_index: Optional[int] = None) -> None:
        """
        Set brightness for a monitor or globally.

        Args:
            brightness: Brightness value (0.0 - 1.0)
            monitor_index: Monitor index (0-based), or None for global brightness
        """
        # Clamp brightness to valid range
        brightness = max(0.0, min(1.0, brightness))

        if monitor_index is not None:
            monitor_key = str(monitor_index)
            self.settings["monitor_settings"][monitor_key] = brightness
        else:
            self.settings["brightness"] = brightness

    def get_hotkey(self, action: str) -> Optional[Dict[str, Any]]:
        """
        Get hotkey configuration for an action.

        Args:
            action: Action name ("increase", "decrease", "toggle")

        Returns:
            Hotkey configuration dict or None
        """
        return self.settings["hotkeys"].get(action)

    def set_hotkey(self, action: str, modifiers: list, key: str) -> None:
        """
        Set hotkey for an action.

        Args:
            action: Action name ("increase", "decrease", "toggle")
            modifiers: List of modifier keys (e.g. ["ctrl", "alt"])
            key: Key name (e.g. "+", "-", "d")
        """
        self.settings["hotkeys"][action] = {
            "modifiers": modifiers,
            "key": key
        }

    def is_auto_start_enabled(self) -> bool:
        """
        Check if auto-start is enabled.

        Returns:
            True if auto-start is enabled
        """
        return self.settings["auto_start"]

    def set_auto_start(self, enabled: bool) -> None:
        """
        Enable or disable auto-start.

        Args:
            enabled: True to enable, False to disable
        """
        self.settings["auto_start"] = enabled

    def get_window_position(self) -> Optional[Dict[str, int]]:
        """
        Get saved window position.

        Returns:
            Dictionary with "x" and "y" keys, or None
        """
        return self.settings["window_position"]

    def set_window_position(self, x: int, y: int) -> None:
        """
        Save window position.

        Args:
            x: X coordinate
            y: Y coordinate
        """
        self.settings["window_position"] = {"x": x, "y": y}

    def reset_to_defaults(self) -> None:
        """Reset all settings to default values."""
        self.settings = self.DEFAULT_CONFIG.copy()

    def __repr__(self) -> str:
        """String representation of config."""
        return f"ConfigManager(config_file='{self.config_file}')"
