#ifndef DIMMER_CORE_H
#define DIMMER_CORE_H

#ifdef _WIN32
    #ifdef DIMMER_CORE_EXPORTS
        #define DIMMER_API __declspec(dllexport)
    #else
        #define DIMMER_API __declspec(dllimport)
    #endif
#else
    #define DIMMER_API
#endif

#ifdef __cplusplus
extern "C" {
#endif

// =============================================================================
// Initialization and Cleanup
// =============================================================================

/**
 * Initialize the dimmer core library.
 * Must be called before any other function.
 *
 * @return 0 on success, negative error code on failure
 */
DIMMER_API int DimmerInit();

/**
 * Cleanup and release all resources.
 * Should be called before application exit.
 */
DIMMER_API void DimmerCleanup();

// =============================================================================
// Overlay Management (Primary Dimming Method)
// =============================================================================

/**
 * Create an overlay window for the specified monitor.
 *
 * @param monitor_index Index of the monitor (0-based)
 * @return 0 on success, negative error code on failure
 */
DIMMER_API int OverlayCreate(int monitor_index);

/**
 * Set the opacity of the overlay for the specified monitor.
 *
 * @param monitor_index Index of the monitor (0-based)
 * @param opacity Opacity value (0.0 = transparent/no dimming, 1.0 = fully black)
 * @return 0 on success, negative error code on failure
 */
DIMMER_API int OverlaySetOpacity(int monitor_index, float opacity);

/**
 * Show or hide the overlay for the specified monitor.
 *
 * @param monitor_index Index of the monitor (0-based)
 * @param show true to show, false to hide
 * @return 0 on success, negative error code on failure
 */
DIMMER_API int OverlayShow(int monitor_index, bool show);

/**
 * Destroy the overlay window for the specified monitor.
 *
 * @param monitor_index Index of the monitor (0-based)
 * @return 0 on success, negative error code on failure
 */
DIMMER_API int OverlayDestroy(int monitor_index);

// =============================================================================
// Gamma Ramp Management (Fallback Dimming Method)
// =============================================================================

/**
 * Get the current gamma ramp for the specified monitor.
 *
 * @param monitor_index Index of the monitor (0-based)
 * @param ramp Pointer to buffer to receive gamma ramp (must be at least 256*3*2 bytes)
 * @return 0 on success, negative error code on failure
 */
DIMMER_API int GammaGet(int monitor_index, unsigned short* ramp);

/**
 * Set the brightness using gamma ramp for the specified monitor.
 *
 * @param monitor_index Index of the monitor (0-based)
 * @param brightness Brightness value (0.0 = darkest, 1.0 = normal brightness)
 * @return 0 on success, negative error code on failure
 */
DIMMER_API int GammaSet(int monitor_index, float brightness);

/**
 * Restore the original gamma ramp for the specified monitor.
 *
 * @param monitor_index Index of the monitor (0-based)
 * @return 0 on success, negative error code on failure
 */
DIMMER_API int GammaRestore(int monitor_index);

// =============================================================================
// Monitor Information
// =============================================================================

/**
 * Get the number of monitors connected to the system.
 *
 * @return Number of monitors, or negative error code on failure
 */
DIMMER_API int MonitorGetCount();

/**
 * Get information about a specific monitor.
 *
 * @param index Index of the monitor (0-based)
 * @param width Pointer to receive monitor width in pixels (can be NULL)
 * @param height Pointer to receive monitor height in pixels (can be NULL)
 * @param x Pointer to receive monitor X position (can be NULL)
 * @param y Pointer to receive monitor Y position (can be NULL)
 * @return 0 on success, negative error code on failure
 */
DIMMER_API int MonitorGetInfo(int index, int* width, int* height, int* x, int* y);

// =============================================================================
// Diagnostics and Status
// =============================================================================

/**
 * Check if overlay dimming is supported on this system.
 *
 * @return true if supported, false otherwise
 */
DIMMER_API bool IsOverlaySupported();

/**
 * Check if gamma ramp dimming is supported for the specified monitor.
 *
 * @param monitor_index Index of the monitor (0-based)
 * @return true if supported, false otherwise
 */
DIMMER_API bool IsGammaSupported(int monitor_index);

/**
 * Get the last error message.
 *
 * @return Pointer to null-terminated error string (valid until next API call)
 */
DIMMER_API const char* DimmerGetLastError();

// =============================================================================
// Error Codes
// =============================================================================

#define DIMMER_SUCCESS            0
#define DIMMER_ERROR_NOT_INIT    -1
#define DIMMER_ERROR_INVALID_ARG -2
#define DIMMER_ERROR_NO_MONITOR  -3
#define DIMMER_ERROR_CREATE_FAIL -4
#define DIMMER_ERROR_SET_FAIL    -5
#define DIMMER_ERROR_NOT_SUPPORT -6

#ifdef __cplusplus
}
#endif

#endif // DIMMER_CORE_H
