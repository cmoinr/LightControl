#include "../include/monitor_utils.h"
#include <algorithm>

// Static member initialization
std::vector<MonitorInfo> MonitorUtils::monitors_;
std::string MonitorUtils::last_error_;

bool MonitorUtils::EnumerateMonitors() {
    monitors_.clear();
    last_error_.clear();

    // Enumerate all display monitors
    if (!EnumDisplayMonitors(NULL, NULL, MonitorEnumProc, 0)) {
        SetError("Failed to enumerate monitors");
        return false;
    }

    if (monitors_.empty()) {
        SetError("No monitors detected");
        return false;
    }

    // Sort monitors by position (left to right, top to bottom)
    std::sort(monitors_.begin(), monitors_.end(),
              [](const MonitorInfo& a, const MonitorInfo& b) {
                  if (a.x != b.x) return a.x < b.x;
                  return a.y < b.y;
              });

    // Re-index after sorting
    for (size_t i = 0; i < monitors_.size(); ++i) {
        monitors_[i].index = static_cast<int>(i);
    }

    return true;
}

int MonitorUtils::GetMonitorCount() {
    return static_cast<int>(monitors_.size());
}

const MonitorInfo* MonitorUtils::GetMonitorInfoByIndex(int index) {
    if (index < 0 || index >= static_cast<int>(monitors_.size())) {
        SetError("Invalid monitor index");
        return nullptr;
    }
    return &monitors_[index];
}

HMONITOR MonitorUtils::GetMonitorHandle(int index) {
    const MonitorInfo* info = GetMonitorInfoByIndex(index);
    return info ? info->handle : NULL;
}

void MonitorUtils::Clear() {
    monitors_.clear();
    last_error_.clear();
}

BOOL CALLBACK MonitorUtils::MonitorEnumProc(HMONITOR hMonitor, HDC hdcMonitor,
                                             LPRECT lprcMonitor, LPARAM dwData) {
    MONITORINFOEXW mi;
    mi.cbSize = sizeof(MONITORINFOEXW);

    if (!::GetMonitorInfoW(hMonitor, &mi)) {
        return TRUE; // Continue enumeration
    }

    MonitorInfo info;
    info.handle = hMonitor;
    info.x = mi.rcMonitor.left;
    info.y = mi.rcMonitor.top;
    info.width = mi.rcMonitor.right - mi.rcMonitor.left;
    info.height = mi.rcMonitor.bottom - mi.rcMonitor.top;
    info.is_primary = (mi.dwFlags & MONITORINFOF_PRIMARY) != 0;
    info.device_name = mi.szDevice;
    info.index = static_cast<int>(monitors_.size());

    monitors_.push_back(info);

    return TRUE; // Continue enumeration
}

void MonitorUtils::SetError(const std::string& error) {
    last_error_ = error;
}
