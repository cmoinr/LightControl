#include "../include/gamma_manager.h"
#include "../include/monitor_utils.h"
#include <sstream>
#include <algorithm>

GammaManager::GammaManager() {
}

GammaManager::~GammaManager() {
    RestoreAll();

    // Release device contexts
    for (int i = 0; i < MAX_MONITORS; ++i) {
        if (gamma_data_[i].hdc != NULL) {
            ReleaseDC(NULL, gamma_data_[i].hdc);
            gamma_data_[i].hdc = NULL;
        }
    }
}

bool GammaManager::GetGammaRamp(int monitor_index, unsigned short* ramp) {
    if (!ramp) {
        SetError("Invalid ramp buffer");
        return false;
    }

    HDC hdc = GetMonitorDC(monitor_index);
    if (!hdc) {
        return false;
    }

    if (!::GetDeviceGammaRamp(hdc, ramp)) {
        std::ostringstream oss;
        oss << "Failed to get gamma ramp (error " << GetLastError() << ")";
        SetError(oss.str());
        return false;
    }

    return true;
}

bool GammaManager::SetBrightness(int monitor_index, float brightness) {
    if (monitor_index < 0 || monitor_index >= MAX_MONITORS) {
        SetError("Invalid monitor index");
        return false;
    }

    // Clamp brightness to valid range
    brightness = std::max(0.0f, std::min(1.0f, brightness));

    HDC hdc = GetMonitorDC(monitor_index);
    if (!hdc) {
        return false;
    }

    // Save original gamma ramp if not already saved
    if (!gamma_data_[monitor_index].has_original) {
        if (::GetDeviceGammaRamp(hdc, gamma_data_[monitor_index].original_ramp)) {
            gamma_data_[monitor_index].has_original = true;
        } else {
            std::ostringstream oss;
            oss << "Failed to save original gamma ramp (error " << GetLastError() << ")";
            SetError(oss.str());
            return false;
        }
    }

    // Create scaled gamma ramp
    CreateScaledRamp(brightness, gamma_data_[monitor_index].current_ramp);

    // Apply the gamma ramp
    if (!::SetDeviceGammaRamp(hdc, gamma_data_[monitor_index].current_ramp)) {
        std::ostringstream oss;
        oss << "Failed to set gamma ramp (error " << GetLastError() << ")";
        SetError(oss.str());
        return false;
    }

    return true;
}

bool GammaManager::RestoreGammaRamp(int monitor_index) {
    if (monitor_index < 0 || monitor_index >= MAX_MONITORS) {
        SetError("Invalid monitor index");
        return false;
    }

    if (!gamma_data_[monitor_index].has_original) {
        // No original to restore
        return true;
    }

    HDC hdc = GetMonitorDC(monitor_index);
    if (!hdc) {
        return false;
    }

    if (!::SetDeviceGammaRamp(hdc, gamma_data_[monitor_index].original_ramp)) {
        std::ostringstream oss;
        oss << "Failed to restore gamma ramp (error " << GetLastError() << ")";
        SetError(oss.str());
        return false;
    }

    gamma_data_[monitor_index].has_original = false;
    return true;
}

void GammaManager::RestoreAll() {
    for (int i = 0; i < MAX_MONITORS; ++i) {
        if (gamma_data_[i].has_original) {
            RestoreGammaRamp(i);
        }
    }
}

bool GammaManager::IsSupported(int monitor_index) {
    HDC hdc = GetMonitorDC(monitor_index);
    if (!hdc) {
        return false;
    }

    // Try to get the current gamma ramp to test support
    unsigned short test_ramp[256 * 3];
    if (::GetDeviceGammaRamp(hdc, test_ramp)) {
        return true;
    }

    return false;
}

HDC GammaManager::GetMonitorDC(int monitor_index) {
    if (monitor_index < 0 || monitor_index >= MAX_MONITORS) {
        SetError("Invalid monitor index");
        return NULL;
    }

    // Return cached DC if available
    if (gamma_data_[monitor_index].hdc != NULL) {
        return gamma_data_[monitor_index].hdc;
    }

    // Get monitor information
    const MonitorInfo* monitor_info = MonitorUtils::GetMonitorInfoByIndex(monitor_index);
    if (!monitor_info) {
        SetError("Failed to get monitor information");
        return NULL;
    }

    // Create a device context for the monitor
    // Note: We use CreateDC with the monitor device name
    std::wstring device_name = monitor_info->device_name;
    HDC hdc = CreateDCW(L"DISPLAY", device_name.c_str(), NULL, NULL);

    if (!hdc) {
        std::ostringstream oss;
        oss << "Failed to create device context (error " << GetLastError() << ")";
        SetError(oss.str());
        return NULL;
    }

    gamma_data_[monitor_index].hdc = hdc;
    return hdc;
}

void GammaManager::SetError(const std::string& error) {
    last_error_ = error;
}

void GammaManager::CreateScaledRamp(float brightness, unsigned short* ramp) {
    // Create a linear gamma ramp scaled by brightness
    for (int i = 0; i < 256; ++i) {
        unsigned short value = static_cast<unsigned short>(
            std::min(65535.0f, i * 256.0f * brightness)
        );

        // Set all three color channels (R, G, B) to the same value
        ramp[i] = value;           // Red
        ramp[i + 256] = value;     // Green
        ramp[i + 512] = value;     // Blue
    }
}
