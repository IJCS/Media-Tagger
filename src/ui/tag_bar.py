"""Bottom tag bar builder."""

import tkinter as tk
from .tooltip    import Tooltip
from .tag_editor import TagEditorWindow
from ..constants import C


def build_tag_bar(viewer) -> None:
    bar = tk.Frame(viewer.root, bg=C["surface"], height=58, highlightthickness=0)
    bar.pack(fill=tk.X, side=tk.BOTTOM)
    bar.pack_propagate(False)

    bar.columnconfigure(1, weight=1)
    bar.rowconfigure(0, weight=1)

    # Direction toggle
    arrow = "→" if viewer._direction == 1 else "←"
    viewer.btn_direction = tk.Button(
        bar, text=arrow,
        bg=C["overlay"], fg=C["text"],
        activebackground="#585b70", activeforeground=C["text"],
        relief=tk.FLAT, font=("Segoe UI", 14, "bold"),
        padx=12, pady=6, cursor="hand2", bd=0,
        highlightthickness=0, highlightbackground=C["surface"],
        command=viewer._toggle_direction,
    )
    viewer.btn_direction.grid(row=0, column=0, padx=(8, 4), pady=8, sticky="ns")
    Tooltip(viewer.btn_direction, "Order", direction="up")

    # Tag editor
    btn_editor = tk.Button(
        bar, text="🏷",
        bg=C["overlay"], fg=C["text"],
        activebackground="#585b70", activeforeground=C["text"],
        relief=tk.FLAT, font=("Segoe UI", 13),
        padx=12, pady=6, cursor="hand2", bd=0,
        highlightthickness=0, highlightbackground=C["surface"],
        command=lambda: TagEditorWindow(viewer),
    )
    btn_editor.grid(row=0, column=2, padx=(4, 8), pady=8, sticky="ns")
    Tooltip(btn_editor, "Edit tags", direction="up")

    # Tags and modifiers
    center = tk.Frame(bar, bg=C["surface"])
    center.grid(row=0, column=1, sticky="ns")

    for i, tag_def in enumerate(viewer._config["tags"]):
        label       = tag_def["label"]
        bg_color    = tag_def.get("color",       C["blue"])
        hover_color = tag_def.get("color_hover", C["sky"])

        wrapper = tk.Frame(center, bg=C["surface"])
        wrapper.pack(side=tk.LEFT, padx=4, pady=8)

        btn = tk.Button(
            wrapper, text=label,
            bg=bg_color, fg="#1e1e2e",
            activebackground=hover_color, activeforeground="#1e1e2e",
            relief=tk.FLAT, font=("Segoe UI", 13, "bold"),
            padx=22, pady=7, cursor="hand2", bd=0,
            highlightthickness=0, highlightbackground=C["surface"],
            command=lambda l=label: viewer.tag_and_next(l),
        )
        btn.pack()

        tk.Label(
            wrapper, text=str(i + 1),
            font=("Segoe UI", 6, "bold"),
            bg=bg_color, fg="#1e1e2e", padx=2, pady=0,
        ).place(relx=1.0, rely=1.0, anchor="se", x=-3, y=-3)

    tk.Frame(center, bg=C["overlay"], width=2).pack(
        side=tk.LEFT, fill=tk.Y, padx=12, pady=10
    )

    for mod in viewer._config["modifiers"]:
        key = mod["label"]
        b = tk.Button(
            center, text=key,
            bg=C["overlay"], fg=C["muted"],
            activebackground=C["overlay"], activeforeground=C["text"],
            relief=tk.FLAT, font=("Segoe UI", 12, "bold"),
            padx=13, pady=7, cursor="hand2", bd=0,
            highlightthickness=0, highlightbackground=C["surface"],
            command=lambda k=key: viewer._toggle(k),
        )
        b.pack(side=tk.LEFT, padx=3, pady=8)
        viewer.toggle_btns[key] = b
