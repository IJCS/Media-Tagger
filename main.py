#!/usr/bin/env python3
"""Media Tagger — Main menu"""

import os
import tkinter as tk
import webbrowser
from tkinter import filedialog, messagebox


def _center(win, w, h):
    win.update_idletasks()
    sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
    win.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")


def _set_icon(win):
    try:
        from src.utils import set_icon
        set_icon(win)
    except Exception:
        pass


def _show_support(parent):
    from src.constants import C

    win = tk.Toplevel(parent)
    win.title("About")
    win.configure(bg=C["bg"])
    win.resizable(False, False)
    _set_icon(win)

    win.update_idletasks()
    px = parent.winfo_rootx() + (parent.winfo_width()  - 300) // 2
    py = parent.winfo_rooty() + (parent.winfo_height() - 210) // 2
    win.geometry(f"300x210+{px}+{py}")

    tk.Label(win, text="🎬  Media Tagger",
             bg=C["bg"], fg=C["text"],
             font=("Segoe UI", 16, "bold")).pack(pady=(28, 2))

    tk.Label(win, text="IJCS · 2026",
             bg=C["bg"], fg=C["muted"],
             font=("Segoe UI", 9)).pack(pady=(0, 16))

    tk.Frame(win, bg=C["overlay"], height=1).pack(fill=tk.X, padx=28)

    def link_row(label, url):
        row = tk.Frame(win, bg=C["bg"])
        row.pack(fill=tk.X, padx=28, pady=5)
        tk.Label(row, text=f"{label}",
                 bg=C["bg"], fg=C["subtext"],
                 font=("Segoe UI", 9), width=8, anchor="w").pack(side=tk.LEFT)
        lbl = tk.Label(row, text=url,
                       bg=C["bg"], fg=C["blue"],
                       font=("Segoe UI", 9), cursor="hand2")
        lbl.pack(side=tk.LEFT)
        lbl.bind("<Button-1>", lambda _e, u=url: webbrowser.open(f"https://{u}"))

    link_row("GitHub", "github.com/IJCS/Media-Tagger")
    link_row("Support", "ko-fi.com/H2H11RMG69")

    win.grab_set()


def main():
    root = tk.Tk()
    root.title("Media Tagger")
    root.resizable(False, False)
    root.configure(bg="#1e1e2e")
    _center(root, 500, 260)
    _set_icon(root)

    selected = {"folder": None}

    def on_select():
        folder = filedialog.askdirectory(title="Select media folder")
        if folder:
            selected["folder"] = folder
            lbl_path.config(text=folder, fg="#a6adc8")
            btn_start.config(state=tk.NORMAL)

    def on_start():
        folder = selected["folder"]
        if not folder or not os.path.isdir(folder):
            messagebox.showwarning("Error", "Invalid folder.")
            return
        root.destroy()
        launch_viewer(folder)

    tk.Label(
        root, text="🎬  Media Tagger",
        font=("Segoe UI", 20, "bold"),
        bg="#1e1e2e", fg="#cdd6f4",
    ).pack(pady=(28, 4))

    tk.Label(
        root, text="Select the folder containing your media files",
        font=("Segoe UI", 10), bg="#1e1e2e", fg="#6c7086",
    ).pack(pady=(0, 18))

    row = tk.Frame(root, bg="#1e1e2e")
    row.pack()

    tk.Button(
        row, text="📁  Browse…", command=on_select,
        bg="#313244", fg="#cdd6f4", relief=tk.FLAT,
        font=("Segoe UI", 10), padx=16, pady=7,
        cursor="hand2", activebackground="#45475a", activeforeground="#cdd6f4",
    ).pack(side=tk.LEFT, padx=(0, 8))

    btn_start = tk.Button(
        row, text="▶  Start", command=on_start,
        bg="#89b4fa", fg="#1e1e2e", relief=tk.FLAT,
        font=("Segoe UI", 10, "bold"), padx=16, pady=7,
        cursor="hand2", state=tk.DISABLED,
        activebackground="#74c7ec", activeforeground="#1e1e2e",
        disabledforeground="#45475a",
    )
    btn_start.pack(side=tk.LEFT)

    lbl_path = tk.Label(
        root, text="No folder selected",
        font=("Segoe UI", 8), bg="#1e1e2e", fg="#45475a",
        wraplength=460, justify="center",
    )
    lbl_path.pack(pady=(12, 0))

    footer = tk.Frame(root, bg="#1e1e2e")
    footer.pack(fill=tk.X, side=tk.BOTTOM, pady=(0, 10))

    tk.Button(
        footer, text="Donate",
        command=lambda: _show_support(root),
        bg="#1e1e2e", fg="#6c7086", relief=tk.FLAT,
        font=("Segoe UI", 8), padx=10, pady=4,
        cursor="hand2",
        activebackground="#1e1e2e", activeforeground="#a6adc8",
        bd=0,
    ).pack(side=tk.RIGHT, padx=12)

    root.bind("<Return>", lambda e: on_start())
    root.mainloop()


def launch_viewer(folder: str):
    try:
        from src.viewer import ViewerWindow
    except ImportError as e:
        messagebox.showerror("Import error", str(e))
        return

    root = tk.Tk()
    _set_icon(root)
    app = ViewerWindow(root, folder)
    if app.initialized:
        root.mainloop()
    else:
        root.destroy()


if __name__ == "__main__":
    main()
