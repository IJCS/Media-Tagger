"""Tag Editor window"""

import tkinter as tk
from ..constants import C
from .. import config as cfg


def _lighten(hex_color: str, factor: float = 0.14) -> str:
    h = hex_color.lstrip("#")
    if len(h) != 6:
        return hex_color
    try:
        r = min(255, round(int(h[0:2], 16) + (255 - int(h[0:2], 16)) * factor))
        g = min(255, round(int(h[2:4], 16) + (255 - int(h[2:4], 16)) * factor))
        b = min(255, round(int(h[4:6], 16) + (255 - int(h[4:6], 16)) * factor))
        return f"#{r:02x}{g:02x}{b:02x}"
    except ValueError:
        return hex_color


def _valid_hex(color: str) -> bool:
    h = color.lstrip("#")
    if len(h) not in (3, 6):
        return False
    try:
        int(h, 16)
        return True
    except ValueError:
        return False

class _ColorPicker:
    _SWATCHES = [
        "#f38ba8", "#eba0ac", "#fab387", "#f9e2af",
        "#a6e3a1", "#94e2d5", "#89dceb", "#89b4fa",
        "#74c7ec", "#b4befe", "#cba6f7", "#f5c2e7",
        "#cdd6f4", "#a6adc8", "#6c7086", "#45475a",
    ]

    def __init__(self, parent: tk.Widget, initial: str = "#89b4fa"):
        self.result = None
        self._color = initial if _valid_hex(initial) else "#89b4fa"

        self.win = tk.Toplevel(parent)
        self.win.title("Pick Color")
        self.win.configure(bg=C["bg"])
        self.win.resizable(False, False)
        self.win.grab_set()

        self._build()

        self.win.update_idletasks()
        px = parent.winfo_rootx() + (parent.winfo_width()  - 260) // 2
        py = parent.winfo_rooty() + (parent.winfo_height() - 320) // 2
        self.win.geometry(f"260x320+{px}+{py}")

        self.win.protocol("WM_DELETE_WINDOW", self._cancel)
        self.win.wait_window()

    def _build(self):
        self._preview = tk.Label(self.win, bg=self._color, height=3, relief=tk.FLAT)
        self._preview.pack(fill=tk.X, padx=14, pady=(14, 8))

        row = tk.Frame(self.win, bg=C["bg"])
        row.pack(padx=14, pady=4, fill=tk.X)
        tk.Label(row, text="#", bg=C["bg"], fg=C["subtext"],
                 font=("Segoe UI", 11, "bold")).pack(side=tk.LEFT)
        self._hex_var = tk.StringVar(value=self._color.lstrip("#").upper())
        tk.Entry(row, textvariable=self._hex_var,
                 bg=C["overlay"], fg=C["text"], insertbackground=C["text"],
                 relief=tk.FLAT, font=("Consolas", 11), width=9).pack(side=tk.LEFT, padx=(4, 0))
        self._hex_var.trace_add("write", self._on_hex_change)

        tk.Frame(self.win, bg=C["overlay"], height=1).pack(fill=tk.X, padx=14, pady=(10, 4))
        tk.Label(self.win, text="Presets", bg=C["bg"], fg=C["muted"],
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=14)

        grid = tk.Frame(self.win, bg=C["bg"])
        grid.pack(padx=14, pady=6)
        for i, col in enumerate(self._SWATCHES):
            s = tk.Label(grid, bg=col, width=2, cursor="hand2", relief=tk.FLAT)
            s.grid(row=i // 8, column=i % 8, padx=2, pady=2, ipady=5)
            s.bind("<Button-1>", lambda _e, c=col: self._apply(c))

        tk.Frame(self.win, bg=C["overlay"], height=1).pack(fill=tk.X, padx=14, pady=(6, 0))
        foot = tk.Frame(self.win, bg=C["bg"], pady=10)
        foot.pack()
        tk.Button(foot, text="OK", command=self._ok,
                  bg=C["blue"], fg=C["bg"],
                  activebackground=C["lavender"], activeforeground=C["bg"],
                  relief=tk.FLAT, font=("Segoe UI", 9, "bold"),
                  padx=20, pady=4, cursor="hand2", bd=0).pack(side=tk.LEFT, padx=(0, 6))
        tk.Button(foot, text="Cancel", command=self._cancel,
                  bg=C["overlay"], fg=C["text"],
                  activebackground="#585b70", activeforeground=C["text"],
                  relief=tk.FLAT, font=("Segoe UI", 9),
                  padx=12, pady=4, cursor="hand2", bd=0).pack(side=tk.LEFT)

    def _on_hex_change(self, *_):
        raw = self._hex_var.get().lstrip("#")
        candidate = "#" + raw
        if _valid_hex(candidate):
            self._color = candidate
            try:
                self._preview.config(bg=candidate)
            except Exception:
                pass

    def _apply(self, color: str):
        self._color = color
        self._hex_var.set(color.lstrip("#").upper())
        try:
            self._preview.config(bg=color)
        except Exception:
            pass

    def _ok(self):
        candidate = "#" + self._hex_var.get().lstrip("#")
        self.result = candidate if _valid_hex(candidate) else self._color
        self.win.destroy()

    def _cancel(self):
        self.win.destroy()


def _ask_string(parent: tk.Widget, title: str, prompt: str, initial: str = "") -> str | None:
    result = [None]
    dlg = tk.Toplevel(parent)
    dlg.title(title)
    dlg.configure(bg=C["bg"])
    dlg.resizable(False, False)
    dlg.grab_set()

    dlg.update_idletasks()
    px = parent.winfo_rootx() + (parent.winfo_width()  - 300) // 2
    py = parent.winfo_rooty() + (parent.winfo_height() - 130) // 2
    dlg.geometry(f"300x130+{px}+{py}")

    tk.Label(dlg, text=prompt, bg=C["bg"], fg=C["subtext"],
             font=("Segoe UI", 9)).pack(pady=(18, 6), padx=16)

    var   = tk.StringVar(value=initial)
    entry = tk.Entry(dlg, textvariable=var,
                     bg=C["overlay"], fg=C["text"], insertbackground=C["text"],
                     relief=tk.FLAT, font=("Segoe UI", 10), width=26)
    entry.pack(padx=16, pady=2)
    entry.focus_set()
    entry.select_range(0, tk.END)

    def _ok():
        result[0] = var.get()
        dlg.destroy()

    foot = tk.Frame(dlg, bg=C["bg"])
    foot.pack(pady=(10, 0))
    tk.Button(foot, text="OK", command=_ok,
              bg=C["blue"], fg=C["bg"],
              activebackground=C["lavender"], activeforeground=C["bg"],
              relief=tk.FLAT, font=("Segoe UI", 9, "bold"),
              padx=18, pady=4, cursor="hand2", bd=0).pack(side=tk.LEFT, padx=4)
    tk.Button(foot, text="Cancel", command=dlg.destroy,
              bg=C["overlay"], fg=C["text"],
              activebackground="#585b70", activeforeground=C["text"],
              relief=tk.FLAT, font=("Segoe UI", 9),
              padx=12, pady=4, cursor="hand2", bd=0).pack(side=tk.LEFT, padx=4)

    entry.bind("<Return>", lambda _e: _ok())
    entry.bind("<Escape>", lambda _e: dlg.destroy())
    dlg.protocol("WM_DELETE_WINDOW", dlg.destroy)
    dlg.wait_window()
    return result[0]


def _ask_confirm(parent: tk.Widget, message: str) -> bool:
    result = [False]
    dlg = tk.Toplevel(parent)
    dlg.title("Confirm")
    dlg.configure(bg=C["bg"])
    dlg.resizable(False, False)
    dlg.grab_set()

    dlg.update_idletasks()
    px = parent.winfo_rootx() + (parent.winfo_width()  - 300) // 2
    py = parent.winfo_rooty() + (parent.winfo_height() - 120) // 2
    dlg.geometry(f"300x120+{px}+{py}")

    tk.Label(dlg, text=message, bg=C["bg"], fg=C["subtext"],
             font=("Segoe UI", 9), wraplength=260, justify="center").pack(pady=(22, 12))

    def _yes():
        result[0] = True
        dlg.destroy()

    foot = tk.Frame(dlg, bg=C["bg"])
    foot.pack()
    tk.Button(foot, text="Delete", command=_yes,
              bg="#3d1a1a", fg=C["red"],
              activebackground="#5a2020", activeforeground=C["red"],
              relief=tk.FLAT, font=("Segoe UI", 9, "bold"),
              padx=16, pady=4, cursor="hand2", bd=0).pack(side=tk.LEFT, padx=4)
    tk.Button(foot, text="Cancel", command=dlg.destroy,
              bg=C["overlay"], fg=C["text"],
              activebackground="#585b70", activeforeground=C["text"],
              relief=tk.FLAT, font=("Segoe UI", 9),
              padx=12, pady=4, cursor="hand2", bd=0).pack(side=tk.LEFT, padx=4)

    dlg.bind("<Escape>", lambda _e: dlg.destroy())
    dlg.protocol("WM_DELETE_WINDOW", dlg.destroy)
    dlg.wait_window()
    return result[0]


def _show_warn(parent: tk.Widget, message: str):
    dlg = tk.Toplevel(parent)
    dlg.title("Warning")
    dlg.configure(bg=C["bg"])
    dlg.resizable(False, False)
    dlg.grab_set()

    dlg.update_idletasks()
    px = parent.winfo_rootx() + (parent.winfo_width()  - 280) // 2
    py = parent.winfo_rooty() + (parent.winfo_height() - 110) // 2
    dlg.geometry(f"280x110+{px}+{py}")

    tk.Label(dlg, text=message, bg=C["bg"], fg=C["subtext"],
             font=("Segoe UI", 9), wraplength=240, justify="center").pack(pady=(20, 10))
    tk.Button(dlg, text="OK", command=dlg.destroy,
              bg=C["overlay"], fg=C["text"],
              activebackground="#585b70", activeforeground=C["text"],
              relief=tk.FLAT, font=("Segoe UI", 9),
              padx=18, pady=4, cursor="hand2", bd=0).pack()

    dlg.bind("<Return>", lambda _e: dlg.destroy())
    dlg.bind("<Escape>", lambda _e: dlg.destroy())
    dlg.protocol("WM_DELETE_WINDOW", dlg.destroy)
    dlg.wait_window()


class TagEditorWindow:
    """Floating modal window for managing tag profiles."""

    def __init__(self, viewer):
        self.viewer        = viewer
        self.data          = cfg.load_full()
        self._current_name = self.data["active_profile"]

        self._tag_label_vars = []
        self._tag_colors     = []
        self._mod_label_vars = []

        self._build_window()
        self._build_content()
        self.win.protocol("WM_DELETE_WINDOW", self.win.destroy)
        self.win.grab_set()

    def _build_window(self):
        win = tk.Toplevel(self.viewer.root)
        win.title("Tag Editor")
        win.configure(bg=C["bg"])
        win.resizable(False, False)
        self.win = win
        self._center()

    def _center(self):
        self.win.update_idletasks()
        vr = self.viewer.root
        x  = vr.winfo_rootx() + (vr.winfo_width()  - 480) // 2
        y  = vr.winfo_rooty() + (vr.winfo_height() - 540) // 2
        self.win.geometry(f"480x540+{x}+{y}")

    # Layout

    def _build_content(self):
        self._build_header()
        self._build_footer()
        self._body = tk.Frame(self.win, bg=C["bg"])
        self._body.pack(fill=tk.BOTH, expand=True, padx=14)
        self._refresh_body()

    def _build_header(self):
        hdr = tk.Frame(self.win, bg=C["surface"], pady=7)
        hdr.pack(fill=tk.X)

        tk.Label(hdr, text="Profile:", bg=C["surface"], fg=C["subtext"],
                 font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=(12, 4))


        self._profile_var = tk.StringVar(value=self._current_name)

        self._profile_btn = tk.Menubutton(
            hdr, textvariable=self._profile_var,
            bg=C["overlay"], fg=C["text"],
            activebackground=C["surface"], activeforeground=C["text"],
            relief=tk.FLAT, font=("Segoe UI", 9),
            padx=10, pady=3, cursor="hand2",
            indicatoron=False,
            direction="below",
        )
        self._profile_btn.pack(side=tk.LEFT, padx=(0, 2))

        tk.Label(hdr, text="▾", bg=C["surface"], fg=C["muted"],
                 font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=(0, 6))

        self._profile_menu = tk.Menu(
            self._profile_btn, tearoff=0,
            bg=C["overlay"], fg=C["text"],
            activebackground=C["surface"], activeforeground=C["text"],
            font=("Segoe UI", 9), bd=0,
        )
        self._profile_btn["menu"] = self._profile_menu
        self._rebuild_menu()

        for text, cmd, extra in [
            ("+ New",  self._new_profile,   {}),
            ("Rename", self._rename_profile, {}),
            ("Delete", self._delete_profile,
             {"bg": "#3d1a1a", "fg": C["red"], "activebackground": "#5a2020"}),
        ]:
            tk.Button(
                hdr, text=text, command=cmd,
                bg=extra.get("bg", C["overlay"]),
                fg=extra.get("fg", C["text"]),
                activebackground=extra.get("activebackground", "#585b70"),
                activeforeground=C["text"],
                relief=tk.FLAT, font=("Segoe UI", 9),
                padx=8, pady=3, cursor="hand2", bd=0,
            ).pack(side=tk.LEFT, padx=2)

    def _build_footer(self):
        foot = tk.Frame(self.win, bg=C["surface"], pady=8)
        foot.pack(fill=tk.X, side=tk.BOTTOM)

        tk.Button(foot, text="Save & Apply", command=self._save_and_apply,
                  bg=C["blue"], fg=C["bg"],
                  activebackground=C["lavender"], activeforeground=C["bg"],
                  relief=tk.FLAT, font=("Segoe UI", 10, "bold"),
                  padx=18, pady=5, cursor="hand2", bd=0).pack(side=tk.RIGHT, padx=12)

        tk.Button(foot, text="Cancel", command=self.win.destroy,
                  bg=C["overlay"], fg=C["text"],
                  activebackground="#585b70", activeforeground=C["text"],
                  relief=tk.FLAT, font=("Segoe UI", 10),
                  padx=12, pady=5, cursor="hand2", bd=0).pack(side=tk.RIGHT, padx=2)

    # Body

    def _refresh_body(self):
        for w in self._body.winfo_children():
            w.destroy()

        profile = self.data["profiles"].get(self._current_name, {})
        tags = profile.get("tags", [])
        mods = profile.get("modifiers", [])

        self._tag_label_vars = [tk.StringVar(value=t["label"]) for t in tags]
        self._tag_colors     = [t.get("color", C["blue"]) for t in tags]
        self._mod_label_vars = [tk.StringVar(value=m["label"]) for m in mods]

        self._section_header(self._body, "TAGS", self._add_tag)
        self._tags_frame = tk.Frame(self._body, bg=C["bg"])
        self._tags_frame.pack(fill=tk.X)
        for i in range(len(self._tag_label_vars)):
            self._build_tag_row(i)

        tk.Frame(self._body, bg=C["overlay"], height=1).pack(fill=tk.X, pady=(12, 0))

        self._section_header(self._body, "MODIFIERS", self._add_mod)
        self._mods_frame = tk.Frame(self._body, bg=C["bg"])
        self._mods_frame.pack(fill=tk.X)
        for i in range(len(self._mod_label_vars)):
            self._build_mod_row(i)

    def _section_header(self, parent, title: str, add_cmd):
        row = tk.Frame(parent, bg=C["bg"])
        row.pack(fill=tk.X, pady=(10, 2))
        tk.Label(row, text=title, bg=C["bg"], fg=C["muted"],
                 font=("Segoe UI", 8, "bold")).pack(side=tk.LEFT)
        tk.Button(row, text="+ Add", command=add_cmd,
                  bg=C["overlay"], fg=C["subtext"],
                  activebackground="#585b70", activeforeground=C["text"],
                  relief=tk.FLAT, font=("Segoe UI", 8),
                  padx=8, pady=2, cursor="hand2", bd=0).pack(side=tk.RIGHT)

    def _build_tag_row(self, idx: int):
        row = tk.Frame(self._tags_frame, bg=C["surface"], pady=2)
        row.pack(fill=tk.X, pady=2, padx=2)

        swatch = tk.Label(row, bg=self._tag_colors[idx], width=3,
                          cursor="hand2", relief=tk.FLAT)
        swatch.pack(side=tk.LEFT, padx=(8, 4), pady=5, ipady=6)
        swatch.bind("<Button-1>", lambda _e, i=idx: self._pick_color(i))

        tk.Entry(row, textvariable=self._tag_label_vars[idx],
                 bg=C["overlay"], fg=C["text"], insertbackground=C["text"],
                 relief=tk.FLAT, font=("Segoe UI", 10), width=18).pack(
                 side=tk.LEFT, padx=4, pady=5)

        tk.Button(row, text="✕", command=lambda i=idx: self._remove_tag(i),
                  bg=C["surface"], fg=C["muted"],
                  activebackground=C["overlay"], activeforeground=C["red"],
                  relief=tk.FLAT, font=("Segoe UI", 10),
                  padx=4, pady=1, cursor="hand2", bd=0).pack(side=tk.RIGHT, padx=8)

    def _build_mod_row(self, idx: int):
        row = tk.Frame(self._mods_frame, bg=C["surface"], pady=2)
        row.pack(fill=tk.X, pady=2, padx=2)

        tk.Entry(row, textvariable=self._mod_label_vars[idx],
                 bg=C["overlay"], fg=C["text"], insertbackground=C["text"],
                 relief=tk.FLAT, font=("Segoe UI", 10), width=18).pack(
                 side=tk.LEFT, padx=12, pady=5)

        tk.Button(row, text="✕", command=lambda i=idx: self._remove_mod(i),
                  bg=C["surface"], fg=C["muted"],
                  activebackground=C["overlay"], activeforeground=C["red"],
                  relief=tk.FLAT, font=("Segoe UI", 10),
                  padx=4, pady=1, cursor="hand2", bd=0).pack(side=tk.RIGHT, padx=8)


    def _pick_color(self, idx: int):
        picker = _ColorPicker(self.win, self._tag_colors[idx])
        if picker.result:
            self._tag_colors[idx] = picker.result
            self._commit_current()
            self._refresh_body()

    def _add_tag(self):
        self._commit_current()
        n = len(self._tag_label_vars) + 1
        self.data["profiles"][self._current_name]["tags"].append(
            {"label": f"Tag{n}", "color": C["blue"], "color_hover": C["sky"]}
        )
        self._refresh_body()

    def _remove_tag(self, idx: int):
        if len(self._tag_label_vars) <= 1:
            _show_warn(self.win, "At least one tag is required.")
            return
        self._commit_current()
        self.data["profiles"][self._current_name]["tags"].pop(idx)
        self._refresh_body()


    def _add_mod(self):
        self._commit_current()
        n = len(self._mod_label_vars) + 1
        self.data["profiles"][self._current_name]["modifiers"].append(
            {"label": f"Mod{n}"}
        )
        self._refresh_body()

    def _remove_mod(self, idx: int):
        self._commit_current()
        self.data["profiles"][self._current_name]["modifiers"].pop(idx)
        self._refresh_body()

    def _on_profile_select(self, name: str):
        self._commit_current()
        self._current_name = name
        self.data["active_profile"] = name
        self._profile_var.set(name)
        self._refresh_body()

    def _new_profile(self):
        name = _ask_string(self.win, "New Profile", "Profile name:")
        if not name or not name.strip():
            return
        name = name.strip()
        if name in self.data["profiles"]:
            _show_warn(self.win, f"Profile '{name}' already exists.")
            return
        self._commit_current()
        self.data["profiles"][name] = {
            "tags":      [{"label": "Tag1", "color": C["blue"], "color_hover": C["sky"]}],
            "modifiers": [{"label": "Mod1"}],
        }
        self.data["active_profile"] = name
        self._current_name = name
        self._rebuild_menu()
        self._profile_var.set(name)
        self._refresh_body()

    def _rename_profile(self):
        old = self._current_name
        new = _ask_string(self.win, "Rename Profile",
                          f"New name for '{old}':", initial=old)
        if not new or not new.strip() or new.strip() == old:
            return
        new = new.strip()
        if new in self.data["profiles"]:
            _show_warn(self.win, f"Profile '{new}' already exists.")
            return
        self._commit_current()
        self.data["profiles"] = {
            (new if k == old else k): v for k, v in self.data["profiles"].items()
        }
        self.data["active_profile"] = new
        self._current_name = new
        self._rebuild_menu()
        self._profile_var.set(new)
        self._refresh_body()

    def _delete_profile(self):
        name = self._current_name
        if len(self.data["profiles"]) <= 1:
            _show_warn(self.win, "Cannot delete the only profile.")
            return
        if not _ask_confirm(self.win, f"Delete profile '{name}'?"):
            return
        del self.data["profiles"][name]
        new_active = next(iter(self.data["profiles"]))
        self.data["active_profile"] = new_active
        self._current_name = new_active
        self._rebuild_menu()
        self._profile_var.set(new_active)
        self._refresh_body()

    def _rebuild_menu(self):
        self._profile_menu.delete(0, "end")
        for pname in self.data["profiles"]:
            self._profile_menu.add_command(
                label=pname,
                command=lambda n=pname: self._on_profile_select(n),
            )


    def _collect_current(self) -> dict:
        tags = [
            {
                "label":       lvar.get().strip() or f"Tag{i + 1}",
                "color":       self._tag_colors[i],
                "color_hover": _lighten(self._tag_colors[i]),
            }
            for i, lvar in enumerate(self._tag_label_vars)
        ]
        mods = [
            {"label": lvar.get().strip() or f"Mod{i + 1}"}
            for i, lvar in enumerate(self._mod_label_vars)
        ]
        return {"tags": tags, "modifiers": mods}

    def _commit_current(self):
        if self._current_name in self.data["profiles"]:
            self.data["profiles"][self._current_name] = self._collect_current()

    def _save_and_apply(self):
        self._commit_current()
        mods   = self.data["profiles"][self._current_name].get("modifiers", [])
        labels = [m["label"] for m in mods]
        if len(labels) != len(set(labels)):
            _show_warn(self.win, "Modifier labels must be unique within a profile.")
            return
        self.data["active_profile"] = self._current_name
        cfg.save(self.data)
        self.viewer._reload_tags()
        self.win.destroy()
