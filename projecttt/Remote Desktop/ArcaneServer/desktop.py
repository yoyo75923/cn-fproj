import ctypes
from ctypes import wintypes
import time
from PIL import ImageGrab

user32 = ctypes.windll.user32

# Enable DPI Awareness
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    try:
        user32.SetProcessDPIAware()
    except Exception:
        pass

# Input Simulation Constants
INPUT_MOUSE = 0
INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
MOUSEEVENTF_MOVE = 0x0001
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_RIGHTDOWN = 0x0008
MOUSEEVENTF_RIGHTUP = 0x0010
MOUSEEVENTF_MIDDLEDOWN = 0x0020
MOUSEEVENTF_MIDDLEUP = 0x0040
MOUSEEVENTF_ABSOLUTE = 0x8000
MOUSEEVENTF_WHEEL = 0x0800

# VK Codes
VK_BACK = 0x08
VK_TAB = 0x09
VK_RETURN = 0x0D
VK_SHIFT = 0x10
VK_CONTROL = 0x11
VK_MENU = 0x12 # Alt
VK_PAUSE = 0x13
VK_CAPITAL = 0x14
VK_ESCAPE = 0x1B
VK_SPACE = 0x20
VK_PRIOR = 0x21 # Page Up
VK_NEXT = 0x22 # Page Down
VK_END = 0x23
VK_HOME = 0x24
VK_LEFT = 0x25
VK_UP = 0x26
VK_RIGHT = 0x27
VK_DOWN = 0x28
VK_INSERT = 0x2D
VK_DELETE = 0x2E
VK_LWIN = 0x5B
VK_RWIN = 0x5C

SPECIAL_KEYS = {
    "{BACKSPACE}": VK_BACK,
    "{TAB}": VK_TAB,
    "{ENTER}": VK_RETURN,
    "{SHIFT}": VK_SHIFT,
    "{CTRL}": VK_CONTROL,
    "{ALT}": VK_MENU,
    "{PAUSE}": VK_PAUSE,
    "{CAPSLOCK}": VK_CAPITAL,
    "{ESC}": VK_ESCAPE,
    "{SPACE}": VK_SPACE,
    "{PGUP}": VK_PRIOR,
    "{PGDN}": VK_NEXT,
    "{END}": VK_END,
    "{HOME}": VK_HOME,
    "{LEFT}": VK_LEFT,
    "{UP}": VK_UP,
    "{RIGHT}": VK_RIGHT,
    "{DOWN}": VK_DOWN,
    "{INSERT}": VK_INSERT,
    "{DELETE}": VK_DELETE,
    "{LWIN}": VK_LWIN,
    "{RWIN}": VK_RWIN,
}

class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", wintypes.LONG),
                ("dy", wintypes.LONG),
                ("mouseData", wintypes.DWORD),
                ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD),
                ("dwExtraInfo", ctypes.POINTER(wintypes.ULONG))]

class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wintypes.WORD),
                ("wScan", wintypes.WORD),
                ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD),
                ("dwExtraInfo", ctypes.POINTER(wintypes.ULONG))]

class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [("uMsg", wintypes.DWORD),
                ("wParamL", wintypes.WORD),
                ("wParamH", wintypes.WORD)]

class INPUT_UNION(ctypes.Union):
    _fields_ = [("mi", MOUSEINPUT),
                ("ki", KEYBDINPUT),
                ("hi", HARDWAREINPUT)]

class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD),
                ("u", INPUT_UNION)]

def capture_screen():
    """Captures the primary screen and returns a PIL Image."""
    return ImageGrab.grab()

def set_cursor_pos(x, y):
    """Sets the cursor position."""
    user32.SetCursorPos(x, y)

def mouse_event(flags, dx, dy, data, extra_info):
    """Simulates a mouse event."""
    user32.mouse_event(flags, dx, dy, data, extra_info)

def send_input(input_struct):
    """Sends an input event."""
    user32.SendInput(1, ctypes.byref(input_struct), ctypes.sizeof(INPUT))

def simulate_mouse_move(x, y):
    """Simulates mouse movement."""
    set_cursor_pos(x, y)

def simulate_mouse_click(x, y, button, down):
    """Simulates a mouse click."""
    set_cursor_pos(x, y)
    flags = 0
    if button == "Left":
        flags = MOUSEEVENTF_LEFTDOWN if down else MOUSEEVENTF_LEFTUP
    elif button == "Right":
        flags = MOUSEEVENTF_RIGHTDOWN if down else MOUSEEVENTF_RIGHTUP
    elif button == "Middle":
        flags = MOUSEEVENTF_MIDDLEDOWN if down else MOUSEEVENTF_MIDDLEUP
    
    mouse_event(flags, 0, 0, 0, 0)

def simulate_mouse_wheel(delta):
    """Simulates mouse wheel."""
    mouse_event(MOUSEEVENTF_WHEEL, 0, 0, delta, 0)

def send_vk(vk, down):
    """Sends a virtual key event."""
    scan = user32.MapVirtualKeyW(vk, 0)
    flags = 0 if down else KEYEVENTF_KEYUP
    
    # Extended keys need the extended flag
    if vk in [VK_INSERT, VK_DELETE, VK_HOME, VK_END, VK_PRIOR, VK_NEXT, VK_LEFT, VK_UP, VK_RIGHT, VK_DOWN]:
        flags |= 0x0001 # KEYEVENTF_EXTENDEDKEY

    ki = KEYBDINPUT(vk, scan, flags, 0, None)
    inp = INPUT(INPUT_KEYBOARD, INPUT_UNION(ki=ki))
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))

def simulate_special_key(key_tag):
    """Simulates a special key press (Down and Up)."""
    vk = SPECIAL_KEYS.get(key_tag.upper())
    if vk:
        send_vk(vk, True)
        send_vk(vk, False)

def send_unicode_char(char):
    """Sends a single unicode character."""
    scan = ord(char)
    
    # Down
    inp_down = INPUT()
    inp_down.type = INPUT_KEYBOARD
    inp_down.u.ki.wScan = scan
    inp_down.u.ki.dwFlags = KEYEVENTF_UNICODE
    user32.SendInput(1, ctypes.byref(inp_down), ctypes.sizeof(INPUT))
    
    # Up
    inp_up = INPUT()
    inp_up.type = INPUT_KEYBOARD
    inp_up.u.ki.wScan = scan
    inp_up.u.ki.dwFlags = KEYEVENTF_UNICODE | KEYEVENTF_KEYUP
    user32.SendInput(1, ctypes.byref(inp_up), ctypes.sizeof(INPUT))

def simulate_text(text):
    """Parses text and simulates input, handling {KEY} tags."""
    i = 0
    while i < len(text):
        if text[i] == '{':
            end = text.find('}', i)
            if end != -1:
                tag = text[i:end+1]
                if tag.upper() in SPECIAL_KEYS:
                    simulate_special_key(tag)
                    i = end + 1
                    continue
        
        send_unicode_char(text[i])
        i += 1

def set_clipboard_text(text):
    """Sets the clipboard text."""
    if not user32.OpenClipboard(None):
        return
    user32.EmptyClipboard()
    try:
        # Create buffer
        count = len(text) + 1
        h_mem = ctypes.windll.kernel32.GlobalAlloc(0x0002, count * 2) # GMEM_MOVEABLE
        p_mem = ctypes.windll.kernel32.GlobalLock(h_mem)
        ctypes.cdll.msvcrt.wcscpy(ctypes.c_void_p(p_mem), ctypes.c_wchar_p(text))
        ctypes.windll.kernel32.GlobalUnlock(h_mem)
        user32.SetClipboardData(13, h_mem) # CF_UNICODETEXT
    finally:
        user32.CloseClipboard()

def get_clipboard_text():
    """Gets the clipboard text."""
    if not user32.OpenClipboard(None):
        return ""
    try:
        if not user32.IsClipboardFormatAvailable(13): # CF_UNICODETEXT
            return ""
        h_mem = user32.GetClipboardData(13)
        if not h_mem:
            return ""
        p_mem = ctypes.windll.kernel32.GlobalLock(h_mem)
        text = ctypes.c_wchar_p(p_mem).value
        ctypes.windll.kernel32.GlobalUnlock(h_mem)
        return text
    finally:
        user32.CloseClipboard()
