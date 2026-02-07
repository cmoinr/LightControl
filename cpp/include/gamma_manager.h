#ifndef GAMMA_MANAGER_H
#define GAMMA_MANAGER_H

#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif

#ifndef NOMINMAX
#define NOMINMAX
#endif

#include <windows.h>
#include <string>

/**
 * Manages gamma ramp manipulation for screen dimming (fallback method).
 */
class GammaManager {
public:
    GammaManager();
    ~GammaManager();

    /**
     * Get the current gamma ramp for a monitor.
     *
     * @param monitor_index Monitor index (0-based)
     * @param ramp Buffer to receive gamma ramp (256*3 unsigned shorts)
     * @return true on success, false on failure
     */
    bool GetGammaRamp(int monitor_index, unsigned short* ramp);

    /**
     * Set brightness using gamma ramp for a monitor.
     *
     * @param monitor_index Monitor index (0-based)
     * @param brightness Brightness value (0.0 = darkest, 1.0 = normal)
     * @return true on success, false on failure
     */
    bool SetBrightness(int monitor_index, float brightness);

    /**
     * Restore original gamma ramp for a monitor.
     *
     * @param monitor_index Monitor index (0-based)
     * @return true on success, false on failure
     */
    bool RestoreGammaRamp(int monitor_index);

    /**
     * Restore all original gamma ramps.
     */
    void RestoreAll();

    /**
     * Check if gamma ramp is supported for a specific monitor.
     *
     * @param monitor_index Monitor index (0-based)
     * @return true if supported, false otherwise
     */
    bool IsSupported(int monitor_index);

    /**
     * Get the last error message.
     *
     * @return Error message string
     */
    const std::string& GetLastError() const { return last_error_; }

private:
    struct GammaRampData {
        unsigned short original_ramp[256 * 3];
        unsigned short current_ramp[256 * 3];
        bool has_original;
        HDC hdc;

        GammaRampData() : has_original(false), hdc(NULL) {
            memset(original_ramp, 0, sizeof(original_ramp));
            memset(current_ramp, 0, sizeof(current_ramp));
        }
    };

    static const int MAX_MONITORS = 16;
    GammaRampData gamma_data_[MAX_MONITORS];
    std::string last_error_;

    /**
     * Get device context for a monitor.
     *
     * @param monitor_index Monitor index (0-based)
     * @return Device context handle, or NULL on failure
     */
    HDC GetMonitorDC(int monitor_index);

    /**
     * Set error message.
     */
    void SetError(const std::string& error);

    /**
     * Create a linear gamma ramp scaled by brightness.
     *
     * @param brightness Brightness value (0.0 - 1.0)
     * @param ramp Output buffer for gamma ramp (256*3 unsigned shorts)
     */
    void CreateScaledRamp(float brightness, unsigned short* ramp);
};

#endif // GAMMA_MANAGER_H
