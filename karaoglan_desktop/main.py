from __future__ import annotations

import datetime as dt
import platform
import queue
import subprocess
import threading
import tkinter as tk
from tkinter import ttk

import psutil
import pyttsx3
import sounddevice as sd
import speech_recognition as sr


APP_ALLOWLIST = {
    "not defteri": ["notepad.exe"],
    "hesap makinesi": ["calc.exe"],
    "paint": ["mspaint.exe"],
    "dosya gezgini": ["explorer.exe"],
}
SAMPLE_RATE = 16000


class Karaoglan:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("KARAOĞLAN — Türkçe Sesli Asistan")
        self.root.geometry("720x520")
        self.root.minsize(600, 440)
        self.events: queue.Queue[tuple[str, str]] = queue.Queue()
        self.listening = False
        self.stop_event = threading.Event()
        self.recognizer = sr.Recognizer()
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", 175)
        self._build_ui()
        self.root.after(100, self._process_events)
        self._log("KARAOĞLAN hazır. Dinlemeyi başlat düğmesine basabilirsiniz.")
        self._speak("Merhaba. Ben Karaoğlan. Size nasıl yardımcı olabilirim?")

    def _build_ui(self) -> None:
        frame = ttk.Frame(self.root, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="KARAOĞLAN", font=("Segoe UI", 23, "bold")).pack(anchor="w")
        ttk.Label(frame, text="Türkçe konuşan Windows masaüstü asistanı",
                  font=("Segoe UI", 10)).pack(anchor="w", pady=(0, 14))
        buttons = ttk.Frame(frame)
        buttons.pack(fill="x", pady=(0, 12))
        self.listen_button = ttk.Button(buttons, text="🎙 Dinlemeyi başlat",
                                        command=self.start_listening)
        self.listen_button.pack(side="left")
        ttk.Button(buttons, text="Dinlemeyi durdur",
                   command=self.stop_listening).pack(side="left", padx=8)
        ttk.Button(buttons, text="Sistem durumunu göster",
                   command=lambda: self.handle_command("sistem durumunu göster")).pack(side="left")
        self.status = tk.StringVar(value="Durum: Hazır")
        ttk.Label(frame, textvariable=self.status).pack(anchor="w", pady=(0, 8))
        self.output = tk.Text(frame, wrap="word", height=18, state="disabled",
                              font=("Consolas", 10))
        self.output.pack(fill="both", expand=True)
        ttk.Label(frame, text="Örnek: “Not Defteri aç”, “Saat kaç”, “Sistem durumunu göster”",
                  foreground="#555").pack(anchor="w", pady=(10, 0))

    def _log(self, text: str) -> None:
        self.output.configure(state="normal")
        self.output.insert("end", text + "\n")
        self.output.see("end")
        self.output.configure(state="disabled")

    def _speak(self, text: str) -> None:
        self._log("KARAOĞLAN: " + text)
        def worker() -> None:
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception as exc:
                self.events.put(("log", f"Sesli yanıt kullanılamadı: {exc}"))
        threading.Thread(target=worker, daemon=True).start()

    def _process_events(self) -> None:
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == "heard":
                    self._log("SİZ: " + value)
                    self.handle_command(value)
                elif kind == "status":
                    self.status.set(value)
                else:
                    self._log(value)
        except queue.Empty:
            pass
        self.root.after(100, self._process_events)

    def start_listening(self) -> None:
        if self.listening:
            return
        self.listening = True
        self.stop_event.clear()
        self.listen_button.configure(state="disabled")
        self.status.set("Durum: Mikrofon dinleniyor")
        threading.Thread(target=self._listen_loop, daemon=True).start()

    def stop_listening(self) -> None:
        self.listening = False
        self.stop_event.set()
        self.status.set("Durum: Dinleme durduruldu")
        self.listen_button.configure(state="normal")

    def _listen_loop(self) -> None:
        try:
            self.events.put(("log", "Mikrofon hazır; konuşabilirsiniz."))
            while not self.stop_event.is_set():
                # PyAudio bağımlılığını kullanmadan mikrofondan kısa ses parçaları al.
                recording = sd.rec(
                    int(4 * SAMPLE_RATE),
                    samplerate=SAMPLE_RATE,
                    channels=1,
                    dtype="int16",
                    blocking=True,
                )
                if self.stop_event.is_set():
                    break
                audio = sr.AudioData(recording.tobytes(), SAMPLE_RATE, 2)
                try:
                    text = self.recognizer.recognize_google(audio, language="tr-TR")
                    self.events.put(("heard", text.lower()))
                except sr.UnknownValueError:
                    continue
                except sr.RequestError as exc:
                    self.events.put(("log", f"Ses tanıma servisine ulaşılamadı: {exc}"))
                    break
        except Exception as exc:
            self.events.put(("log", f"Mikrofon kullanılamadı: {exc}"))
            self.events.put(("log", "Windows mikrofon iznini ve doğru giriş aygıtını kontrol edin."))
        finally:
            self.listening = False
            self.events.put(("status", "Durum: Hazır"))
            self.events.put(("listen_button", "enable"))

    def handle_command(self, raw: str) -> None:
        text = raw.lower().strip()
        if any(word in text for word in ("dinlemeyi durdur", "sus", "bekle")):
            self.stop_listening()
            self._speak("Dinlemeyi durdurdum.")
            return
        if "saat" in text or "tarih" in text:
            self._speak(dt.datetime.now().strftime("Saat %H:%M. Tarih %d.%m.%Y."))
            return
        if "sistem durum" in text or "bilgisayar durumu" in text:
            self._system_status()
            return
        for label, command in APP_ALLOWLIST.items():
            if label in text or (label == "hesap makinesi" and "hesapla" in text):
                try:
                    subprocess.Popen(command, shell=False)
                    self._speak(label.title() + " açılıyor.")
                except OSError as exc:
                    self._speak("Uygulama açılamadı: " + str(exc))
                return
        if any(word in text for word in ("yardım", "neler yapabilirsin")):
            self._speak("Not Defteri, Hesap Makinesi, Paint ve Dosya Gezgini açabilirim. Saat ve sistem durumunu söyleyebilirim.")
            return
        self._speak("Bu komutu henüz desteklemiyorum. Yardım diyerek yapabildiklerimi öğrenebilirsiniz.")

    def _system_status(self) -> None:
        ram = psutil.virtual_memory()
        disk = psutil.disk_usage("C:\\")
        cpu = psutil.cpu_percent(interval=0.4)
        self._log(
            f"Sistem: {platform.system()} {platform.release()} | "
            f"İşlemci: %{cpu:.0f} | RAM: %{ram.percent:.0f} | C diski: %{disk.percent:.0f}"
        )
        self._speak(
            f"İşlemci kullanımı yüzde {cpu:.0f}. RAM kullanımı yüzde {ram.percent:.0f}. "
            f"C diski doluluk oranı yüzde {disk.percent:.0f}."
        )

    def close(self) -> None:
        self.stop_event.set()
        self.root.destroy()


def main() -> None:
    root = tk.Tk()
    app = Karaoglan(root)

    def process_events_with_button() -> None:
        try:
            while True:
                kind, value = app.events.get_nowait()
                if kind == "heard":
                    app._log("SİZ: " + value)
                    app.handle_command(value)
                elif kind == "status":
                    app.status.set(value)
                elif kind == "listen_button":
                    app.listen_button.configure(state="normal")
                else:
                    app._log(value)
        except queue.Empty:
            pass
        if root.winfo_exists():
            root.after(100, process_events_with_button)

    # Replace the initial event pump with one that also handles microphone state.
    root.after_cancel
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.after(100, process_events_with_button)
    root.mainloop()


if __name__ == "__main__":
    main()
