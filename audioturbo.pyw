import sys
import os
import ctypes
import ctypes.wintypes
import time

# Win32 & Multimedia Constants
NIM_ADD = 0x00000000
NIM_MODIFY = 0x00000001
NIM_DELETE = 0x00000002
NIF_ICON = 0x00000002
NIF_MESSAGE = 0x00000001
NIF_TIP = 0x00000004
WM_USER = 0x0400
WM_TRAYICON = WM_USER + 1
WM_LBUTTONUP = 0x0202
WM_RBUTTONUP = 0x0204
WM_COMMAND = 0x0111
WM_DESTROY = 0x0002
MM_MCINOTIFY = 0x03B9
MCI_NOTIFY_SUCCESSFUL = 0x0001
IDI_APPLICATION = 32512

IMAGE_ICON = 1
LR_LOADFROMFILE = 0x00000010
LR_SHARED = 0x00008000

TPM_LEFTALIGN = 0x0000
TPM_RIGHTBUTTON = 0x0002

class NOTIFYICONDATAW(ctypes.Structure):
    _fields_ = [
        ("cbSize", ctypes.wintypes.DWORD),
        ("hWnd", ctypes.wintypes.HWND),
        ("uID", ctypes.wintypes.UINT),
        ("uFlags", ctypes.wintypes.UINT),
        ("uCallbackMessage", ctypes.wintypes.UINT),
        ("hIcon", ctypes.wintypes.HICON),
        ("szTip", ctypes.wintypes.WCHAR * 128),
        ("dwState", ctypes.wintypes.DWORD),
        ("dwStateMask", ctypes.wintypes.DWORD),
        ("szInfo", ctypes.wintypes.WCHAR * 256),
        ("uTimeout", ctypes.wintypes.DWORD),
        ("szInfoTitle", ctypes.wintypes.WCHAR * 64),
        ("uVersion", ctypes.wintypes.DWORD),
    ]

class WNDCLASSEXW(ctypes.Structure):
    _fields_ = [
        ("cbSize", ctypes.wintypes.UINT),
        ("style", ctypes.wintypes.UINT),
        ("lpfnWndProc", ctypes.WINFUNCTYPE(ctypes.wintypes.LPARAM, ctypes.wintypes.HWND, ctypes.wintypes.UINT, ctypes.wintypes.WPARAM, ctypes.wintypes.LPARAM)),
        ("cbClsExtra", ctypes.c_int),
        ("cbWndExtra", ctypes.c_int),
        ("hInstance", ctypes.wintypes.HINSTANCE),
        ("hIcon", ctypes.wintypes.HICON),
        ("hCursor", ctypes.wintypes.HICON),
        ("hbrBackground", ctypes.wintypes.HBRUSH),
        ("lpszMenuName", ctypes.wintypes.LPCWSTR),
        ("lpszClassName", ctypes.wintypes.LPCWSTR),
        ("hIconSm", ctypes.wintypes.HICON),
    ]

def main():
    if len(sys.argv) < 2:
        sys.exit(0)
    
    audio_path = os.path.abspath(sys.argv[1])
    if not os.path.exists(audio_path):
        sys.exit(0)

    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    winmm = ctypes.windll.winmm
    shell32 = ctypes.windll.shell32
    h_inst = kernel32.GetModuleHandleW(None)

    class_name = "AudioTurboWindowClass"

    # Enforce Single Instance: If another player window exists, close it gracefully before starting the new one
    old_hwnd = user32.FindWindowW(class_name, None)
    if old_hwnd:
        user32.PostMessageW(old_hwnd, WM_DESTROY, 0, 0)
        time.sleep(0.05) # Brief pause to allow clean tray icon removal

    pid = os.getpid()
    alias = f"audioturbo_{pid}"

    is_paused = False
    hwnd = None
    nid = NOTIFYICONDATAW()

    script_dir = os.path.dirname(os.path.abspath(__file__))

    def load_ico(filename):
        path = os.path.join(script_dir, filename)
        if os.path.exists(path):
            return user32.LoadImageW(None, path, IMAGE_ICON, 0, 0, LR_LOADFROMFILE | LR_SHARED)
        return None

    # Load dynamic icons with intelligent fallbacks
    fallback_icon = load_ico("icon.ico") or user32.LoadIconW(None, ctypes.c_wchar_p(IDI_APPLICATION))
    h_icon_play = load_ico("play.ico") or fallback_icon
    h_icon_pause = load_ico("pause.ico") or fallback_icon

    def update_tray_icon():
        nonlocal nid
        nid.uFlags = NIF_ICON | NIF_TIP
        if is_paused:
            nid.hIcon = h_icon_play
            nid.szTip = "AudioTurbo - Click to Play"
        else:
            nid.hIcon = h_icon_pause
            nid.szTip = "AudioTurbo - Click to Pause"
        shell32.Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(nid))

    def toggle_playback():
        nonlocal is_paused
        if is_paused:
            winmm.mciSendStringW(f'resume {alias}', None, 0, 0)
            is_paused = False
        else:
            winmm.mciSendStringW(f'pause {alias}', None, 0, 0)
            is_paused = True
        update_tray_icon()

    def show_context_menu(hwnd_local):
        user32.SetForegroundWindow(hwnd_local)
        h_menu = user32.CreatePopupMenu()
        user32.AppendMenuW(h_menu, 0, 101, "Play / Pause")
        user32.AppendMenuW(h_menu, 0, 102, "Exit")
        
        pt = ctypes.wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        user32.TrackPopupMenu(h_menu, TPM_RIGHTBUTTON | TPM_LEFTALIGN, pt.x, pt.y, 0, hwnd_local, None)
        user32.DestroyMenu(h_menu)

    def wnd_proc(hwnd_local, msg, wparam, lparam):
        if msg == WM_TRAYICON:
            if lparam == WM_LBUTTONUP:
                toggle_playback()
            elif lparam == WM_RBUTTONUP:
                show_context_menu(hwnd_local)
        elif msg == WM_COMMAND:
            cmd_id = wparam & 0xFFFF
            if cmd_id == 101:
                toggle_playback()
            elif cmd_id == 102:
                user32.PostMessageW(hwnd_local, WM_DESTROY, 0, 0)
        elif msg == MM_MCINOTIFY:
            if wparam == MCI_NOTIFY_SUCCESSFUL:
                user32.PostMessageW(hwnd_local, WM_DESTROY, 0, 0)
        elif msg == WM_DESTROY:
            user32.PostQuitMessage(0)
        return user32.DefWindowProcW(hwnd_local, msg, wparam, lparam)

    WNDPROC = ctypes.WINFUNCTYPE(ctypes.wintypes.LPARAM, ctypes.wintypes.HWND, ctypes.wintypes.UINT, ctypes.wintypes.WPARAM, ctypes.wintypes.LPARAM)
    c_wnd_proc = WNDPROC(wnd_proc)

    wc = WNDCLASSEXW()
    wc.cbSize = ctypes.sizeof(WNDCLASSEXW)
    wc.lpfnWndProc = c_wnd_proc
    wc.hInstance = h_inst
    wc.lpszClassName = class_name
    user32.RegisterClassExW(ctypes.byref(wc))

    hwnd = user32.CreateWindowExW(0, class_name, "AudioTurbo", 0, 0, 0, 0, 0, None, None, h_inst, None)

    # 1. Initialize MCI Audio
    if winmm.mciSendStringW(f'open "{audio_path}" alias {alias}', None, 0, 0) != 0:
        sys.exit(0)
        
    # 2. Play with hardware-level driver notification callback routed directly to hwnd
    winmm.mciSendStringW(f'play {alias} notify', None, 0, hwnd)

    # 3. Add Tray Icon via Shell API
    nid.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
    nid.hWnd = hwnd
    nid.uID = pid
    nid.uFlags = NIF_ICON | NIF_MESSAGE | NIF_TIP
    nid.uCallbackMessage = WM_TRAYICON
    nid.hIcon = h_icon_pause
    nid.szTip = "AudioTurbo - Click to Pause"
    shell32.Shell_NotifyIconW(NIM_ADD, ctypes.byref(nid))

    # 4. Pure Event-Driven Message Pump
    msg = ctypes.wintypes.MSG()
    while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
        user32.TranslateMessage(ctypes.byref(msg))
        user32.DispatchMessageW(ctypes.byref(msg))

    # Final Resource Deallocation
    shell32.Shell_NotifyIconW(NIM_DELETE, ctypes.byref(nid))
    winmm.mciSendStringW(f'close {alias}', None, 0, 0)

if __name__ == "__main__":
    main()