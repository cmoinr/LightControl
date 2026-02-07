"""
Wrapper for LightControlCore.dll using ctypes.
Provides a Pythonic interface to the C++ dimming functionality.
"""

import ctypes
from ctypes import c_int, c_float, c_bool, c_char_p, c_ushort, POINTER
import sys
import os
from pathlib import Path
from typing import Optional, Tuple


class DimmerCore:
    """
    Python wrapper for the LightControlCore C++ DLL.

    Usage:
        dimmer = DimmerCore()
        dimmer.create_overlay(0)  # Create overlay for monitor 0
        dimmer.set_brightness(0, 0.5)  # Set brightness to 50%
        dimmer.cleanup()
    """

    # Error codes from C++
    DIMMER_SUCCESS = 0
    DIMMER_ERROR_NOT_INIT = -1
    DIMMER_ERROR_INVALID_ARG = -2
    DIMMER_ERROR_NO_MONITOR = -3
    DIMMER_ERROR_CREATE_FAIL = -4
    DIMMER_ERROR_SET_FAIL = -5
    DIMMER_ERROR_NOT_SUPPORT = -6

    def __init__(self, dll_path: Optional[str] = None):
        """
        Initialize the DimmerCore wrapper and load the DLL.

        Args:
            dll_path: Optional path to the DLL. If None, searches standard locations.

        Raises:
            FileNotFoundError: If the DLL cannot be found
            RuntimeError: If initialization fails
        """
        if dll_path is None:
            dll_path = self._find_dll()

        try:
            self._dll = ctypes.CDLL(dll_path)
        except OSError as e:
            raise RuntimeError(f"Failed to load LightControlCore.dll: {e}")

        self._setup_functions()

        # Initialize the dimmer
        result = self._dll.DimmerInit()
        if result != self.DIMMER_SUCCESS:
            error_msg = self.get_last_error()
            raise RuntimeError(f"Failed to initialize dimmer core: {error_msg}")

    def _find_dll(self) -> str:
        """
        Find the LightControlCore.dll in various locations.

        Returns:
            Path to the DLL

        Raises:
            FileNotFoundError: If DLL not found in any location
        """
        # Possible DLL locations
        possible_paths = [
            # Development: DLL in cpp/build/Release
            Path(__file__).parent.parent.parent.parent / "cpp" / "build" / "Release" / "LightControlCore.dll",

            # PyInstaller bundle: DLL packaged alongside
            Path(sys._MEIPASS) / "LightControlCore.dll" if hasattr(sys, '_MEIPASS') else None,

            # System installation: DLL in program directory
            Path(sys.executable).parent / "LightControlCore.dll" if getattr(sys, 'frozen', False) else None,

            # Current directory
            Path.cwd() / "LightControlCore.dll",
        ]

        for path in possible_paths:
            if path and path.exists():
                return str(path)

        raise FileNotFoundError(
            "LightControlCore.dll not found. Please build the C++ component first. "
            "Searched locations:\n" + "\n".join(str(p) for p in possible_paths if p)
        )

    def _setup_functions(self):
        """Define function signatures for all DLL exports."""

        # Initialization
        self._dll.DimmerInit.argtypes = []
        self._dll.DimmerInit.restype = c_int

        self._dll.DimmerCleanup.argtypes = []
        self._dll.DimmerCleanup.restype = None

        # Overlay functions
        self._dll.OverlayCreate.argtypes = [c_int]
        self._dll.OverlayCreate.restype = c_int

        self._dll.OverlaySetOpacity.argtypes = [c_int, c_float]
        self._dll.OverlaySetOpacity.restype = c_int

        self._dll.OverlayShow.argtypes = [c_int, c_bool]
        self._dll.OverlayShow.restype = c_int

        self._dll.OverlayDestroy.argtypes = [c_int]
        self._dll.OverlayDestroy.restype = c_int

        # Gamma ramp functions
        self._dll.GammaGet.argtypes = [c_int, POINTER(c_ushort)]
        self._dll.GammaGet.restype = c_int

        self._dll.GammaSet.argtypes = [c_int, c_float]
        self._dll.GammaSet.restype = c_int

        self._dll.GammaRestore.argtypes = [c_int]
        self._dll.GammaRestore.restype = c_int

        # Monitor functions
        self._dll.MonitorGetCount.argtypes = []
        self._dll.MonitorGetCount.restype = c_int

        self._dll.MonitorGetInfo.argtypes = [c_int, POINTER(c_int), POINTER(c_int),
                                              POINTER(c_int), POINTER(c_int)]
        self._dll.MonitorGetInfo.restype = c_int

        # Diagnostic functions
        self._dll.IsOverlaySupported.argtypes = []
        self._dll.IsOverlaySupported.restype = c_bool

        self._dll.IsGammaSupported.argtypes = [c_int]
        self._dll.IsGammaSupported.restype = c_bool

        self._dll.DimmerGetLastError.argtypes = []
        self._dll.DimmerGetLastError.restype = c_char_p

    def create_overlay(self, monitor_index: int) -> None:
        """
        Create an overlay window for the specified monitor.

        Args:
            monitor_index: Monitor index (0-based)

        Raises:
            RuntimeError: If overlay creation fails
        """
        result = self._dll.OverlayCreate(monitor_index)
        if result != self.DIMMER_SUCCESS:
            error_msg = self.get_last_error()
            raise RuntimeError(f"Failed to create overlay: {error_msg}")

    def set_brightness(self, monitor_index: int, brightness: float) -> None:
        """
        Set brightness level for the specified monitor.

        Args:
            monitor_index: Monitor index (0-based)
            brightness: Brightness value (0.0 = darkest, 1.0 = no dimming)

        Raises:
            ValueError: If brightness is out of range
            RuntimeError: If setting brightness fails
        """
        if not 0.0 <= brightness <= 1.0:
            raise ValueError("Brightness must be between 0.0 and 1.0")

        # Convert brightness to opacity (inverse relationship)
        opacity = 1.0 - brightness

        result = self._dll.OverlaySetOpacity(monitor_index, opacity)
        if result != self.DIMMER_SUCCESS:
            error_msg = self.get_last_error()
            raise RuntimeError(f"Failed to set brightness: {error_msg}")

    def show_overlay(self, monitor_index: int, show: bool = True) -> None:
        """
        Show or hide the overlay for the specified monitor.

        Args:
            monitor_index: Monitor index (0-based)
            show: True to show, False to hide

        Raises:
            RuntimeError: If operation fails
        """
        result = self._dll.OverlayShow(monitor_index, show)
        if result != self.DIMMER_SUCCESS:
            error_msg = self.get_last_error()
            raise RuntimeError(f"Failed to show/hide overlay: {error_msg}")

    def destroy_overlay(self, monitor_index: int) -> None:
        """
        Destroy the overlay for the specified monitor.

        Args:
            monitor_index: Monitor index (0-based)

        Raises:
            RuntimeError: If operation fails
        """
        result = self._dll.OverlayDestroy(monitor_index)
        if result != self.DIMMER_SUCCESS:
            error_msg = self.get_last_error()
            raise RuntimeError(f"Failed to destroy overlay: {error_msg}")

    def set_gamma_brightness(self, monitor_index: int, brightness: float) -> None:
        """
        Set brightness using gamma ramp (fallback method).

        Args:
            monitor_index: Monitor index (0-based)
            brightness: Brightness value (0.0 = darkest, 1.0 = normal)

        Raises:
            ValueError: If brightness is out of range
            RuntimeError: If operation fails
        """
        if not 0.0 <= brightness <= 1.0:
            raise ValueError("Brightness must be between 0.0 and 1.0")

        result = self._dll.GammaSet(monitor_index, brightness)
        if result != self.DIMMER_SUCCESS:
            error_msg = self.get_last_error()
            raise RuntimeError(f"Failed to set gamma brightness: {error_msg}")

    def restore_gamma(self, monitor_index: int) -> None:
        """
        Restore original gamma ramp for the specified monitor.

        Args:
            monitor_index: Monitor index (0-based)

        Raises:
            RuntimeError: If operation fails
        """
        result = self._dll.GammaRestore(monitor_index)
        if result != self.DIMMER_SUCCESS:
            error_msg = self.get_last_error()
            raise RuntimeError(f"Failed to restore gamma: {error_msg}")

    def get_monitor_count(self) -> int:
        """
        Get the number of monitors.

        Returns:
            Number of monitors
        """
        return self._dll.MonitorGetCount()

    def get_monitor_info(self, monitor_index: int) -> Tuple[int, int, int, int]:
        """
        Get information about a specific monitor.

        Args:
            monitor_index: Monitor index (0-based)

        Returns:
            Tuple of (width, height, x, y)

        Raises:
            RuntimeError: If operation fails
        """
        width = c_int()
        height = c_int()
        x = c_int()
        y = c_int()

        result = self._dll.MonitorGetInfo(monitor_index,
                                          ctypes.byref(width),
                                          ctypes.byref(height),
                                          ctypes.byref(x),
                                          ctypes.byref(y))

        if result != self.DIMMER_SUCCESS:
            error_msg = self.get_last_error()
            raise RuntimeError(f"Failed to get monitor info: {error_msg}")

        return (width.value, height.value, x.value, y.value)

    def is_overlay_supported(self) -> bool:
        """
        Check if overlay dimming is supported.

        Returns:
            True if supported, False otherwise
        """
        return self._dll.IsOverlaySupported()

    def is_gamma_supported(self, monitor_index: int) -> bool:
        """
        Check if gamma ramp dimming is supported for the specified monitor.

        Args:
            monitor_index: Monitor index (0-based)

        Returns:
            True if supported, False otherwise
        """
        return self._dll.IsGammaSupported(monitor_index)

    def get_last_error(self) -> str:
        """
        Get the last error message from the DLL.

        Returns:
            Error message string
        """
        error_ptr = self._dll.DimmerGetLastError()
        if error_ptr:
            return error_ptr.decode('utf-8')
        return "Unknown error"

    def cleanup(self):
        """
        Cleanup and release all resources.
        Should be called before application exit.
        """
        if hasattr(self, '_dll'):
            self._dll.DimmerCleanup()

    def __del__(self):
        """Destructor - ensures cleanup is called."""
        self.cleanup()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - ensures cleanup."""
        self.cleanup()
        return False
