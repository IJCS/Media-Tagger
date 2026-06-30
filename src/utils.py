"""Shared utilities"""

import sys
from pathlib import Path


def resource_path(relative: str) -> Path:
    base = Path(sys._MEIPASS) if hasattr(sys, "_MEIPASS") else Path(__file__).resolve().parent.parent
    return base / relative


def app_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def set_icon(win) -> None:
    try:
        from PIL import Image, ImageTk
        p = resource_path("img/Ico.png")
        if not p.exists():
            return
        img   = Image.open(p).resize((32, 32), Image.LANCZOS)
        photo = ImageTk.PhotoImage(img)
        win.iconphoto(True, photo)
        win._icon_photo = photo
    except Exception:
        pass
