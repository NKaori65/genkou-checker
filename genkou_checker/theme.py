import ctypes

PALETTES = {
    "dark": {
        "BG": "#303237",
        "TEXT": "#DCDAD4",
        "MUTED": "#B3B1AB",
        "RULE": "#4A4D55",
        "ACCENT": "#EBA6AD",
        "MARK_FIX": "#6B3D4E",
        "MARK_CONFIRM": "#2C5665",
    },
    "light": {
        "BG": "#F3EFE6",
        "TEXT": "#2B2926",
        "MUTED": "#6A635A",
        "RULE": "#D9D3C7",
        "ACCENT": "#A8392B",
        "MARK_FIX": "#F9CBD8",
        "MARK_CONFIRM": "#BFE8F5",
    },
}

MINCHO = "Yu Mincho"
GOTHIC = "Yu Gothic UI"


def use(mode):
    global BG, TEXT, MUTED, RULE, ACCENT, MARK_FIX, MARK_CONFIRM, DARK_FRAME
    colors = PALETTES[mode]
    BG = colors["BG"]
    TEXT = colors["TEXT"]
    MUTED = colors["MUTED"]
    RULE = colors["RULE"]
    ACCENT = colors["ACCENT"]
    MARK_FIX = colors["MARK_FIX"]
    MARK_CONFIRM = colors["MARK_CONFIRM"]
    DARK_FRAME = mode == "dark"


def mincho(size, *styles):
    return (MINCHO, -size, *styles)


def gothic(size, *styles):
    return (GOTHIC, -size, *styles)


def style_title_bar(root):
    try:
        root.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
        set_attribute = ctypes.windll.dwmapi.DwmSetWindowAttribute
        for attribute, value in (
            (20, int(DARK_FRAME)),
            (35, _colorref(BG)),
            (36, _colorref(MUTED)),
        ):
            data = ctypes.c_int(value)
            set_attribute(hwnd, attribute, ctypes.byref(data), ctypes.sizeof(data))
    except (AttributeError, OSError):
        pass


def _colorref(color):
    red, green, blue = (int(color[i : i + 2], 16) for i in (1, 3, 5))
    return red | (green << 8) | (blue << 16)


use("dark")