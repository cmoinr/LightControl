#include "../include/overlay_manager.h"
#include <sstream>

// Static member initialization
ATOM OverlayManager::window_class_ = 0;
int OverlayManager::instance_count_ = 0;

OverlayManager::OverlayManager() {
    if (instance_count_ == 0) {
        if (!RegisterWindowClass()) {
            SetError("Failed to register window class");
        }
    }
    instance_count_++;
}

OverlayManager::~OverlayManager() {
    DestroyAll();
    instance_count_--;
    if (instance_count_ == 0) {
        UnregisterWindowClass();
    }
}

bool OverlayManager::CreateOverlay(int monitor_index, int x, int y, int width, int height) {
    if (monitor_index < 0 || monitor_index >= MAX_MONITORS) {
        SetError("Invalid monitor index");
        return false;
    }

    if (overlays_[monitor_index].hwnd != NULL) {
        SetError("Overlay already exists for this monitor");
        return false;
    }

    if (window_class_ == 0) {
        SetError("Window class not registered");
        return false;
    }

    // Create a layered window with specific extended styles
    HWND hwnd = CreateWindowExW(
        WS_EX_LAYERED |        // Layered window for transparency
        WS_EX_TOPMOST |        // Always on top
        WS_EX_TRANSPARENT |    // Click-through (mouse events pass through)
        WS_EX_TOOLWINDOW |     // Don't show in taskbar
        WS_EX_NOACTIVATE,      // Don't activate when shown
        L"LightControlOverlay",
        L"LightControl Overlay",
        WS_POPUP,              // Popup window (no borders, no title bar)
        x, y, width, height,
        NULL,
        NULL,
        GetModuleHandle(NULL),
        NULL
    );

    if (!hwnd) {
        std::ostringstream oss;
        oss << "Failed to create overlay window (error " << GetLastError() << ")";
        SetError(oss.str());
        return false;
    }

    // Store overlay information
    overlays_[monitor_index].hwnd = hwnd;
    overlays_[monitor_index].x = x;
    overlays_[monitor_index].y = y;
    overlays_[monitor_index].width = width;
    overlays_[monitor_index].height = height;
    overlays_[monitor_index].opacity = 0.0f;
    overlays_[monitor_index].visible = false;

    // Set initial opacity (fully transparent)
    SetLayeredWindowAttributes(hwnd, RGB(0, 0, 0), 0, LWA_ALPHA);

    return true;
}

bool OverlayManager::SetOpacity(int monitor_index, float opacity) {
    if (monitor_index < 0 || monitor_index >= MAX_MONITORS) {
        SetError("Invalid monitor index");
        return false;
    }

    if (overlays_[monitor_index].hwnd == NULL) {
        SetError("Overlay does not exist for this monitor");
        return false;
    }

    // Clamp opacity to valid range
    if (opacity < 0.0f) opacity = 0.0f;
    if (opacity > 1.0f) opacity = 1.0f;

    // Convert opacity to alpha value (0-255)
    BYTE alpha = static_cast<BYTE>(opacity * 255.0f);

    // Set layered window attributes with black background
    if (!SetLayeredWindowAttributes(overlays_[monitor_index].hwnd,
                                    RGB(0, 0, 0), alpha, LWA_ALPHA)) {
        std::ostringstream oss;
        oss << "Failed to set opacity (error " << GetLastError() << ")";
        SetError(oss.str());
        return false;
    }

    overlays_[monitor_index].opacity = opacity;
    return true;
}

bool OverlayManager::Show(int monitor_index, bool show) {
    if (monitor_index < 0 || monitor_index >= MAX_MONITORS) {
        SetError("Invalid monitor index");
        return false;
    }

    if (overlays_[monitor_index].hwnd == NULL) {
        SetError("Overlay does not exist for this monitor");
        return false;
    }

    int cmd = show ? SW_SHOWNOACTIVATE : SW_HIDE;
    ShowWindow(overlays_[monitor_index].hwnd, cmd);
    overlays_[monitor_index].visible = show;

    return true;
}

bool OverlayManager::DestroyOverlay(int monitor_index) {
    if (monitor_index < 0 || monitor_index >= MAX_MONITORS) {
        SetError("Invalid monitor index");
        return false;
    }

    if (overlays_[monitor_index].hwnd != NULL) {
        DestroyWindow(overlays_[monitor_index].hwnd);
        overlays_[monitor_index].hwnd = NULL;
        overlays_[monitor_index].visible = false;
    }

    return true;
}

void OverlayManager::DestroyAll() {
    for (int i = 0; i < MAX_MONITORS; ++i) {
        if (overlays_[i].hwnd != NULL) {
            DestroyOverlay(i);
        }
    }
}

bool OverlayManager::IsSupported() {
    // Layered windows are supported on Windows 2000 and later
    // Check if we can create a test layered window
    HWND test_hwnd = CreateWindowExW(
        WS_EX_LAYERED | WS_EX_TOOLWINDOW,
        L"Static",
        L"",
        WS_POPUP,
        0, 0, 1, 1,
        NULL, NULL,
        GetModuleHandle(NULL),
        NULL
    );

    if (test_hwnd) {
        DestroyWindow(test_hwnd);
        return true;
    }

    return false;
}

bool OverlayManager::RegisterWindowClass() {
    if (window_class_ != 0) {
        return true; // Already registered
    }

    WNDCLASSEXW wc = {};
    wc.cbSize = sizeof(WNDCLASSEXW);
    wc.lpfnWndProc = WndProc;
    wc.hInstance = GetModuleHandle(NULL);
    wc.lpszClassName = L"LightControlOverlay";
    wc.hbrBackground = CreateSolidBrush(RGB(0, 0, 0)); // Black background
    wc.style = CS_HREDRAW | CS_VREDRAW;

    window_class_ = RegisterClassExW(&wc);

    return window_class_ != 0;
}

void OverlayManager::UnregisterWindowClass() {
    if (window_class_ != 0) {
        UnregisterClassW(L"LightControlOverlay", GetModuleHandle(NULL));
        window_class_ = 0;
    }
}

LRESULT CALLBACK OverlayManager::WndProc(HWND hwnd, UINT msg, WPARAM wParam, LPARAM lParam) {
    switch (msg) {
        case WM_PAINT: {
            // Paint the window black
            PAINTSTRUCT ps;
            HDC hdc = BeginPaint(hwnd, &ps);

            RECT rc;
            GetClientRect(hwnd, &rc);
            FillRect(hdc, &rc, (HBRUSH)GetStockObject(BLACK_BRUSH));

            EndPaint(hwnd, &ps);
            return 0;
        }

        case WM_ERASEBKGND:
            // Don't erase background (we handle it in WM_PAINT)
            return 1;

        case WM_CLOSE:
            // Don't allow user to close the overlay
            return 0;

        default:
            return DefWindowProcW(hwnd, msg, wParam, lParam);
    }
}

void OverlayManager::SetError(const std::string& error) {
    last_error_ = error;
}
