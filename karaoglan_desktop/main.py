from __future__ import annotations

import ctypes
import datetime as dt
import os
import platform
import queue
import subprocess
import sys
import threading
from pathlib import Path
import tkinter as tk
from tkinter import ttk

from dotenv import load_dotenv
import psutil
import pyttsx3
import sounddevice as sd
import speech_recognition as sr


# Load private settings from the .env file next to this script,
# regardless of the folder from which the app was launched.
ENV_FILE = Path(__file__).resolve().with_name(".env")
load_dotenv(dotenv_path=ENV_FILE, override=True)

# Generic key slot. The provider-specific integration can use this after
# the service/API is identified. Never hard-code secrets in this file.
API_KEY = os.getenv("API_KEY", "").strip()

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
        self.launched_apps: dict[str, list[subprocess.Popen]] = {}
        self.engine = None
        self.tts_queue: queue.Queue[str] = queue.Queue()
        self._build_ui()
        self._init_tts()
        self.root.after(100, self._process_events)
        self.root.after(150, self._process_tts)
        self._log("KARAOĞLAN hazır. Dinlemeyi başlat düğmesine basabilirsiniz.")
        self._log("Özel API anahtarı: " + ("yüklendi" if API_KEY else "tanımlanmadı"))
        if not API_KEY:
            self._log(f"API anahtarı için .env dosyası bekleniyor: {ENV_FILE}")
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
        ttk.Button(buttons, text="GitHub'dan güncelle",
                   command=self.update_from_github).pack(side="left", padx=8)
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

    def _init_tts(self) -> None:
        try:
            # Keep SAPI5/COM speech on Tk's main thread on Windows.
            self.engine = pyttsx3.init()
            self.engine.setProperty("rate", 175)
            voices = self.engine.getProperty("voices")
            turkish_voice = next(
                (voice for voice in voices
                 if "tr" in (voice.id + " " + voice.name).lower()
                 or "turk" in (voice.id + " " + voice.name).lower()),
                None,
            )
            if turkish_voice:
                self.engine.setProperty("voice", turkish_voice.id)
                self._log("Türkçe ses bulundu: " + turkish_voice.name)
            else:
                self._log("Türkçe Windows sesi bulunamadı; varsayılan ses kullanılacak.")
        except Exception as exc:
            self.engine = None
            self._log(f"Ses motoru başlatılamadı: {exc}")

    def _speak(self, text: str) -> None:
        self.events.put(("speak_log", text))
        self.tts_queue.put(text)

    def _process_tts(self) -> None:
        # Speak sequentially on the GUI/main thread to avoid SAPI5's
        # "run loop already started" and COM-thread problems.
        if self.engine is not None and not self.tts_queue.empty():
            try:
                text = self.tts_queue.get_nowait()
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception as exc:
                self._log(f"Sesli yanıt kullanılamadı: {exc}")
        self.root.after(150, self._process_tts)

    def _process_events(self) -> None:
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == "heard":
                    self._log("SİZ: " + value)
                    self.handle_command(value)
                elif kind == "status":
                    self.status.set(value)
                elif kind == "listen_button":
                    self.listen_button.configure(state="normal")
                elif kind == "speak_log":
                    self._log("KARAOĞLAN: " + value)
                else:
                    self._log(value)
        except queue.Empty:
            pass
        self.root.after(100, self._process_events)

    def update_from_github(self) -> None:
        """Pull the latest committed version from the configured GitHub remote."""
        repo_root = Path(__file__).resolve().parent.parent
        if not (repo_root / ".git").exists():
            self._log("Güncelleme yapılamadı: Bu klasör Git deposu değil. GitHub'dan ZIP indirdiyseniz git clone ile kurun.")
            self._speak("Bu kurulum Git deposu değil. Güncelleme yapılamadı.")
            return

        self.status.set("Durum: GitHub güncellemesi denetleniyor")
        self._log("GitHub'dan güncellemeler kontrol ediliyor...")

        def worker() -> None:
            try:
                check = subprocess.run(
                    ["git", "-C", str(repo_root), "pull", "--ff-only"],
                    capture_output=True, text=True, encoding="utf-8",
                    errors="replace", timeout=120, check=False,
                )
                output = (check.stdout or "").strip()
                error = (check.stderr or "").strip()
                if check.returncode == 0:
                    message = output or "GitHub ile eşitlendi. Zaten güncelsiniz."
                    self.events.put(("log", message))
                    # Install dependencies with the exact Python interpreter
                    # running this app (including NumPy for sounddevice).
                    requirements = repo_root / "karaoglan_desktop" / "requirements.txt"
                    install = subprocess.run(
                        [sys.executable, "-m", "pip", "install", "-r", str(requirements)],
                        capture_output=True, text=True, encoding="utf-8",
                        errors="replace", timeout=300, check=False,
                    )
                    if install.returncode == 0:
                        self.events.put(("log", "Python paketleri başarıyla kontrol edildi/güncellendi."))
                        self.events.put(("status", "Durum: Güncelleme tamamlandı"))
                        self.events.put(("log", "Yeni kod geldiyse uygulamayı kapatıp yeniden açın."))
                    else:
                        detail = (install.stderr or install.stdout or "pip bilinmeyen hata verdi").strip()
                        self.events.put(("log", "Paket kurulumu başarısız: " + detail[-1800:]))
                        self.events.put(("status", "Durum: Paket kurulumu başarısız"))
                else:
                    detail = error or output or f"Git hata kodu: {check.returncode}"
                    self.events.put(("log", "GitHub güncellemesi başarısız: " + detail))
                    self.events.put(("status", "Durum: Güncelleme başarısız"))
            except FileNotFoundError:
                self.events.put(("log", "Git bulunamadı. Git for Windows kurulu olmalı ve PATH'e eklenmeli."))
                self.events.put(("status", "Durum: Git bulunamadı"))
            except subprocess.TimeoutExpired:
                self.events.put(("log", "GitHub bağlantısı zaman aşımına uğradı. İnternet bağlantısını kontrol edin."))
                self.events.put(("status", "Durum: Zaman aşımı"))

        threading.Thread(target=worker, daemon=True).start()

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

        # Close only applications that this assistant itself launched.
        close_words = ("kapat", "kapatır mısın", "kapatir misin", "sonlandır")
        if any(word in text for word in close_words):
            matched = next((label for label in APP_ALLOWLIST if label in text), None)
            if matched is None and (
                text.strip() in ("kapat", "kapat lütfen", "kapat lutfen", "uygulamayı kapat", "uygulamayi kapat")
                or any(term in text for term in ("uygulamayı", "uygulamayi", "pencereyi", "açık programı", "acik programi"))
            ):
                # A bare "kapat" closes the most recently launched app.
                matched = next(reversed(self.launched_apps), None) if self.launched_apps else None
            if matched:
                self._close_launched_app(matched)
            else:
                self._speak("Kapatabileceğim, benim açtığım bir uygulama bulamadım. Örneğin Not Defterini kapat diyebilirsiniz.")
            return

        for label, command in APP_ALLOWLIST.items():
            if label in text or (label == "hesap makinesi" and "hesapla" in text):
                try:
                    process = subprocess.Popen(command, shell=False)
                    self.launched_apps.setdefault(label, []).append(process)
                    self._speak(label.title() + " açılıyor.")
                except OSError as exc:
                    self._speak("Uygulama açılamadı: " + str(exc))
                return
        if any(word in text for word in ("yardım", "neler yapabilirsin")):
            self._speak("Not Defteri, Hesap Makinesi, Paint ve Dosya Gezgini açabilirim. Saat ve sistem durumunu söyleyebilirim.")
            return
        self._speak("Bu komutu henüz desteklemiyorum. Yardım diyerek yapabildiklerimi öğrenebilirsiniz.")

    def _close_launched_app(self, label: str) -> None:
        processes = self.launched_apps.get(label, [])
        live_pids: set[int] = set()
        for process in processes:
            if process.poll() is None:
                live_pids.add(process.pid)
                try:
                    parent = psutil.Process(process.pid)
                    live_pids.update(child.pid for child in parent.children(recursive=True))
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass

        if not live_pids:
            self.launched_apps.pop(label, None)
            self._speak(f"Açık {label} penceresi bulamadım. Uygulamayı önce KARAOĞLAN ile açın.")
            return

        # Send a normal Windows close message; do not force-kill apps or lose
        # unsaved user work. The app may ask the user to save before closing.
        WM_CLOSE = 0x0010
        closed_windows = 0
        user32 = ctypes.windll.user32

        @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
        def enum_callback(hwnd, _lparam):
            nonlocal closed_windows
            if user32.IsWindowVisible(hwnd):
                pid = ctypes.c_ulong()
                user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                if pid.value in live_pids:
                    user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
                    closed_windows += 1
            return True

        user32.EnumWindows(enum_callback, 0)
        if closed_windows:
            self._speak(f"{label.title()} penceresine kapatma isteği gönderdim. Kaydedilmemiş dosya varsa kaydetme sorusu çıkabilir.")
        else:
            self._speak(f"{label.title()} işlemi açık ama penceresini bulamadım. Uygulamayı kendiniz kontrol edin.")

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
        if self.engine is not None:
            try:
                self.engine.stop()
            except Exception:
                pass
        self.root.destroy()


def main() -> None:
    root = tk.Tk()
    app = Karaoglan(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()


if __name__ == "__main__":
    main()
