r"""Presses one menu key in the running start_comfyui.py window, exactly as if it were typed there (e.g. "c" =
restart ComfyUI only). Used on 2026-11-16 to restart ComfyUI the start file's own way while the user was away (the
screen may be locked; this needs no screen): it joins that window's console (Windows AttachConsole) and puts the key
and Enter into its keyboard queue (WriteConsoleInputW). The start file then does the rest (stop, wait for port 8188,
start with its own settings, new dated log in logs\).

Run:  python press_start_file_key.py <start_comfyui.py pid> <key>
"""
import ctypes
import sys
from ctypes import wintypes

k32 = ctypes.WinDLL("kernel32", use_last_error=True)


class KEY_EVENT_RECORD(ctypes.Structure):
    _fields_ = [("bKeyDown", wintypes.BOOL), ("wRepeatCount", wintypes.WORD), ("wVirtualKeyCode", wintypes.WORD),
                ("wVirtualScanCode", wintypes.WORD), ("uChar", wintypes.WCHAR), ("dwControlKeyState", wintypes.DWORD)]


class INPUT_RECORD(ctypes.Structure):
    class _U(ctypes.Union):
        _fields_ = [("KeyEvent", KEY_EVENT_RECORD), ("_pad", ctypes.c_byte * 16)]
    _fields_ = [("EventType", wintypes.WORD), ("Event", _U)]


def press(pid, text):
    k32.FreeConsole()
    if not k32.AttachConsole(pid):
        raise SystemExit("could not join the console of process %d (error %d)" % (pid, ctypes.get_last_error()))
    h = k32.CreateFileW("CONIN$", 0xC0000000, 3, None, 3, 0, None)       # GENERIC_READ|WRITE, share r/w, OPEN_EXISTING
    recs = []
    for ch in text + "\r":
        vk = 0x0D if ch == "\r" else ord(ch.upper())
        for down in (True, False):
            r = INPUT_RECORD()
            r.EventType = 1                                                # KEY_EVENT
            r.Event.KeyEvent = KEY_EVENT_RECORD(down, 1, vk, 0, ch, 0)
            recs.append(r)
    arr = (INPUT_RECORD * len(recs))(*recs)
    n = wintypes.DWORD()
    ok = k32.WriteConsoleInputW(h, arr, len(recs), ctypes.byref(n))
    k32.CloseHandle(h)
    k32.FreeConsole()
    if not ok:
        raise SystemExit("the key could not be written (error %d)" % ctypes.get_last_error())
    print("pressed %r + Enter in the window of process %d (%d key events)" % (text, pid, n.value))


if __name__ == "__main__":
    press(int(sys.argv[1]), sys.argv[2])
