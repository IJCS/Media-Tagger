"""ViewerWindow"""

import os
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from .constants import MEDIA_EXTS, C
from .utils     import set_icon
from . import config as cfg
from .playback      import PlaybackMixin
from .file_ops      import FileOpsMixin
from .ui.vol_popup  import VolumeMixin
from .ui.ctrl_bar   import build_ctrl_bar
from .ui.tag_bar    import build_tag_bar


class ViewerWindow(PlaybackMixin, FileOpsMixin, VolumeMixin):

    def __init__(self, root: tk.Tk, folder: str):
        self.root   = root
        self.folder = folder
        self.files: list = []
        self.current_index  = 0
        self.is_muted       = False
        self.initialized    = False
        self._is_borderless = False
        self._navigating    = False
        self._direction     = 1
        self._counter_mode  = 0

        self._gif_job    = None
        self._gif_frames = []
        self._gif_delays = []
        self._gif_idx    = 0
        self._photo_ref  = None

        self._volume       = 100
        self._vol_popup    = None
        self._vol_slider   = None
        self._vol_hide_job = None
        self._progress_job = None

        self._config = cfg.load_active_profile()

        self.toggle_vars: dict = {}
        self.toggle_btns: dict = {}
        for mod in self._config["modifiers"]:
            self.toggle_vars[mod["label"]] = tk.BooleanVar(value=False)

        self._init_vlc()
        self._index_files()

        if not self.files:
            messagebox.showwarning("No files",
                                   "No media files found in the selected folder.")
            return

        self._build_ui()
        self.initialized = True

        self.root.title("Media Tagger")
        self.root.configure(bg=C["bg"])
        set_icon(self.root)
        self._maximize()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        for seq in ("<space>", "k", "s"):
            self.root.bind_all(seq, self._hk_play_pause)
        for seq in ("<Left>", "a", "j"):
            self.root.bind_all(seq, self._hk_prev)
        for seq in ("<Right>", "d", "l"):
            self.root.bind_all(seq, self._hk_next)
        self.root.bind_all("<Delete>", self._hk_delete)
        self._bind_number_keys()

        self.root.after(200, self.show_current)

    # Init

    def _maximize(self):
        try:
            self.root.state("zoomed")
        except Exception:
            try:
                self.root.attributes("-zoomed", True)
            except Exception:
                sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
                self.root.geometry(f"{sw}x{sh}+0+0")

    def _index_files(self):
        try:
            entries = sorted(os.listdir(self.folder), key=lambda x: x.lower())
        except PermissionError:
            return
        for name in entries:
            if name in ("_deleted", "_eliminados"):
                continue
            full = os.path.join(self.folder, name)
            if os.path.isfile(full) and Path(name).suffix.lower() in MEDIA_EXTS:
                self.files.append(full)

    def _bind_number_keys(self):
        for i, tag_def in enumerate(self._config["tags"]):
            label = tag_def["label"]
            self.root.bind_all(str(i + 1), lambda e, l=label: self.tag_and_next(l))

    # UI

    def _build_ui(self):
        build_ctrl_bar(self)
        self._build_media_area()
        build_tag_bar(self)

    def _build_media_area(self):
        self.media_container = tk.Frame(self.root, bg="black")
        self.media_container.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(self.media_container, bg="black", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.vlc_frame = tk.Frame(self.media_container, bg="black")

    # Hotkeys

    def _entry_focused(self) -> bool:
        """Returns True when a text entry widget has focus (e.g. Tag Editor)."""
        fw = self.root.focus_get()
        return fw is not None and fw.winfo_class() in ("Entry", "Text")

    # Modifiers

    def _toggle(self, key: str):
        val = not self.toggle_vars[key].get()
        self.toggle_vars[key].set(val)
        b = self.toggle_btns[key]
        if val:
            b.config(bg=C["yellow"], fg=C["bg"],
                     activebackground=C["peach"], activeforeground=C["bg"])
        else:
            b.config(bg=C["overlay"], fg=C["muted"],
                     activebackground=C["overlay"], activeforeground=C["text"])

    def _reset_toggles(self):
        for key in list(self.toggle_vars.keys()):
            self.toggle_vars[key].set(False)
            if key in self.toggle_btns:
                self.toggle_btns[key].config(
                    bg=C["overlay"], fg=C["muted"],
                    activebackground=C["overlay"], activeforeground=C["text"])

    # Direction

    def _toggle_direction(self):
        self._direction *= -1
        self.btn_direction.config(text="→" if self._direction == 1 else "←")

    # Counter

    def _toggle_counter_mode(self):
        self._counter_mode = 1 - self._counter_mode
        self._update_counter()

    def _update_counter(self):
        if self._counter_mode == 1:
            remaining = self._get_remaining_seconds()
            if remaining is not None:
                mins, secs = divmod(int(remaining), 60)
                self.lbl_counter.config(text=f"-{mins:02d}:{secs:02d}")
                return
        self.lbl_counter.config(text=f"{self.current_index + 1} / {len(self.files)}")

    # Hotkeys set

    def _hk_play_pause(self, _event=None):
        if self._entry_focused():
            return
        self.toggle_play_pause()
        return "break"

    def _hk_prev(self, _event=None):
        if self._entry_focused():
            return
        self.prev_file()
        return "break"

    def _hk_next(self, _event=None):
        if self._entry_focused():
            return
        self.next_file()
        return "break"

    def _hk_delete(self, _event=None):
        if self._entry_focused():
            return
        self.move_to_deleted()
        return "break"

    # Borderless toggle

    def _toggle_borderless(self):
        self._is_borderless = not self._is_borderless
        if self._is_borderless:
            self.root.overrideredirect(True)
            sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
            self.root.geometry(f"{sw}x{sh}+0+0")
            self.btn_borderless.config(text="❎", bg=C["mauve"], fg=C["bg"],
                                       activebackground=C["lavender"], activeforeground=C["bg"])
        else:
            self.root.overrideredirect(False)
            self._maximize()
            self.btn_borderless.config(text="⛶", bg=C["overlay"], fg=C["text"],
                                       activebackground="#585b70", activeforeground=C["text"])
        self.root.focus_force()

    # Open in explorer

    def _reveal_in_explorer(self):
        path = self._current_path()
        if not path or not os.path.exists(path):
            return
        try:
            if sys.platform == "win32":
                subprocess.Popen(["explorer", "/select,", os.path.normpath(path)])
            elif sys.platform == "darwin":
                subprocess.Popen(["open", "-R", path])
            else:
                subprocess.Popen(["xdg-open", os.path.dirname(path)])
        except Exception as exc:
            messagebox.showerror("Error", f"Could not open explorer:\n{exc}")

    # Tag bar reload

    def _reload_tags(self):
        self._config = cfg.load_active_profile()

        self.toggle_vars = {}
        self.toggle_btns = {}
        for mod in self._config["modifiers"]:
            self.toggle_vars[mod["label"]] = tk.BooleanVar(value=False)

        for w in list(self.root.pack_slaves()):
            try:
                if w.pack_info().get("side") == "bottom":
                    w.destroy()
                    break
            except Exception:
                pass

        build_tag_bar(self)

        for i in range(9):
            try:
                self.root.unbind_all(str(i + 1))
            except Exception:
                pass
        self._bind_number_keys()

    # Display

    def show_current(self):
        path = self._current_path()
        if not path:
            return
        if not os.path.exists(path):
            self._do_advance()
            return
        self.lbl_file.config(text=f"  {os.path.basename(path)}")
        self._update_counter()
        self._dispatch_media(path)

    # Close

    def _on_close(self):
        self._hide_vol_popup()
        self._stop_vlc_sync()
        try:
            if self.vlc_player:
                self.vlc_player.release()
            if self.vlc_instance:
                self.vlc_instance.release()
        except Exception:
            pass
        self.root.destroy()
