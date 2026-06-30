"""Hover tooltip widget"""

import tkinter as tk
from ..constants import C


class Tooltip:
    def __init__(self, widget: tk.Widget, text: str,
                 delay: int = 600, direction: str = "down"):
        self.widget     = widget
        self.text       = text
        self.delay      = delay
        self.direction  = direction
        self._job       = None
        self._win       = None
        self._lbl       = None

        widget.bind("<Enter>",       self._schedule, add="+")
        widget.bind("<Leave>",       self._cancel,   add="+")
        widget.bind("<ButtonPress>", self._cancel,   add="+")

    def set_text(self, text: str):
        self.text = text
        if self._lbl:
            try:
                self._lbl.config(text=text)
            except Exception:
                pass

    def _schedule(self, _event=None):
        self._cancel()
        self._job = self.widget.after(self.delay, self._show)

    def _cancel(self, _event=None):
        if self._job:
            self.widget.after_cancel(self._job)
            self._job = None
        self._destroy()

    def _show(self):
        if self._win:
            return
        win = tk.Toplevel(self.widget)
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        win.configure(bg=C["overlay"])
        self._win = win

        self._lbl = tk.Label(
            win, text=self.text,
            bg=C["overlay"], fg=C["text"],
            font=("Segoe UI", 8), padx=7, pady=3,
        )
        self._lbl.pack()

        win.update_idletasks()
        tw = win.winfo_width()
        th = win.winfo_height()
        bx = self.widget.winfo_rootx()
        bw = self.widget.winfo_width()
        cx = bx + bw // 2 - tw // 2

        if self.direction == "up":
            by = self.widget.winfo_rooty() - th - 5
        else:
            by = self.widget.winfo_rooty() + self.widget.winfo_height() + 5

        win.geometry(f"+{cx}+{by}")

    def _destroy(self):
        if self._win:
            try:
                self._win.destroy()
            except Exception:
                pass
            self._win = None
            self._lbl = None
