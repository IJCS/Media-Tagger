"""Playback fix"""

import sys
import threading
from pathlib import Path

from .constants import IMAGE_EXTS, VIDEO_EXTS, AUDIO_EXTS, C

try:
    import vlc
    VLC_AVAILABLE = True
except ImportError:
    VLC_AVAILABLE = False

try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


class PlaybackMixin:

    def _init_vlc(self):
        self.vlc_instance = None
        self.vlc_player   = None
        if not VLC_AVAILABLE:
            return
        try:
            args = ["--quiet"]
            if sys.platform != "darwin":
                args.append("--no-xlib")
            self.vlc_instance = vlc.Instance(*args)
            self.vlc_player   = self.vlc_instance.media_player_new()
        except Exception as exc:
            print(f"[VLC] init error: {exc}")


    def _dispatch_media(self, path: str):
        self.seek_bar.set_fraction(0.0)
        if not self.is_muted:
            self._volume = 100
            self.btn_mute.config(text="\U0001f50a")

        ext = Path(path).suffix.lower()
        if ext in IMAGE_EXTS:
            self._mode_image()
            self._load_image(path)
        elif ext in VIDEO_EXTS:
            self._mode_video()
            self.root.after(80, lambda p=path: self._load_video(p))
        elif ext in AUDIO_EXTS:
            self._mode_audio()
            self.root.after(80, lambda p=path: self._load_audio(p))

    def _mode_image(self):
        self.vlc_frame.pack_forget()
        self.canvas.pack(fill="both", expand=True)
        self.btn_play.config(state="disabled", text="▶")
        self.seek_bar.set_enabled(False)
        self._set_play_tip("Play")

    def _mode_video(self):
        self.canvas.pack_forget()
        self.vlc_frame.pack(fill="both", expand=True)
        self.btn_play.config(state="normal", text="⏸")
        self.seek_bar.set_enabled(True)
        self._set_play_tip("Pause")

    def _mode_audio(self):
        self.vlc_frame.pack_forget()
        self.canvas.pack(fill="both", expand=True)
        self.btn_play.config(state="normal", text="⏸")
        self.seek_bar.set_enabled(True)
        self._set_play_tip("Pause")

    def _set_play_tip(self, text: str):
        if hasattr(self, "_play_tip"):
            self._play_tip.set_text(text)


    def _load_image(self, path: str):
        self._stop_gif()
        if not PIL_AVAILABLE:
            self._canvas_msg("Pillow not installed.\npip install Pillow")
            return
        try:
            img = Image.open(path)
            if Path(path).suffix.lower() == ".gif":
                self._start_gif(img)
            else:
                self._render_pil(img)
        except Exception as exc:
            self._canvas_msg(f"Image load error:\n{exc}")

    def _render_pil(self, img):
        self.canvas.update_idletasks()
        cw = max(self.canvas.winfo_width(),  10)
        ch = max(self.canvas.winfo_height(), 10)

        if img.mode in ("RGBA", "LA", "PA"):
            bg = Image.new("RGB", img.size, (0, 0, 0))
            try:
                bg.paste(img.convert("RGBA"), mask=img.split()[-1])
            except Exception:
                bg.paste(img.convert("RGB"))
            img = bg
        elif img.mode == "P":
            img = img.convert("RGB")
        elif img.mode != "RGB":
            img = img.convert("RGB")

        iw, ih = img.size
        scale  = min(cw / iw, ch / ih)
        nw, nh = max(1, int(iw * scale)), max(1, int(ih * scale))
        img    = img.resize((nw, nh), Image.LANCZOS)

        photo = ImageTk.PhotoImage(img)
        self.canvas.delete("all")
        self.canvas.create_image(cw // 2, ch // 2, anchor="center", image=photo)
        self._photo_ref = photo 

    # Gif

    def _start_gif(self, img):
        frames, delays = [], []
        try:
            while True:
                frames.append(img.copy().convert("RGB"))
                delays.append(max(img.info.get("duration", 100), 20))
                img.seek(img.tell() + 1)
        except EOFError:
            pass
        if frames:
            self._gif_frames = frames
            self._gif_delays = delays
            self._gif_idx    = 0
            self._tick_gif()

    def _tick_gif(self):
        if not self._gif_frames:
            return
        self._render_pil(self._gif_frames[self._gif_idx].copy())
        delay         = self._gif_delays[self._gif_idx]
        self._gif_idx = (self._gif_idx + 1) % len(self._gif_frames)
        self._gif_job = self.root.after(delay, self._tick_gif)

    def _stop_gif(self):
        if self._gif_job:
            self.root.after_cancel(self._gif_job)
            self._gif_job = None
        self._gif_frames = []

    def _canvas_msg(self, text: str):
        self.canvas.delete("all")
        cw = max(self.canvas.winfo_width(),  400)
        ch = max(self.canvas.winfo_height(), 300)
        self.canvas.create_text(
            cw // 2, ch // 2, text=text,
            fill=C["muted"], font=("Segoe UI", 14), justify="center",
        )

    # Video

    def _load_video(self, path: str):
        if not VLC_AVAILABLE or not self.vlc_player:
            self._mode_image()
            self._canvas_msg(
                "python-vlc not available.\n"
                "Install VLC and run: pip install python-vlc"
            )
            return
        self.vlc_frame.update_idletasks()
        wid = self.vlc_frame.winfo_id()
        try:
            media = self.vlc_instance.media_new(path)
            self.vlc_player.set_media(media)
            if sys.platform == "win32":
                self.vlc_player.set_hwnd(wid)
            elif sys.platform == "darwin":
                self.vlc_player.set_nsobject(wid)
            else:
                self.vlc_player.set_xwindow(wid)
            self.vlc_player.play()
            target = 0 if self.is_muted else self._volume
            self.root.after(150, lambda: self._set_vlc_volume(target))
            self.btn_play.config(text="⏸")
            self._set_play_tip("Pause")
            self.root.after(350, self._kick_progress)
        except Exception as exc:
            self._mode_image()
            self._canvas_msg(f"VLC error:\n{exc}")

    # Audio

    def _load_audio(self, path: str):
        if not VLC_AVAILABLE or not self.vlc_player:
            self._canvas_msg(
                "python-vlc not available.\n"
                "Install VLC and run: pip install python-vlc"
            )
            return
        self._draw_audio_placeholder(path)
        try:
            media = self.vlc_instance.media_new(path)
            self.vlc_player.set_media(media)
            self.vlc_player.play()
            target = 0 if self.is_muted else self._volume
            self.root.after(150, lambda: self._set_vlc_volume(target))
            self.btn_play.config(text="⏸")
            self._set_play_tip("Pause")
            self.root.after(350, self._kick_progress)
        except Exception as exc:
            self._canvas_msg(f"VLC error:\n{exc}")

    def _draw_audio_placeholder(self, path: str):
        self.canvas.update_idletasks()
        cw = max(self.canvas.winfo_width(),  400)
        ch = max(self.canvas.winfo_height(), 300)
        self.canvas.delete("all")
        cx, cy = cw // 2, ch // 2
        self.canvas.create_text(cx, cy - 48, text="♬",
                                 fill=C["blue"], font=("Segoe UI", 80))
        self.canvas.create_text(cx, cy + 46, text=Path(path).name,
                                 fill=C["subtext"], font=("Segoe UI", 12),
                                 justify="center", width=cw - 60)

    # Volume

    def _set_vlc_volume(self, vol: int):
        if VLC_AVAILABLE and self.vlc_player:
            try:
                self.vlc_player.audio_set_volume(int(vol))
            except Exception:
                pass

    def toggle_mute(self):
        if self.is_muted:
            self._apply_volume(self._volume if self._volume > 0 else 100)
        else:
            self.is_muted = True
            self._set_vlc_volume(0)
            self.btn_mute.config(text="\U0001f507")

    def _apply_volume(self, vol: int):
        vol = max(0, min(200, int(vol)))
        self._volume = vol
        if hasattr(self, "_vol_label"):
            try:
                self._vol_label.config(text=f"{vol}%")
            except Exception:
                pass
        if hasattr(self, "_vol_slider"):
            try:
                self._vol_slider.set_volume(vol)
            except Exception:
                pass
        self._set_vlc_volume(vol)
        if vol == 0:
            self.btn_mute.config(text="\U0001f507")
            self.is_muted = True
        else:
            self.btn_mute.config(text="\U0001f50a")
            self.is_muted = False

    def _kick_progress(self):
        if self._progress_job:
            self.root.after_cancel(self._progress_job)
            self._progress_job = None
        self._tick_progress()

    def _tick_progress(self):
        if not VLC_AVAILABLE or not self.vlc_player:
            return
        try:
            state = self.vlc_player.get_state()
            if state == vlc.State.Playing:
                pos = self.vlc_player.get_position()
                if pos >= 0 and not self.seek_bar.is_dragging():
                    self.seek_bar.set_fraction(pos)
                self._update_counter()
                self._progress_job = self.root.after(250, self._tick_progress)
            elif state == vlc.State.Paused:
                pos = self.vlc_player.get_position()
                if pos >= 0 and not self.seek_bar.is_dragging():
                    self.seek_bar.set_fraction(pos)
                self._update_counter()
                self._progress_job = self.root.after(500, self._tick_progress)
            elif state in (vlc.State.Buffering, vlc.State.Opening, vlc.State.Stopped):
                self._progress_job = self.root.after(200, self._tick_progress)
            elif state == vlc.State.Ended:
                self.seek_bar.set_fraction(1.0)
                self.btn_play.config(text="▶")
                self._set_play_tip("Play")
        except Exception:
            pass

    # Seek

    def on_seek(self, fraction: float):
        if not VLC_AVAILABLE or not self.vlc_player:
            return
        try:
            state = self.vlc_player.get_state()
            if state in (vlc.State.Ended, vlc.State.Stopped):
                self._restart_at(fraction)
            else:
                self.vlc_player.set_position(float(fraction))
        except Exception:
            pass

    def _restart_at(self, fraction: float):
        try:
            path = self._current_path()
            if not path:
                return
            media = self.vlc_instance.media_new(path)
            self.vlc_player.set_media(media)
            self.vlc_player.play()
            target = 0 if self.is_muted else self._volume
            self.root.after(150, lambda: self._set_vlc_volume(target))
            self.btn_play.config(text="⏸")
            self._set_play_tip("Pause")
            if fraction > 0.01:
                self.root.after(300, lambda f=fraction: (
                    self.vlc_player.set_position(f)
                    if VLC_AVAILABLE and self.vlc_player else None
                ))
            self.root.after(400, self._kick_progress)
        except Exception as exc:
            print(f"[VLC] restart error: {exc}")

    # Remaining time

    def _get_remaining_seconds(self):
        if not VLC_AVAILABLE or not self.vlc_player:
            return None
        try:
            length_ms = self.vlc_player.get_length()
            time_ms   = self.vlc_player.get_time()
            if length_ms <= 0:
                return None
            return max(0.0, (length_ms - time_ms) / 1000.0)
        except Exception:
            return None

    # Play / Pause

    def toggle_play_pause(self):
        path = self._current_path()
        if not path:
            return
        ext = Path(path).suffix.lower()
        if ext not in VIDEO_EXTS and ext not in AUDIO_EXTS:
            return
        if not VLC_AVAILABLE or not self.vlc_player:
            return
        try:
            state = self.vlc_player.get_state()
            if state in (vlc.State.Ended, vlc.State.Stopped):
                self._restart_at(0.0)
                return
            if self.vlc_player.is_playing():
                self.vlc_player.pause()
                self.btn_play.config(text="▶")
                self._set_play_tip("Play")
            else:
                self.vlc_player.play()
                self.btn_play.config(text="⏸")
                self._set_play_tip("Pause")
            self._kick_progress()
        except Exception:
            pass


    def _stop_vlc_async(self, callback):
        self._stop_gif()
        if self._progress_job:
            self.root.after_cancel(self._progress_job)
            self._progress_job = None
        try:
            self.btn_play.config(text="▶")
            self.seek_bar.set_fraction(0.0)
        except Exception:
            pass

        player = self.vlc_player

        def _worker():
            if VLC_AVAILABLE and player:
                try:
                    player.stop()
                except Exception:
                    pass
            try:
                self.root.after(0, callback)
            except Exception:
                pass

        if VLC_AVAILABLE and player:
            threading.Thread(target=_worker, daemon=True).start()
        else:
            self.root.after(0, callback)

    def _stop_vlc_sync(self):
        self._stop_gif()
        if self._progress_job:
            self.root.after_cancel(self._progress_job)
            self._progress_job = None
        if VLC_AVAILABLE and self.vlc_player:
            try:
                self.vlc_player.stop()
            except Exception:
                pass
