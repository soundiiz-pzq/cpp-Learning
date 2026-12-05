# -*- coding: utf-8 -*-
"""把指定进程的主窗口截图保存为 png（用于验证打包版界面能正常渲染）。

用法：python tools/capture_window.py <pid> <out.png>
依赖：Pillow + Windows GDI（PrintWindow，窗口被遮挡也能抓到）。
"""

import ctypes
import sys
from ctypes import wintypes

from PIL import Image

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

# 让本进程 DPI 感知，否则 150% 缩放下 GetWindowRect 返回的是虚拟坐标，
# 截出来的图会被裁掉右侧和底部。
try:
    user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))  # PER_MONITOR_AWARE_V2
except Exception:
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass

PW_RENDERFULLCONTENT = 0x00000002
SRCCOPY = 0x00CC0020


def find_window(pid):
    """返回该进程里面积最大的可见顶层窗口（跳过工具提示/阴影等小窗）。"""
    found = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def cb(hwnd, _):
        p = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(p))
        if p.value == pid and user32.IsWindowVisible(hwnd):
            r = wintypes.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(r))
            area = (r.right - r.left) * (r.bottom - r.top)
            title = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(hwnd, title, 256)
            found.append((area, hwnd, title.value))
        return True

    user32.EnumWindows(cb, 0)
    return max(found, key=lambda t: t[0])[1] if found else None


def capture(hwnd, out):
    rect = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    w, h = rect.right - rect.left, rect.bottom - rect.top
    hdc = user32.GetWindowDC(hwnd)
    mem = gdi32.CreateCompatibleDC(hdc)
    bmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
    gdi32.SelectObject(mem, bmp)
    ok = user32.PrintWindow(hwnd, mem, PW_RENDERFULLCONTENT)

    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG),
                    ("biHeight", wintypes.LONG), ("biPlanes", wintypes.WORD),
                    ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
                    ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG),
                    ("biYPelsPerMeter", wintypes.LONG), ("biClrUsed", wintypes.DWORD),
                    ("biClrImportant", wintypes.DWORD)]

    bi = BITMAPINFOHEADER()
    bi.biSize = ctypes.sizeof(bi)
    bi.biWidth, bi.biHeight = w, -h
    bi.biPlanes, bi.biBitCount = 1, 32

    buf = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(mem, bmp, 0, h, buf, ctypes.byref(bi), 0)
    img = Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB")
    img.save(out)
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mem)
    user32.ReleaseDC(hwnd, hdc)
    print("saved", out, w, h, "printwindow=", bool(ok))


if __name__ == "__main__":
    import time

    pid = int(sys.argv[1])
    hwnd = None
    # 窗口可能比进程晚出现（Qt 初始化），轮询到主窗口（面积够大）为止
    deadline = time.time() + 15
    while time.time() < deadline:
        hwnd = find_window(pid)
        if hwnd:
            r = wintypes.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(r))
            if (r.right - r.left) * (r.bottom - r.top) > 100 * 100:
                break
        hwnd = None
        time.sleep(0.5)
    if not hwnd:
        raise SystemExit("window not found")
    capture(hwnd, sys.argv[2])
