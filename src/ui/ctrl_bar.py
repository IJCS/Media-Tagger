"""Top control bar builder."""

import tkinter as tk
from .tooltip  import Tooltip
from .seek_bar import SeekBar
from ..constants import C


def build_ctrl_bar(viewer) -> None:
    bar = tk.Frame(viewer.root, bg=C["surface"], height=50, highlightthickness=0)
    bar.pack(fill=tk.X, side=tk.TOP)
    bar.pack_propagate(False)

    def mkbtn(parent, text, cmd, **kw):
        kw.setdefault("bg", C["overlay"])
        kw.setdefault("fg", C["text"])
        kw.setdefault("activebackground", "#585b70")
        kw.setdefault("activeforeground", C["text"])
        return tk.Button(
            parent, text=text, command=cmd,
            relief=tk.FLAT, font=("Segoe UI", 12),
            padx=10, pady=4, cursor="hand2", bd=0,
            highlightthickness=0, highlightbackground=C["surface"],
            **kw,
        )

    # Filename label
    viewer.lbl_file = tk.Label(
        bar, text="", bg=C["surface"], fg=C["subtext"],
        font=("Segoe UI", 11), anchor="w", width=28, cursor="hand2",
    )
    viewer.lbl_file.pack(side=tk.LEFT, padx=(10, 4), fill=tk.Y)
    viewer.lbl_file.bind("<Button-1>", lambda _e: viewer._reveal_in_explorer())
    Tooltip(viewer.lbl_file, "Open in Explorer")

    # Play / Pause
    viewer.btn_play = mkbtn(bar, "⏸", viewer.toggle_play_pause)
    viewer.btn_play.pack(side=tk.LEFT, padx=2, pady=7)
    viewer._play_tip = Tooltip(viewer.btn_play, "Pause")

    btn_prev = mkbtn(bar, "⏮", viewer.prev_file)
    btn_prev.pack(side=tk.LEFT, padx=2, pady=7)
    Tooltip(btn_prev, "Previous")

    btn_next = mkbtn(bar, "⏭", viewer.next_file)
    btn_next.pack(side=tk.LEFT, padx=2, pady=7)
    Tooltip(btn_next, "Next")

    # Volume
    viewer.btn_mute = mkbtn(bar, "🔊", viewer.toggle_mute)
    viewer.btn_mute.pack(side=tk.LEFT, padx=2, pady=7)
    viewer.btn_mute.bind("<Enter>", viewer._show_vol_popup)
    viewer.btn_mute.bind("<Leave>", viewer._schedule_hide_vol)

    # Delete button
    btn_del = mkbtn(
        bar, "🗑", viewer.move_to_deleted,
        bg="#3d1a1a", fg=C["red"],
        activebackground="#5a2020", activeforeground=C["red"],
    )
    btn_del.pack(side=tk.LEFT, padx=(10, 2), pady=7)
    Tooltip(btn_del, "Delete")

    viewer.btn_borderless = mkbtn(bar, "⛶", viewer._toggle_borderless)
    viewer.btn_borderless.pack(side=tk.LEFT, padx=(6, 2), pady=7)
    Tooltip(viewer.btn_borderless, "Toggle Borderless")

    # Counter / Timer
    viewer.lbl_counter = tk.Label(
        bar, text="0 / 0", bg=C["surface"], fg=C["muted"],
        font=("Segoe UI", 9), cursor="hand2", width=8,
    )
    viewer.lbl_counter.pack(side=tk.RIGHT, padx=(0, 12))
    viewer.lbl_counter.bind("<Button-1>", lambda _e: viewer._toggle_counter_mode())

    # Seekbar
    viewer.seek_bar = SeekBar(bar, on_seek=viewer.on_seek)
    viewer.seek_bar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10, pady=7)
