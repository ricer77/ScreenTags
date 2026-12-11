"""Utilidades Win32 para monitoreo multi-pantalla, siempre encima y click-through."""

from __future__ import annotations

import ctypes
from ctypes import wintypes
from dataclasses import dataclass
from typing import List

from .i18n import t


@dataclass
class MonitorInfo:
    index: int
    device_name: str
    x: int
    y: int
    width: int
    height: int
    is_primary: bool

    @property
    def label(self) -> str:
        name = t("monitor.name", index=self.index, width=self.width, height=self.height)
        return name + (t("monitor.primary") if self.is_primary else "")


# Constantes Win32
GWL_EXSTYLE = -20
WS_EX_TRANSPARENT = 0x00000020
WS_EX_LAYERED = 0x00080000
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_TOPMOST = 0x00000008
WS_EX_NOACTIVATE = 0x08000000

HWND_TOPMOST = -1
SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0x0002
SWP_NOACTIVATE = 0x0010
SWP_FRAMECHANGED = 0x0020

MONITORINFOF_PRIMARY = 0x00000001


class _RECT(ctypes.Structure):
    _fields_ = [
        ("left", ctypes.c_long),
        ("top", ctypes.c_long),
        ("right", ctypes.c_long),
        ("bottom", ctypes.c_long),
    ]


class _MONITORINFOEXW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("rcMonitor", _RECT),
        ("rcWork", _RECT),
        ("dwFlags", wintypes.DWORD),
        ("szDevice", ctypes.c_wchar * 32),
    ]


def enable_dpi_awareness() -> None:
    """Activa DPI awareness para que las coordenadas multi-monitor sean exactas."""
    try:
        # Per-Monitor v2 (-4)
        ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
        return
    except Exception:
        pass
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
        return
    except Exception:
        pass
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


def get_monitors() -> List[MonitorInfo]:
    """Devuelve la lista de monitores conectados en Windows."""
    user32 = ctypes.windll.user32
    monitors: List[MonitorInfo] = []

    MonitorEnumProc = ctypes.WINFUNCTYPE(
        ctypes.c_int,
        wintypes.HMONITOR,
        wintypes.HDC,
        ctypes.POINTER(_RECT),
        wintypes.LPARAM,
    )

    def _callback(hmonitor, hdc, lprect, lparam):
        info = _MONITORINFOEXW()
        info.cbSize = ctypes.sizeof(_MONITORINFOEXW)
        if user32.GetMonitorInfoW(hmonitor, ctypes.byref(info)):
            r = info.rcMonitor
            monitors.append(
                MonitorInfo(
                    index=len(monitors) + 1,
                    device_name=info.szDevice,
                    x=r.left,
                    y=r.top,
                    width=r.right - r.left,
                    height=r.bottom - r.top,
                    is_primary=bool(info.dwFlags & MONITORINFOF_PRIMARY),
                )
            )
        return 1

    cb = MonitorEnumProc(_callback)
    user32.EnumDisplayMonitors(None, None, cb, 0)

    if not monitors:
        w = user32.GetSystemMetrics(0)
        h = user32.GetSystemMetrics(1)
        monitors.append(
            MonitorInfo(
                index=1,
                device_name="DISPLAY1",
                x=0,
                y=0,
                width=w,
                height=h,
                is_primary=True,
            )
        )
    return monitors


def get_hwnd(tk_window) -> int:
    """Obtiene el HWND real de una ventana Tkinter en Windows."""
    tk_window.update_idletasks()
    hwnd = ctypes.windll.user32.GetParent(tk_window.winfo_id())
    return hwnd if hwnd else tk_window.winfo_id()


def set_overlay_styles(hwnd: int, click_through: bool, topmost: bool = True) -> None:
    """Configura estilos Win32 para que la etiqueta flote sin aparecer en la barra de tareas."""
    user32 = ctypes.windll.user32
    try:
        ex_style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        ex_style |= WS_EX_TOOLWINDOW | WS_EX_LAYERED
        if click_through:
            ex_style |= WS_EX_TRANSPARENT | WS_EX_NOACTIVATE
        else:
            ex_style &= ~WS_EX_TRANSPARENT
            ex_style &= ~WS_EX_NOACTIVATE

        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style)
        flags = SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_FRAMECHANGED
        z_order = HWND_TOPMOST if topmost else -2  # HWND_NOTOPMOST = -2
        user32.SetWindowPos(hwnd, z_order, 0, 0, 0, 0, flags)
    except Exception:
        pass


def reinforce_topmost(hwnd: int) -> None:
    """Reafirma HWND_TOPMOST para mantenerse sobre navegadores o reproductores en pantalla completa."""
    try:
        ctypes.windll.user32.SetWindowPos(
            hwnd,
            HWND_TOPMOST,
            0,
            0,
            0,
            0,
            SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE,
        )
    except Exception:
        pass
