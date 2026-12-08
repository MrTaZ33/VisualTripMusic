"""Aperçu temps réel : fenêtre + son. L'horloge est la position de lecture audio, pas celle de la fenêtre."""
import moderngl_window as mglw
import numpy as np
import sounddevice as sd
import soundfile as sf

from vtm.renderer import Renderer


class Player(mglw.WindowConfig):
    gl_version = (3, 3)
    title = "VisualTripMusic"
    vsync = True
    resizable = True
    # Renseignés par __main__ avant le lancement
    audio_path = analysis = plan = None
    render_size = (1280, 720)
    safe = False

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.renderer = Renderer(self.ctx, self.analysis, self.plan, self.render_size, self.safe)
        self.audio, self.sr = sf.read(self.audio_path, dtype="float32", always_2d=True)
        self.pos, self.paused = 0, False
        self.stream = sd.OutputStream(samplerate=self.sr, channels=self.audio.shape[1], dtype="float32",
                                      callback=self._callback)
        self.stream.start()

    def _callback(self, out, frames, _time, _status):
        if self.paused:
            out.fill(0)
            return
        chunk = self.audio[self.pos:self.pos + frames]
        out[:len(chunk)] = chunk
        out[len(chunk):] = 0
        self.pos += frames

    def clock(self):
        # Ce qu'on entend a été envoyé il y a `latency` secondes
        return max(0.0, self.pos / self.sr - (0 if self.paused else self.stream.latency))

    def on_render(self, time, frame_time):
        if self.pos >= len(self.audio):
            self.wnd.close()
            return
        self.renderer.render(self.clock(), self.ctx.screen, (0, 0, *self.wnd.buffer_size))

    def on_key_event(self, key, action, modifiers):
        keys = self.wnd.keys
        if action != keys.ACTION_PRESS:
            return
        if key == keys.SPACE:
            self.paused = not self.paused
        elif key in (keys.LEFT, keys.RIGHT):
            step = 10 * self.sr * (1 if key == keys.RIGHT else -1)
            self.pos = int(np.clip(self.pos + step, 0, len(self.audio) - 1))

    def on_close(self):
        self.stream.stop()
        self.stream.close()
