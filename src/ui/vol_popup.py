"""Volume MinMax"""

import tkinter as tk
from ..constants import C


class VolumeSlider(tk.Canvas):

    _PAD   = 8
    _TRACK = 3
    _DOT_R = 5

    def __init__(self, parent: tk.Widget, on_change=None, initial_vol: int = 100, **kwargs):
        kwargs.setdefault("width", 24)
        kwargs.setdefault("bg", C["surface"])
        kwargs.setdefault("highlightthickness", 0)
        super().__init__(parent, cursor="hand2", **kwargs)

        self._on_change = on_change
        self._fraction  = max(0.0, min(1.0, initial_vol / 200.0))
        self._dragging  = False

        self.bind("<Configure>",       lambda _e: self._redraw())
        self.bind("<Button-1>",        self._on_press)
        self.bind("<B1-Motion>",       self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)

    def set_volume(self, vol: int):
        self._fraction = max(0.0, min(1.0, vol / 200.0))
        self._redraw()

    def _redraw(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 4 or h < 4:
            return

        pad    = self._PAD
        cx     = w // 2
        usable = max(1, h - 2 * pad)

        # Background track
        self.create_line(cx, pad, cx, h - pad,
                         fill=C["overlay"], width=self._TRACK, capstyle="round")

        if self._fraction <= 0:
            return

        fill_y = h - pad - int(usable * self._fraction)
        self.create_line(cx, fill_y, cx, h - pad,
                         fill=C["blue"], width=self._TRACK, capstyle="round")

        r = self._DOT_R
        self.create_oval(cx - r, fill_y - r, cx + r, fill_y + r,
                         fill=C["blue"], outline=C["lavender"], width=1)

    def _on_press(self, event):
        self._dragging = True
        self._seek_to(event.y)

    def _on_drag(self, event):
        if self._dragging:
            self._seek_to(event.y)

    def _on_release(self, event):
        self._seek_to(event.y)
        self._dragging = False

    def _seek_to(self, y: int):
        h   = self.winfo_height()
        pad = self._PAD
        f   = 1.0 - (y - pad) / max(1, h - 2 * pad)
        f   = max(0.0, min(1.0, f))
        self._fraction = f
        self._redraw()
        if self._on_change:
            self._on_change(round(f * 200))


class VolumeMixin:

    def _show_vol_popup(self, _event=None):
        if self._vol_hide_job:
            self.root.after_cancel(self._vol_hide_job)
            self._vol_hide_job = None
        if self._vol_popup and self._vol_popup.winfo_exists():
            return

        popup = tk.Toplevel(self.root)
        popup.overrideredirect(True)
        popup.configure(bg=C["surface"])
        popup.attributes("-topmost", True)
        self._vol_popup = popup

        self.btn_mute.update_idletasks()
        bx = self.btn_mute.winfo_rootx()
        by = self.btn_mute.winfo_rooty() + self.btn_mute.winfo_height()
        popup.geometry(f"40x148+{bx}+{by}")

        self._vol_label = tk.Label(
            popup, text=f"{self._volume}%",
            bg=C["surface"], fg=C["subtext"], font=("Segoe UI", 7),
        )
        self._vol_label.pack(pady=(5, 2))

        self._vol_slider = VolumeSlider(
            popup,
            on_change=self._apply_volume,
            initial_vol=self._volume,
        )
        self._vol_slider.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))

        for w in (popup, self._vol_slider):
            w.bind("<Enter>", self._cancel_hide_vol)
            w.bind("<Leave>", self._schedule_hide_vol)

    def _schedule_hide_vol(self, _event=None):
        if self._vol_hide_job:
            self.root.after_cancel(self._vol_hide_job)
        self._vol_hide_job = self.root.after(400, self._hide_vol_popup)

    def _cancel_hide_vol(self, _event=None):
        if self._vol_hide_job:
            self.root.after_cancel(self._vol_hide_job)
            self._vol_hide_job = None

    def _hide_vol_popup(self):
        if self._vol_popup:
            try:
                self._vol_popup.destroy()
            except Exception:
                pass
        self._vol_popup    = None
        self._vol_slider   = None
        self._vol_hide_job = None
