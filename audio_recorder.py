from io import BytesIO

import numpy as np
import sounddevice as sd
from scipy.io.wavfile import write as wav_write


class AudioRecorder:
    def __init__(self, sample_rate: int = 16000, channels: int = 1) -> None:
        self.sample_rate = sample_rate
        self.channels = channels

    def record_wav_bytes(self, duration_sec: float) -> bytes:
        frames = int(self.sample_rate * max(0.2, duration_sec))
        audio = sd.rec(
            frames,
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype=np.int16,
        )
        sd.wait()

        stream = BytesIO()
        wav_write(stream, self.sample_rate, audio)
        return stream.getvalue()
