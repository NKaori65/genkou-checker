import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, font, messagebox, simpledialog, ttk

from genkou_checker import theme
from genkou_checker.cards import CardList
from genkou_checker.finding import SEVERITY_FIX
from genkou_checker.options_window import open_options
from genkou_checker.output_name import default_name, is_source
from genkou_checker.reader import FileReadError, load_text
from genkou_checker.session import CheckerSession
from genkou_checker.settings import (
    DARK,
    author_or_default,
    load_author,
    load_disabled_rules,
    load_ignored_words,
    load_mode,
    other_mode,
    save_author,
    save_disabled_rules,
    save_ignored_words,
    save_mode,
)
from genkou_checker.wordlists import load_hiragana_words, load_juugen_words, load_variant_groups

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
TITLE = "脱稿前夜"


def load_wordlists():
    groups = load_variant_groups(DATA_DIR / "variants.json")
    words = load_hiragana_words(DATA_DIR / "hiragana.json")
    juugen = load_juugen_words(DATA_DIR / "juugen.json")
    return groups, words, juugen


def load_options():
    return load_ignored_words(), load_disabled_rules()


class CheckerWindow:
    def __init__(self, root):
        self.root = root
        self.session = CheckerSession(load_wordlists, load_options)
        self.mode = load_mode()
        self.message = ""
        self.source = None
        root.title(TITLE)
        root.geometry("1200x720")
        root.minsize(960, 600)
        self._apply_mode("")

    def _apply_mode(self, text):
        theme.use(self.mode)
        self.root.config(bg=theme.BG)
        self._set_style()
        self._build()
        self.text.insert("1.0", text)
        self._refresh(self.message)
        theme.style_title_bar(self.root)

    def on_toggle_mode(self):
        text = self._get_text()
        for child in self.root.winfo_children():
            child.destroy()
        self.mode = other_mode(self.mode)
        save_mode(self.mode)
        self._apply_mode(text)

    def _set_style(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "Dark.Vertical.TScrollbar",
            background=theme.RULE,
            troughcolor=theme.BG,
            bordercolor=theme.BG,
            lightcolor=theme.RULE,
            darkcolor=theme.RULE,
            arrowcolor=theme.MUTED,
        )
        style.map(
            "Dark.Vertical.TScrollbar",
            background=[("disabled", theme.BG), ("active", theme.MUTED)],
            lightcolor=[("disabled", theme.BG)],
            darkcolor=[("disabled", theme.BG)],
            arrowcolor=[("disabled", theme.RULE)],
        )

    def _build(self):
        self._build_header()
        body = tk.Frame(self.root, bg=theme.BG)
        body.pack(fill="both", expand=True, padx=48)
        self._build_side(body)
        tk.Frame(body, bg=theme.RULE, width=1).pack(side="right", fill="y")
        self._build_manuscript(body)

    def _build_header(self):
        header = tk.Frame(self.root, bg=theme.BG)
        header.pack(fill="x", padx=48, pady=(22, 14))
        self._build_title(header)
        self._button(header, "点検する", self.on_check, "accent")
        self.export_button = self._button(header, "Wordに書き出す", self.on_export, "outline")
        self._button(header, "ファイルを開く", self.on_open, "flat")
        self._button(header, "空にする", self.on_clear, "muted")
        self._button(header, "点検の設定", self.on_options, "muted")
        symbol = "☀" if self.mode == DARK else "☽"
        toggle = self._button(header, symbol, self.on_toggle_mode, "muted")
        toggle.config(font=theme.gothic(18), pady=1)
        tk.Frame(self.root, bg=theme.TEXT, height=1).pack(fill="x", padx=48)

    def _build_title(self, header):
        title_font = font.Font(family=theme.MINCHO, size=-32, weight="bold")
        gap = 6
        width = sum(title_font.measure(c) + gap for c in TITLE)
        height = title_font.metrics("linespace")
        canvas = tk.Canvas(
            header, width=width, height=height, bg=theme.BG, highlightthickness=0
        )
        canvas.pack(side="left")
        x = 0
        for char in TITLE:
            canvas.create_text(x, 0, text=char, anchor="nw", font=title_font, fill=theme.TEXT)
            x += title_font.measure(char) + gap
        self.title_font = title_font

    def _button(self, master, text, command, kind):
        colors = {
            "accent": (theme.ACCENT, theme.BG, theme.ACCENT),
            "outline": (theme.BG, theme.TEXT, theme.TEXT),
            "flat": (theme.BG, theme.TEXT, theme.BG),
            "muted": (theme.BG, theme.MUTED, theme.BG),
        }
        background, foreground, border = colors[kind]
        frame = tk.Frame(master, bg=border, padx=1, pady=1)
        frame.pack(side="right", padx=(8, 0))
        styles = ("bold",) if kind == "accent" else ()
        button = tk.Button(
            frame,
            text=text,
            command=command,
            font=theme.gothic(14, *styles),
            bg=background,
            fg=foreground,
            activebackground=theme.RULE,
            activeforeground=theme.TEXT,
            disabledforeground=theme.RULE,
            relief="flat",
            bd=0,
            padx=30 if kind == "accent" else 14,
            pady=6,
            cursor="hand2",
        )
        button.pack()
        return button

    def _build_side(self, body):
        side = tk.Frame(body, bg=theme.BG, width=380)
        side.pack(side="right", fill="y")
        side.pack_propagate(False)
        inner = tk.Frame(side, bg=theme.BG)
        inner.pack(fill="both", expand=True, padx=(28, 0), pady=(22, 14))

        counts = tk.Frame(inner, bg=theme.BG)
        counts.pack(fill="x")
        self.total_label = tk.Label(
            counts, font=theme.mincho(44), fg=theme.ACCENT, bg=theme.BG
        )
        self.total_label.pack(side="left")
        tk.Label(
            counts, text="件の指摘", font=theme.gothic(15, "bold"), fg=theme.TEXT, bg=theme.BG
        ).pack(side="left", padx=8, anchor="s", pady=(0, 8))
        self.detail_label = tk.Label(
            counts, font=theme.gothic(12), fg=theme.MUTED, bg=theme.BG
        )
        self.detail_label.pack(side="right", anchor="s", pady=(0, 8))
        tk.Frame(inner, bg=theme.TEXT, height=2).pack(fill="x", pady=(8, 0))

        self.status_label = tk.Label(
            inner,
            font=theme.gothic(13),
            fg=theme.ACCENT,
            bg=theme.BG,
            justify="left",
            anchor="w",
            wraplength=340,
        )
        self.status_label.pack(side="bottom", fill="x")
        self.footer_label = tk.Label(
            inner,
            font=theme.gothic(12),
            fg=theme.MUTED,
            bg=theme.BG,
            justify="left",
            anchor="w",
            wraplength=340,
        )
        self.footer_label.pack(side="bottom", fill="x", pady=(8, 4))
        self.cards = CardList(inner, self.on_select)
        self.cards.pack(fill="both", expand=True)

    def _build_manuscript(self, body):
        frame = tk.Frame(body, bg=theme.BG)
        frame.pack(side="left", fill="both", expand=True, pady=(22, 14))
        scroll = ttk.Scrollbar(frame, orient="vertical", style="Dark.Vertical.TScrollbar")
        scroll.pack(side="right", fill="y", padx=(0, 8))
        self.text = tk.Text(
            frame,
            wrap="char",
            font=theme.mincho(20),
            width=1,
            height=1,
            bg=theme.BG,
            fg=theme.TEXT,
            insertbackground=theme.TEXT,
            selectbackground=theme.ACCENT,
            selectforeground=theme.BG,
            inactiveselectbackground=theme.ACCENT,
            relief="flat",
            bd=0,
            highlightthickness=0,
            padx=16,
            spacing1=6,
            spacing2=12,
            spacing3=6,
            yscrollcommand=scroll.set,
        )
        self.text.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.text.yview)
        self.text.tag_configure("confirm", background=theme.MARK_CONFIRM)
        self.text.tag_configure("fix", background=theme.MARK_FIX)
        self.text.tag_raise("sel")
        self.text.bind("<<Modified>>", self.on_modified)

    def _get_text(self):
        return self.text.get("1.0", "end-1c")

    def _refresh(self, message=""):
        self.message = message
        checked = self.session.can_export
        total, fix, confirm = self.session.counts()
        self.total_label.config(text=str(total) if checked else "－")
        self.detail_label.config(
            text=f"修正推奨{fix}　ご確認{confirm}" if checked else ""
        )
        empty = "指摘はありませんでした。" if checked else "「点検する」を押すと、ここに指摘が並びます。"
        self.cards.show(self.session.cards(), empty)
        self.footer_label.config(text=self.session.footer())
        if checked and not message:
            message = "点検が終わりました"
        self.status_label.config(text=message)
        self.export_button.config(state="normal" if checked else "disabled")
        self._mark()

    def _mark(self):
        self.text.tag_remove("fix", "1.0", "end")
        self.text.tag_remove("confirm", "1.0", "end")
        for start, end, severity in self.session.marks():
            tag = "fix" if severity == SEVERITY_FIX else "confirm"
            self.text.tag_add(tag, f"1.0+{start}c", f"1.0+{end}c")

    def on_open(self):
        path = filedialog.askopenfilename(
            title="ファイルを開く",
            filetypes=[("原稿ファイル", "*.txt *.docx")],
        )
        if not path:
            return
        if self._get_text().strip() and not messagebox.askyesno(
            "確認", "貼り付け欄の文章を、ファイルの内容に置き換えてもよいですか？"
        ):
            return
        try:
            content = load_text(path)
        except FileReadError as error:
            messagebox.showerror("読み込めませんでした", str(error))
            return
        self.text.delete("1.0", "end")
        self.text.insert("1.0", content)
        self.source = path
        self._refresh(self.session.text_changed(self._get_text()))

    def on_options(self):
        open_options(
            self.root, load_ignored_words(), load_disabled_rules(), self.on_save_options
        )

    def on_save_options(self, ignored_words, disabled_rules):
        save_ignored_words(ignored_words)
        save_disabled_rules(disabled_rules)
        message = self.session.options_changed()
        if message:
            self._refresh(message)

    def on_select(self, index):
        start, end = self.session.span(index)
        first = f"1.0+{start}c"
        last = f"1.0+{end}c"
        self.text.tag_remove("sel", "1.0", "end")
        self.text.tag_add("sel", first, last)
        self.text.mark_set("insert", first)
        self.text.see(first)
        self.text.focus_set()

    def on_check(self):
        self._refresh(self.session.check(self._get_text()))

    def on_modified(self, event):
        if not self.text.edit_modified():
            return
        self.text.edit_modified(False)
        message = self.session.text_changed(self._get_text())
        if message:
            self._refresh(message)

    def on_clear(self):
        self.text.delete("1.0", "end")
        self.source = None
        self.session.text_changed(self._get_text())
        self._refresh()

    def on_export(self):
        name = simpledialog.askstring(
            "表示名",
            "Wordのコメントの表示名（空欄なら「校正」）",
            initialvalue=load_author(),
            parent=self.root,
        )
        if name is None:
            return
        save_author(name)
        append_to = None
        if self.source and Path(self.source).suffix.lower() == ".docx":
            if self.session.matches(self.source):
                append_to = self.source
            elif not messagebox.askyesno(
                "確認",
                "原稿欄の内容が、開いたファイルと違います。\n"
                "元のコメントが入らない新しいファイルを作ります。よろしいですか？",
            ):
                return
        path = self._ask_path()
        if not path:
            return
        try:
            self.session.export(path, author_or_default(name), append_to)
        except (OSError, ValueError) as error:
            messagebox.showerror("書き出せませんでした", str(error))
            return
        messagebox.showinfo("書き出しました", path)

    def _ask_path(self):
        while True:
            path = filedialog.asksaveasfilename(
                title="Wordに書き出す",
                defaultextension=".docx",
                initialfile=default_name(self.source, datetime.now()),
                filetypes=[("Word 文書", "*.docx")],
            )
            if not path or not is_source(path, self.source):
                return path
            messagebox.showerror(
                "上書きできません", "開いた元のファイルは選べません。別の名前にしてください。"
            )

def main():
    root = tk.Tk()
    CheckerWindow(root)
    root.mainloop()