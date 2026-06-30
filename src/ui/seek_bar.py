import tkinter as tk
from ..constants import C


class SeekBar(tk.Canvas):

    _PAD   = 10
    _TRACK = 3
    _DOT_R = 5

    def __init__(self, parent: tk.Widget, on_seek=None, **kwargs):
        kwargs.setdefault("height", 24)
        kwargs.setdefault("bg", C["surface"])
        kwargs.setdefault("highlightthickness", 0)
        super().__init__(parent, **kwargs)

        self._on_seek  = on_seek
        self._fraction = 0.0
        self._enabled  = True
        self._dragging = False

        self.bind("<Configure>",       lambda _e: self._redraw())
        self.bind("<Button-1>",        self._on_press)
        self.bind("<B1-Motion>",       self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)

    def set_fraction(self, f: float):
        self._fraction = max(0.0, min(1.0, float(f)))
        self._redraw()

    def set_enabled(self, enabled: bool):
        self._enabled = enabled
        self.config(cursor="hand2" if enabled else "")
        self._redraw()

    def is_dragging(self) -> bool:
        return self._dragging

    def _redraw(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 4 or h < 4:
            return

        pad    = self._PAD
        cy     = h // 2
        usable = max(1, w - 2 * pad)

        track_col = C["overlay"] if self._enabled else "#2a2a3e"
        self.create_line(pad, cy, w - pad, cy,
                         fill=track_col, width=self._TRACK, capstyle="round")

        if not self._enabled or self._fraction <= 0:
            return

        fill_x = pad + int(usable * self._fraction)
        self.create_line(pad, cy, fill_x, cy,
                         fill=C["blue"], width=self._TRACK, capstyle="round")

        r = self._DOT_R
        self.create_oval(fill_x - r, cy - r, fill_x + r, cy + r,
                         fill=C["blue"], outline=C["lavender"], width=1)

    def _on_press(self, event):
        if not self._enabled:
            return
        self._dragging = True
        self._seek_to(event.x)

    def _on_drag(self, event):
        if self._enabled and self._dragging:
            self._seek_to(event.x)

    def _on_release(self, event):
        if not self._enabled:
            return
        self._seek_to(event.x)
        self._dragging = False

    def _seek_to(self, x: int):
        w   = self.winfo_width()
        pad = self._PAD
        f   = (x - pad) / max(1, w - 2 * pad)
        f   = max(0.0, min(1.0, f))
        self._fraction = f
        self._redraw()
        if self._on_seek:
            self._on_seek(f)
