#ifndef MONITOR_UTILS_H
#define MONITOR_UTILS_H

#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif

#ifndef NOMINMAX
#define NOMINMAX
#endif

#include <windows.h>
#include <vector>
#include <string>

/**
 * Structure to hold monitor information.
 */
struct MonitorInfo {
    HMONITOR handle;
    int index;
    int x, y;
    int width, height;
    bool is_primary;
    std::wstring device_name;

    MonitorInfo() : handle(NULL), index(-1), x(0), y(0),
                   width(0), height(0), is_primary(false) {}
};

/**
 * Utility class for monitor enumeration and information.
 */
class MonitorUtils {
public:
    /**
     * Enumerate all monitors and store their information.
     *
     * @return true on success, false on failure
     */
    static bool EnumerateMonitors();

    /**
     * Get the number of monitors.
     *
     * @return Number of monitors
     */
    static int GetMonitorCount();

    /**
     * Get information about a specific monitor.
     *
     * @param index Monitor index (0-based)
     * @return Pointer to MonitorInfo structure, or nullptr if invalid index
     */
    static const MonitorInfo* GetMonitorInfoByIndex(int index);

    /**
     * Get monitor handle by index.
     *
     * @param index Monitor index (0-based)
     * @return Monitor handle, or NULL if invalid index
     */
    static HMONITOR GetMonitorHandle(int index);

    /**
     * Clear all cached monitor information.
     */
    static void Clear();

    /**
     * Get the last error message.
     *
     * @return Error message string
     */
    static const std::string& GetLastError() { return last_error_; }

private:
    static std::vector<MonitorInfo> monitors_;
    static std::string last_error_;

    /**
     * Callback function for EnumDisplayMonitors.
     */
    static BOOL CALLBACK MonitorEnumProc(HMONITOR hMonitor, HDC hdcMonitor,
                                         LPRECT lprcMonitor, LPARAM dwData);

    /**
     * Set error message.
     */
    static void SetError(const std::string& error);
};

#endif // MONITOR_UTILS_H
