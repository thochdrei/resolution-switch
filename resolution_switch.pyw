"""Switches the main monitor between two resolutions with one key, without the black screen.

The monitor keeps getting the same NATIVE signal, only the desktop size changes and the graphics card scales it.
F9 = switch, Shift + F9 = quit.
"""
import ctypes as C
import sys
from ctypes import wintypes as W

NATIVE = (1920, 1080)
OTHER = (1440, 1080)
KEY = 0x78  # F9, other keys: learn.microsoft.com/windows/win32/inputdev/virtual-key-codes

user32 = C.windll.user32


class Struct(C.Structure):
    _pack_ = 4


class Path(Struct):  # DISPLAYCONFIG_PATH_INFO
    _fields_ = [("s_luid", C.c_uint64), ("s_id", W.UINT), ("s_mode", W.UINT), ("s_flags", W.UINT), ("t_luid", C.c_uint64), ("t_id", W.UINT),
                ("t_mode", W.UINT), ("tech", W.UINT), ("rotation", W.UINT), ("scaling", W.UINT), ("rate", W.UINT * 2), ("scan", W.UINT),
                ("available", W.BOOL), ("t_flags", W.UINT), ("flags", W.UINT)]


class Source(Struct):
    _fields_ = [("w", W.UINT), ("h", W.UINT), ("format", W.UINT), ("x", C.c_int), ("y", C.c_int)]


class Target(Struct):
    _fields_ = [("pixel", C.c_uint64), ("h_sync", W.UINT * 2), ("v_sync", W.UINT * 2), ("w", W.UINT), ("h", W.UINT), ("total", W.UINT * 2),
                ("standard", W.UINT), ("scan", W.UINT)]


class Union(C.Union):
    _fields_ = [("source", Source), ("target", Target)]


class Mode(Struct):  # DISPLAYCONFIG_MODE_INFO
    _fields_ = [("type", W.UINT), ("id", W.UINT), ("luid", C.c_uint64), ("u", Union)]


class DevMode(C.Structure):
    _fields_ = [("name", W.WCHAR * 32), ("spec", W.WORD), ("driver", W.WORD), ("size", W.WORD), ("extra", W.WORD), ("fields", W.DWORD),
                ("skip", C.c_byte * 16), ("skip2", C.c_short * 5), ("form", W.WCHAR * 32), ("logpixels", W.WORD), ("bpp", W.DWORD),
                ("w", W.DWORD), ("h", W.DWORD), ("flags", W.DWORD), ("hz", W.DWORD), ("rest", W.DWORD * 8)]


assert (C.sizeof(Path), C.sizeof(Mode), C.sizeof(DevMode)) == (72, 64, 220)


def query():
    """all active paths and modes, plus source and target of the main monitor (the one at 0, 0)"""
    count, modes = W.UINT(), W.UINT()
    user32.GetDisplayConfigBufferSizes(2, C.byref(count), C.byref(modes))
    p, m = (Path * count.value)(), (Mode * modes.value)()
    if user32.QueryDisplayConfig(2, C.byref(count), p, C.byref(modes), m, None):
        raise OSError("Windows does not report the monitors")
    main = next(x for x in p[:count.value] if (m[x.s_mode].u.source.x, m[x.s_mode].u.source.y) == (0, 0))
    return count.value, p, modes.value, m, main, m[main.s_mode].u.source, m[main.t_mode].u.target


def restore_signal():
    """The normal Windows way: the screen goes black once, afterwards the monitor gets its native signal"""
    mode = DevMode(size=C.sizeof(DevMode))
    user32.EnumDisplaySettingsW(None, -1, C.byref(mode))
    mode.w, mode.h = NATIVE
    mode.fields = 0x580000  # width, height, refresh rate
    if user32.ChangeDisplaySettingsW(C.byref(mode), 0):
        raise OSError("%d x %d at %d Hz is not possible" % (*NATIVE, mode.hz))


def switch(size):
    signal = query()[-1]
    if (signal.w, signal.h) != NATIVE:
        restore_signal()
    count, p, modes, m, main, source, _ = query()
    old = source.w, source.h
    for x in p[:count]:  # monitors to the right or below move along, gaps are not allowed
        other = m[x.s_mode].u.source
        if x.s_mode != main.s_mode:
            if other.x >= old[0]:
                other.x += size[0] - old[0]
            elif other.y >= old[1]:
                other.y += size[1] - old[1]
    source.w, source.h = size
    main.scaling = 3  # stretched
    if user32.SetDisplayConfig(count, p, modes, m, 0x80 | 0x20):  # apply this configuration, nothing else
        raise OSError("%d x %d is not possible" % size)


def current():
    source = query()[-2]
    return source.w, source.h


def main():
    user32.SetProcessDpiAwarenessContext(C.c_void_p(-4))
    if not user32.RegisterHotKey(None, 1, 0x4000, KEY) or not user32.RegisterHotKey(None, 2, 0x4004, KEY):
        raise OSError("The key is already in use. Is the switch already running?")
    switch(OTHER if current() == OTHER else NATIVE)  # at most one black screen now instead of at the first key press
    message = W.MSG()
    while user32.GetMessageW(C.byref(message), None, 0, 0) > 0:
        if message.message == 0x312:  # WM_HOTKEY
            if message.wParam == 2:
                return
            try:
                switch(NATIVE if current() == OTHER else OTHER)
            except (OSError, StopIteration):
                user32.MessageBeep(0x10)  # e.g. a game in exclusive fullscreen holds the monitor


if __name__ == "__main__":
    try:
        main()
    except (OSError, StopIteration) as e:
        user32.MessageBoxW(None, str(e) or "Main monitor not found", "Resolution switch", 0x10)
        sys.exit(1)
