"""File rename, delete and navigation."""

import os
import shutil
from pathlib import Path
from tkinter import messagebox

_DELETED_DIR = "_deleted"


class FileOpsMixin:

    def _current_path(self):
        if 0 <= self.current_index < len(self.files):
            return self.files[self.current_index]
        return None

    def _safe_path(self, directory: str, stem: str, ext: str) -> str:
        candidate = os.path.join(directory, f"{stem}{ext}")
        if not os.path.exists(candidate):
            return candidate
        n = 2
        while True:
            candidate = os.path.join(directory, f"{stem} ({n}){ext}")
            if not os.path.exists(candidate):
                return candidate
            n += 1

    # Tag

    def tag_and_next(self, tag: str):
        if self._navigating:
            return
        path = self._current_path()
        if not path or not os.path.exists(path):
            return

        directory = os.path.dirname(path)
        ext       = Path(path).suffix
        new_stem = tag
        for key in list(self.toggle_vars.keys()):
            if self.toggle_vars[key].get():
                new_stem += key
        new_path = self._safe_path(directory, new_stem, ext)

        self._reset_toggles()
        self._navigating = True

        def _after_stop():
            try:
                os.rename(path, new_path)
                self.files[self.current_index] = new_path
            except OSError as e:
                self.root.after(0, lambda: messagebox.showerror("Rename error", str(e)))
                self._navigating = False
                return
            self._do_advance()
            self._navigating = False

        self._stop_vlc_async(_after_stop)

    # Delete

    def move_to_deleted(self):
        if self._navigating:
            return
        path = self._current_path()
        if not path or not os.path.exists(path):
            return

        dest_dir = os.path.join(self.folder, _DELETED_DIR)
        os.makedirs(dest_dir, exist_ok=True)
        name = os.path.basename(path)
        dest = self._safe_path(dest_dir, Path(name).stem, Path(name).suffix)

        self._navigating = True

        def _after_stop():
            try:
                shutil.move(path, dest)
            except OSError as e:
                self.root.after(0, lambda: messagebox.showerror("Move error", str(e)))
                self._navigating = False
                return

            self.files.pop(self.current_index)

            if not self.files:
                self._navigating = False
                self.root.after(0, lambda: [
                    messagebox.showinfo("Done!", "No more files in the folder."),
                    self.root.destroy(),
                ])
                return

            # Order correction
            if self._direction == -1:
                self.current_index = max(0, self.current_index - 1)
            else:
                if self.current_index >= len(self.files):
                    self.current_index = len(self.files) - 1

            self.show_current()
            self._navigating = False

        self._stop_vlc_async(_after_stop)

    # After tag

    def _do_advance(self):
        total = len(self.files)
        if total == 0:
            messagebox.showinfo("Done!", "No more files.")
            self.root.destroy()
            return
        self.current_index = (self.current_index + self._direction) % total
        self.show_current()

    # Navigation

    def next_file(self):
        if self._navigating or not self.files:
            return
        self._navigating   = True
        self.current_index = (self.current_index + self._direction) % len(self.files)

        def _after():
            self.show_current()
            self._navigating = False

        self._stop_vlc_async(_after)

    def prev_file(self):
        if self._navigating or not self.files:
            return
        self._navigating   = True
        self.current_index = (self.current_index - self._direction) % len(self.files)

        def _after():
            self.show_current()
            self._navigating = False

        self._stop_vlc_async(_after)
