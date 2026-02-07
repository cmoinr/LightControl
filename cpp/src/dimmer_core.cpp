#define DIMMER_CORE_EXPORTS
#include "../include/dimmer_core.h"
#include "../include/overlay_manager.h"
#include "../include/gamma_manager.h"
#include "../include/monitor_utils.h"
#include <string>

// Global state
static bool g_initialized = false;
static OverlayManager* g_overlay_manager = nullptr;
static GammaManager* g_gamma_manager = nullptr;
static std::string g_last_error;

// Helper function to set error
static void SetLastError(const std::string& error) {
    g_last_error = error;
}

// =============================================================================
// Initialization and Cleanup
// =============================================================================

int DimmerInit() {
    if (g_initialized) {
        SetLastError("Already initialized");
        return DIMMER_SUCCESS; // Not an error
    }

    // Create managers
    g_overlay_manager = new OverlayManager();
    g_gamma_manager = new GammaManager();

    // Enumerate monitors
    if (!MonitorUtils::EnumerateMonitors()) {
        SetLastError(MonitorUtils::GetLastError());
        delete g_gamma_manager;
        delete g_overlay_manager;
        g_gamma_manager = nullptr;
        g_overlay_manager = nullptr;
        return DIMMER_ERROR_NO_MONITOR;
    }

    g_initialized = true;
    g_last_error.clear();
    return DIMMER_SUCCESS;
}

void DimmerCleanup() {
    if (!g_initialized) {
        return;
    }

    if (g_overlay_manager) {
        delete g_overlay_manager;
        g_overlay_manager = nullptr;
    }

    if (g_gamma_manager) {
        delete g_gamma_manager;
        g_gamma_manager = nullptr;
    }

    MonitorUtils::Clear();
    g_initialized = false;
    g_last_error.clear();
}

// =============================================================================
// Overlay Management
// =============================================================================

int OverlayCreate(int monitor_index) {
    if (!g_initialized) {
        SetLastError("Not initialized");
        return DIMMER_ERROR_NOT_INIT;
    }

    if (!g_overlay_manager) {
        SetLastError("Overlay manager not available");
        return DIMMER_ERROR_CREATE_FAIL;
    }

    const MonitorInfo* monitor = MonitorUtils::GetMonitorInfoByIndex(monitor_index);
    if (!monitor) {
        SetLastError("Invalid monitor index");
        return DIMMER_ERROR_INVALID_ARG;
    }

    if (!g_overlay_manager->CreateOverlay(monitor_index, monitor->x, monitor->y,
                                          monitor->width, monitor->height)) {
        SetLastError(g_overlay_manager->GetLastError());
        return DIMMER_ERROR_CREATE_FAIL;
    }

    // Show the overlay with initial opacity of 0 (transparent)
    g_overlay_manager->Show(monitor_index, true);

    return DIMMER_SUCCESS;
}

int OverlaySetOpacity(int monitor_index, float opacity) {
    if (!g_initialized) {
        SetLastError("Not initialized");
        return DIMMER_ERROR_NOT_INIT;
    }

    if (!g_overlay_manager) {
        SetLastError("Overlay manager not available");
        return DIMMER_ERROR_SET_FAIL;
    }

    if (opacity < 0.0f || opacity > 1.0f) {
        SetLastError("Invalid opacity value (must be 0.0 - 1.0)");
        return DIMMER_ERROR_INVALID_ARG;
    }

    if (!g_overlay_manager->SetOpacity(monitor_index, opacity)) {
        SetLastError(g_overlay_manager->GetLastError());
        return DIMMER_ERROR_SET_FAIL;
    }

    return DIMMER_SUCCESS;
}

int OverlayShow(int monitor_index, bool show) {
    if (!g_initialized) {
        SetLastError("Not initialized");
        return DIMMER_ERROR_NOT_INIT;
    }

    if (!g_overlay_manager) {
        SetLastError("Overlay manager not available");
        return DIMMER_ERROR_SET_FAIL;
    }

    if (!g_overlay_manager->Show(monitor_index, show)) {
        SetLastError(g_overlay_manager->GetLastError());
        return DIMMER_ERROR_SET_FAIL;
    }

    return DIMMER_SUCCESS;
}

int OverlayDestroy(int monitor_index) {
    if (!g_initialized) {
        SetLastError("Not initialized");
        return DIMMER_ERROR_NOT_INIT;
    }

    if (!g_overlay_manager) {
        SetLastError("Overlay manager not available");
        return DIMMER_ERROR_SET_FAIL;
    }

    if (!g_overlay_manager->DestroyOverlay(monitor_index)) {
        SetLastError(g_overlay_manager->GetLastError());
        return DIMMER_ERROR_SET_FAIL;
    }

    return DIMMER_SUCCESS;
}

// =============================================================================
// Gamma Ramp Management
// =============================================================================

int GammaGet(int monitor_index, unsigned short* ramp) {
    if (!g_initialized) {
        SetLastError("Not initialized");
        return DIMMER_ERROR_NOT_INIT;
    }

    if (!g_gamma_manager) {
        SetLastError("Gamma manager not available");
        return DIMMER_ERROR_SET_FAIL;
    }

    if (!ramp) {
        SetLastError("Invalid ramp buffer");
        return DIMMER_ERROR_INVALID_ARG;
    }

    if (!g_gamma_manager->GetGammaRamp(monitor_index, ramp)) {
        SetLastError(g_gamma_manager->GetLastError());
        return DIMMER_ERROR_SET_FAIL;
    }

    return DIMMER_SUCCESS;
}

int GammaSet(int monitor_index, float brightness) {
    if (!g_initialized) {
        SetLastError("Not initialized");
        return DIMMER_ERROR_NOT_INIT;
    }

    if (!g_gamma_manager) {
        SetLastError("Gamma manager not available");
        return DIMMER_ERROR_SET_FAIL;
    }

    if (brightness < 0.0f || brightness > 1.0f) {
        SetLastError("Invalid brightness value (must be 0.0 - 1.0)");
        return DIMMER_ERROR_INVALID_ARG;
    }

    if (!g_gamma_manager->SetBrightness(monitor_index, brightness)) {
        SetLastError(g_gamma_manager->GetLastError());
        return DIMMER_ERROR_SET_FAIL;
    }

    return DIMMER_SUCCESS;
}

int GammaRestore(int monitor_index) {
    if (!g_initialized) {
        SetLastError("Not initialized");
        return DIMMER_ERROR_NOT_INIT;
    }

    if (!g_gamma_manager) {
        SetLastError("Gamma manager not available");
        return DIMMER_ERROR_SET_FAIL;
    }

    if (!g_gamma_manager->RestoreGammaRamp(monitor_index)) {
        SetLastError(g_gamma_manager->GetLastError());
        return DIMMER_ERROR_SET_FAIL;
    }

    return DIMMER_SUCCESS;
}

// =============================================================================
// Monitor Information
// =============================================================================

int MonitorGetCount() {
    if (!g_initialized) {
        SetLastError("Not initialized");
        return DIMMER_ERROR_NOT_INIT;
    }

    return MonitorUtils::GetMonitorCount();
}

int MonitorGetInfo(int index, int* width, int* height, int* x, int* y) {
    if (!g_initialized) {
        SetLastError("Not initialized");
        return DIMMER_ERROR_NOT_INIT;
    }

    const MonitorInfo* monitor = MonitorUtils::GetMonitorInfoByIndex(index);
    if (!monitor) {
        SetLastError("Invalid monitor index");
        return DIMMER_ERROR_INVALID_ARG;
    }

    if (width) *width = monitor->width;
    if (height) *height = monitor->height;
    if (x) *x = monitor->x;
    if (y) *y = monitor->y;

    return DIMMER_SUCCESS;
}

// =============================================================================
// Diagnostics and Status
// =============================================================================

bool IsOverlaySupported() {
    return OverlayManager::IsSupported();
}

bool IsGammaSupported(int monitor_index) {
    if (!g_initialized || !g_gamma_manager) {
        return false;
    }

    return g_gamma_manager->IsSupported(monitor_index);
}

const char* DimmerGetLastError() {
    return g_last_error.c_str();
}
