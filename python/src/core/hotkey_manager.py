"""
Global hotkey manager for Windows using RegisterHotKey API.
Allows registering system-wide keyboard shortcuts.
"""

import ctypes
from ctypes import wintypes
import threading
from typing import Callable, Dict, Optional

try:
    from PyQt5.QtCore import QObject, pyqtSignal
    HAS_PYQT = True
except ImportError:
    HAS_PYQT = False
    # Fallback for testing without PyQt5
    class QObject:
        pass
    def pyqtSignal(*args):
        return None


# Windows API constants
user32 = ctypes.windll.user32

# Virtual key codes
VK_CODES = {
    '+': 0xBB,  # OEM_PLUS
    '-': 0xBD,  # OEM_MINUS
    'd': 0x44,  # D key
    '=': 0xBB,  # Same as +
    '_': 0xBD,  # Same as -
}

# Modifier keys
MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_WIN = 0x0008
MOD_NOREPEAT = 0x4000  # Don't repeat when key is held down

MODIFIER_MAP = {
    'alt': MOD_ALT,
    'ctrl': MOD_CONTROL,
    'control': MOD_CONTROL,
    'shift': MOD_SHIFT,
    'win': MOD_WIN,
    'windows': MOD_WIN,
}


class HotkeyManager(QObject if HAS_PYQT else object):
    """
    Manages Windows global hotkeys using RegisterHotKey API.

    Emits signals when hotkeys are pressed (requires PyQt5).
    """

    if HAS_PYQT:
        hotkey_pressed = pyqtSignal(int)  # Emits hotkey ID when pressed

    def __init__(self):
        if HAS_PYQT:
            super().__init__()

        self._hotkeys: Dict[int, tuple] = {}  # hotkey_id -> (modifiers, vk_code)
        self._callbacks: Dict[int, Callable] = {}  # hotkey_id -> callback function
        self._thread: Optional[threading.Thread] = None
        self._running = False
        self._next_id = 1

    def register(self, modifiers: list, key: str, callback: Optional[Callable] = None) -> Optional[int]:
        """
        Register a global hotkey.

        Args:
            modifiers: List of modifier keys (e.g., ["ctrl", "alt"])
            key: Key to press (e.g., "+", "-", "d")
            callback: Optional callback function to call when hotkey is pressed

        Returns:
            Hotkey ID if successful, None otherwise
        """
        # Build modifier flags
        mod_flags = MOD_NOREPEAT  # Don't repeat
        for mod in modifiers:
            mod_lower = mod.lower()
            if mod_lower in MODIFIER_MAP:
                mod_flags |= MODIFIER_MAP[mod_lower]

        # Handle special characters that require SHIFT
        if key == '+':
            # '+' is actually '=' with SHIFT on QWERTY keyboards
            mod_flags |= MOD_SHIFT
            vk_code = 0xBB  # VK_OEM_PLUS (which is '=' without shift)
        elif key == '_':
            # '_' is '-' with SHIFT
            mod_flags |= MOD_SHIFT
            vk_code = 0xBD  # VK_OEM_MINUS
        else:
            # Get virtual key code for other keys
            vk_code = self._get_vk_code(key)
            if vk_code is None:
                print(f"Warning: Unknown key '{key}'")
                return None

        # Generate hotkey ID
        hotkey_id = self._next_id
        self._next_id += 1

        # Register with Windows
        if user32.RegisterHotKey(None, hotkey_id, mod_flags, vk_code):
            self._hotkeys[hotkey_id] = (mod_flags, vk_code)
            if callback:
                self._callbacks[hotkey_id] = callback
            print(f"Hotkey registered: ID={hotkey_id}, modifiers={mod_flags}, vk={hex(vk_code)}")
            return hotkey_id
        else:
            error = ctypes.GetLastError()
            print(f"Error: Failed to register hotkey '{key}' with modifiers {modifiers} (error {error}). "
                  f"The key combination may already be in use or unavailable.")
            return None

    def unregister(self, hotkey_id: int) -> bool:
        """
        Unregister a hotkey.

        Args:
            hotkey_id: Hotkey ID returned by register()

        Returns:
            True if successful, False otherwise
        """
        if hotkey_id in self._hotkeys:
            if user32.UnregisterHotKey(None, hotkey_id):
                del self._hotkeys[hotkey_id]
                if hotkey_id in self._callbacks:
                    del self._callbacks[hotkey_id]
                return True
        return False

    def unregister_all(self):
        """Unregister all hotkeys."""
        for hotkey_id in list(self._hotkeys.keys()):
            self.unregister(hotkey_id)

    def start_listener(self):
        """
        Start the message loop to listen for hotkey events.
        This should be called after all hotkeys are registered.
        """
        if self._running:
            return

        self._running = True
        self._thread = threading.Thread(target=self._message_loop, daemon=True)
        self._thread.start()

    def start(self):
        """Backward-compatible alias for start_listener."""
        self.start_listener()

    def stop_listener(self):
        """Stop the message loop."""
        if self._running:
            self._running = False
            # Post a quit message to exit the message loop
            user32.PostThreadMessageW(self._thread.ident, 0x0012, 0, 0)  # WM_QUIT
            if self._thread:
                self._thread.join(timeout=1.0)

    def stop(self):
        """Backward-compatible alias for stop_listener."""
        self.stop_listener()

    def _message_loop(self):
        """
        Windows message loop to process hotkey events.
        Runs in a separate thread.
        """
        msg = wintypes.MSG()

        while self._running:
            # GetMessage blocks until a message is available
            result = user32.GetMessageW(ctypes.byref(msg), None, 0, 0)

            if result == 0 or result == -1:
                # WM_QUIT or error
                break

            if msg.message == 0x0312:  # WM_HOTKEY
                hotkey_id = msg.wParam

                # Call callback if registered
                if hotkey_id in self._callbacks:
                    try:
                        self._callbacks[hotkey_id]()
                    except Exception as e:
                        print(f"Error in hotkey callback: {e}")

                # Emit PyQt signal if available
                if HAS_PYQT and hasattr(self, 'hotkey_pressed'):
                    self.hotkey_pressed.emit(hotkey_id)

            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))

    def _get_vk_code(self, key: str) -> Optional[int]:
        """
        Get virtual key code for a key.

        Args:
            key: Key character or name

        Returns:
            Virtual key code or None if unknown
        """
        key_lower = key.lower()

        # Check predefined codes
        if key in VK_CODES:
            return VK_CODES[key]

        # Single letter (A-Z)
        if len(key) == 1 and key.isalpha():
            return ord(key.upper())

        # Single digit (0-9)
        if len(key) == 1 and key.isdigit():
            return ord(key)

        # Try VkKeyScan for other characters
        vk = user32.VkKeyScanW(ord(key))
        if vk != -1:
            return vk & 0xFF

        return None

    def __del__(self):
        """Destructor - cleanup hotkeys."""
        self.stop_listener()
        self.unregister_all()
