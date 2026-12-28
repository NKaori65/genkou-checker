import tkinter as tk

from genkou_checker import theme
from genkou_checker.session import RULE_ORDER


def open_options(root, ignored_words, disabled_rules, on_save):
    window = tk.Toplevel(root, bg=theme.BG, padx=28, pady=20)
    window.title("点検の設定")
    window.resizable(False, False)
    window.transient(root)
    _heading(window, "点検するルール")
    checks = {name: _check(window, name, name not in disabled_rules) for name in RULE_ORDER}
    _heading(window, "指摘しない語（1行に1語）")
    words = tk.Text(
        window,
        width=28,
        height=8,
        font=theme.gothic(14),
        bg=theme.BG,
        fg=theme.TEXT,
        insertbackground=theme.TEXT,
        relief="solid",
        bd=1,
    )
    words.insert("1.0", "\n".join(ignored_words))
    words.pack(fill="x")

    def save():
        disabled = [name for name, value in checks.items() if not value.get()]
        entered = words.get("1.0", "end-1c").split("\n")
        window.destroy()
        on_save(entered, disabled)

    buttons = tk.Frame(window, bg=theme.BG)
    buttons.pack(fill="x", pady=(16, 0))
    _button(buttons, "保存する", save, theme.ACCENT, theme.BG)
    _button(buttons, "やめる", window.destroy, theme.BG, theme.MUTED)
    theme.style_title_bar(window)
    window.grab_set()
    return window


def _heading(window, text):
    label = tk.Label(
        window, text=text, font=theme.gothic(14, "bold"), bg=theme.BG, fg=theme.TEXT
    )
    label.pack(anchor="w", pady=(8, 6))


def _check(window, name, checked):
    value = tk.BooleanVar(window, value=checked)
    button = tk.Checkbutton(
        window,
        text=name,
        variable=value,
        font=theme.gothic(13),
        bg=theme.BG,
        fg=theme.TEXT,
        selectcolor=theme.BG,
        activebackground=theme.BG,
        activeforeground=theme.TEXT,
    )
    button.pack(anchor="w")
    return value


def _button(master, text, command, background, foreground):
    button = tk.Button(
        master,
        text=text,
        command=command,
        font=theme.gothic(14),
        bg=background,
        fg=foreground,
        relief="flat",
        padx=16,
        cursor="hand2",
    )
    button.pack(side="right", padx=(8, 0))
