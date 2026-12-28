import tkinter as tk
from tkinter import ttk

from genkou_checker import theme
from genkou_checker.finding import SEVERITY_FIX

WRAP = 320
SHORT = 14


class CardList(tk.Frame):
    def __init__(self, master, on_select):
        super().__init__(master, bg=theme.BG)
        self.on_select = on_select
        self.canvas = tk.Canvas(self, bg=theme.BG, highlightthickness=0, width=1, height=1)
        scroll = ttk.Scrollbar(
            self,
            orient="vertical",
            command=self.canvas.yview,
            style="Dark.Vertical.TScrollbar",
        )
        scroll.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.config(yscrollcommand=scroll.set)
        self.inner = tk.Frame(self.canvas, bg=theme.BG)
        window = self.canvas.create_window(0, 0, window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", self._update_region)
        self.canvas.bind(
            "<Configure>",
            lambda event: self.canvas.itemconfig(window, width=event.width),
        )
        self.bind("<Enter>", lambda event: self.bind_all("<MouseWheel>", self._wheel))
        self.bind("<Leave>", lambda event: self.unbind_all("<MouseWheel>"))

    def show(self, cards, empty_message):
        for child in self.inner.winfo_children():
            child.destroy()
        if not cards:
            self._label(self.inner, empty_message, theme.gothic(13), theme.MUTED).pack(
                anchor="w", pady=18
            )
        for index, card in enumerate(cards):
            self._add_card(index, card)
        self.canvas.yview_moveto(0)

    def _add_card(self, index, card):
        box = tk.Frame(self.inner, bg=theme.BG)
        box.pack(fill="x")
        head = tk.Frame(box, bg=theme.BG)
        head.pack(fill="x", pady=(16, 0))
        number = f"{index + 1:02}"
        self._label(head, number, theme.mincho(15), theme.ACCENT).pack(side="left")
        chip = self._label(head, card.severity, theme.gothic(12), theme.TEXT)
        chip.config(
            bg=theme.MARK_FIX if card.severity == SEVERITY_FIX else theme.MARK_CONFIRM,
            padx=8,
        )
        chip.pack(side="left", padx=10)
        self._label(head, card.rule, theme.gothic(12), theme.MUTED).pack(side="left")
        self._add_body(box, card)
        tk.Frame(box, bg=theme.RULE, height=1).pack(fill="x", pady=(16, 0))
        self._bind_click(box, index)

    def _add_body(self, box, card):
        body = tk.Frame(box, bg=theme.BG)
        body.pack(fill="x", pady=(8, 0))
        if not card.fix:
            self._label(body, card.message, theme.mincho(17), theme.TEXT).pack(anchor="w")
            return
        short = len(card.surface) + len(card.fix) <= SHORT
        side = "left" if short else "top"
        anchor = "s" if short else "w"
        before = self._label(body, card.surface, theme.mincho(19, "overstrike"), theme.MUTED)
        before.pack(side=side, anchor=anchor)
        arrow = self._label(body, "→", theme.mincho(19), theme.ACCENT)
        arrow.pack(side=side, anchor=anchor, padx=12 if short else 0)
        after = self._label(body, card.fix, theme.mincho(19, "bold"), theme.TEXT)
        after.pack(side=side, anchor=anchor)

    def _label(self, master, text, font, color):
        return tk.Label(
            master,
            text=text,
            font=font,
            fg=color,
            bg=theme.BG,
            wraplength=WRAP,
            justify="left",
        )

    def _bind_click(self, widget, index):
        widget.bind("<Button-1>", lambda event: self.on_select(index))
        widget.config(cursor="hand2")
        for child in widget.winfo_children():
            self._bind_click(child, index)

    def _update_region(self, event):
        self.canvas.config(scrollregion=self.canvas.bbox("all"))

    def _wheel(self, event):
        if self.inner.winfo_height() > self.canvas.winfo_height():
            self.canvas.yview_scroll(-event.delta // 120, "units")