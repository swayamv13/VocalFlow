import threading
import time
import tkinter as tk
from tkinter import ttk

from audio_recorder import AudioRecorder
from config import (
    CHANNELS,
    DEEPGRAM_API_KEY,
    GROK_API_KEY,
    GROK_BASE_URL,
    GROK_MODEL,
    SAMPLE_RATE,
)
from deepgram_service import DeepgramService
from grok_service import GrokService


class VocalFlowWindowsApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("VocalFlow (Windows Clone)")
        self.root.geometry("760x520")

        self.deepgram = DeepgramService(DEEPGRAM_API_KEY)
        self.grok = GrokService(GROK_API_KEY, GROK_BASE_URL, GROK_MODEL)
        self.recorder = AudioRecorder(SAMPLE_RATE, CHANNELS)

        self.recording = False
        self.start_time = 0.0

        self.status_var = tk.StringVar(value="Ready")
        self.deepgram_balance_var = tk.StringVar(value="Loading...")
        self.grok_balance_var = tk.StringVar(value="Loading...")
        self.use_grok_var = tk.BooleanVar(value=True)
        self.duration_var = tk.DoubleVar(value=6.0)

        self._build_ui()
        self._refresh_balances_async()

    def _build_ui(self) -> None:
        main = ttk.Frame(self.root, padding=16)
        main.pack(fill=tk.BOTH, expand=True)

        title = ttk.Label(
            main,
            text="VocalFlow for Windows",
            font=("Segoe UI", 18, "bold"),
        )
        title.pack(anchor=tk.W)

        balances = ttk.LabelFrame(main, text="Account Balances", padding=12)
        balances.pack(fill=tk.X, pady=(14, 10))

        ttk.Label(balances, text="Deepgram:").grid(row=0, column=0, sticky=tk.W, padx=(0, 8))
        ttk.Label(balances, textvariable=self.deepgram_balance_var).grid(row=0, column=1, sticky=tk.W)
        ttk.Label(balances, text="Grok:").grid(row=1, column=0, sticky=tk.W, padx=(0, 8), pady=(8, 0))
        ttk.Label(balances, textvariable=self.grok_balance_var).grid(
            row=1, column=1, sticky=tk.W, pady=(8, 0)
        )
        ttk.Button(balances, text="Refresh Balances", command=self._refresh_balances_async).grid(
            row=0, column=2, rowspan=2, padx=(16, 0)
        )

        controls = ttk.LabelFrame(main, text="Record & Transcribe", padding=12)
        controls.pack(fill=tk.X, pady=10)

        ttk.Label(controls, text="Recording duration (sec):").grid(row=0, column=0, sticky=tk.W)
        duration = ttk.Scale(
            controls,
            from_=2,
            to=30,
            orient=tk.HORIZONTAL,
            variable=self.duration_var,
        )
        duration.grid(row=0, column=1, sticky=tk.EW, padx=10)
        controls.columnconfigure(1, weight=1)
        self.duration_label = ttk.Label(controls, text="6.0")
        self.duration_label.grid(row=0, column=2, sticky=tk.W)
        duration.configure(command=self._on_duration_change)

        self.grok_checkbox = ttk.Checkbutton(
            controls,
            text="Post-process using Grok",
            variable=self.use_grok_var,
        )
        self.grok_checkbox.grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(10, 0))

        self.record_btn = ttk.Button(
            controls,
            text="Start Recording",
            command=self._toggle_record,
        )
        self.record_btn.grid(row=1, column=2, sticky=tk.E, pady=(10, 0))

        out = ttk.LabelFrame(main, text="Transcript", padding=12)
        out.pack(fill=tk.BOTH, expand=True, pady=10)

        self.output = tk.Text(out, wrap=tk.WORD, font=("Segoe UI", 11), height=10)
        self.output.pack(fill=tk.BOTH, expand=True)

        status = ttk.Label(main, textvariable=self.status_var)
        status.pack(anchor=tk.W, pady=(6, 0))

    def _on_duration_change(self, _value: str) -> None:
        self.duration_label.config(text=f"{self.duration_var.get():.1f}")

    def _refresh_balances_async(self) -> None:
        def worker() -> None:
            self.status_var.set("Fetching balances...")
            dg_balance = self.deepgram.fetch_balance()
            g_balance = self.grok.fetch_balance()
            self.deepgram_balance_var.set(dg_balance)
            self.grok_balance_var.set(g_balance)
            grok_available = g_balance.startswith("Available") or g_balance.startswith("Connected")
            if GROK_API_KEY.strip() and grok_available:
                self.grok_checkbox.config(state=tk.NORMAL)
            else:
                self.use_grok_var.set(False)
                self.grok_checkbox.config(state=tk.DISABLED)
            self.status_var.set("Ready")

        threading.Thread(target=worker, daemon=True).start()

    def _toggle_record(self) -> None:
        if self.recording:
            return

        self.recording = True
        self.record_btn.config(state=tk.DISABLED, text="Recording...")
        self.status_var.set("Recording audio...")
        self.start_time = time.time()

        duration = round(self.duration_var.get(), 1)

        def worker() -> None:
            wav_bytes = self.recorder.record_wav_bytes(duration)
            self.status_var.set("Transcribing with Deepgram...")
            transcript = self.deepgram.transcribe_wav(wav_bytes)

            if self.use_grok_var.get() and GROK_API_KEY.strip():
                self.status_var.set("Improving text with Grok...")
                transcript = self.grok.improve_text(transcript)

            self.output.delete("1.0", tk.END)
            self.output.insert(tk.END, transcript)

            elapsed = time.time() - self.start_time
            self.status_var.set(f"Done in {elapsed:.1f}s")
            self.record_btn.config(state=tk.NORMAL, text="Start Recording")
            self.recording = False

        threading.Thread(target=worker, daemon=True).start()


def main() -> None:
    root = tk.Tk()
    app = VocalFlowWindowsApp(root)
    _ = app
    root.mainloop()


if __name__ == "__main__":
    main()
