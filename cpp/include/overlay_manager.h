#ifndef OVERLAY_MANAGER_H
#define OVERLAY_MANAGER_H

#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif

#ifndef NOMINMAX
#define NOMINMAX
#endif

#include <windows.h>
#include <string>

/**
 * Manages overlay windows for screen dimming.
 * Uses layered windows with transparency for non-intrusive dimming.
 */
class OverlayManager {
public:
    OverlayManager();
    ~OverlayManager();

    /**
     * Create an overlay window for a specific monitor.
     *
     * @param monitor_index Monitor index (0-based)
     * @param x Monitor X position
     * @param y Monitor Y position
     * @param width Monitor width
     * @param height Monitor height
     * @return true on success, false on failure
     */
    bool CreateOverlay(int monitor_index, int x, int y, int width, int height);

    /**
     * Set the opacity of an overlay.
     *
     * @param monitor_index Monitor index (0-based)
     * @param opacity Opacity value (0.0 = transparent, 1.0 = fully black)
     * @return true on success, false on failure
     */
    bool SetOpacity(int monitor_index, float opacity);

    /**
     * Show or hide an overlay.
     *
     * @param monitor_index Monitor index (0-based)
     * @param show true to show, false to hide
     * @return true on success, false on failure
     */
    bool Show(int monitor_index, bool show);

    /**
     * Destroy an overlay window.
     *
     * @param monitor_index Monitor index (0-based)
     * @return true on success, false on failure
     */
    bool DestroyOverlay(int monitor_index);

    /**
     * Destroy all overlay windows.
     */
    void DestroyAll();

    /**
     * Check if overlay functionality is supported.
     *
     * @return true if supported, false otherwise
     */
    static bool IsSupported();

    /**
     * Get the last error message.
     *
     * @return Error message string
     */
    const std::string& GetLastError() const { return last_error_; }

private:
    struct OverlayWindow {
        HWND hwnd;
        int x, y;
        int width, height;
        float opacity;
        bool visible;

        OverlayWindow() : hwnd(NULL), x(0), y(0), width(0), height(0),
                         opacity(0.0f), visible(false) {}
    };

    static const int MAX_MONITORS = 16;
    OverlayWindow overlays_[MAX_MONITORS];
    std::string last_error_;
    static ATOM window_class_;
    static int instance_count_;

    /**
     * Register the overlay window class.
     *
     * @return true on success, false on failure
     */
    static bool RegisterWindowClass();

    /**
     * Unregister the overlay window class.
     */
    static void UnregisterWindowClass();

    /**
     * Window procedure for overlay windows.
     */
    static LRESULT CALLBACK WndProc(HWND hwnd, UINT msg, WPARAM wParam, LPARAM lParam);

    /**
     * Set error message.
     */
    void SetError(const std::string& error);
};

#endif // OVERLAY_MANAGER_H
