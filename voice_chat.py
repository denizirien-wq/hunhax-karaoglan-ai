"""Gemini Live gerçek zamanlı sesli sohbet modülü."""
import os
import asyncio
import threading
import queue
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

try:
    import sounddevice as sd
    import numpy as np
    from google import genai
    from google.genai import types
except Exception:
    sd = np = genai = types = None

BG = "#0d151d"
PANEL = "#192936"
CYAN = "#00d9f5"
TEXT = "#eaf2f7"
MUTED = "#91a6b5"
GREEN = "#00e69a"
YELLOW = "#ffc857"
RED = "#ff657a"
MODEL_DEFAULT = "gemini-3.1-flash-live-preview"


class ReconnectRequested(Exception):
    """Gemini Live sunucusu GoAway gönderdi; mevcut oturum yenilenmeli."""


class GeminiVoiceChat:
    def __init__(self, parent):
        self.win = tk.Toplevel(parent)
        self.win.title("HUNHAX KARAOĞLAN — Sesli Asistan")
        self.win.geometry("720x620")
        self.win.configure(bg=BG)
        self.win.protocol("WM_DELETE_WINDOW", self.close)
        self.api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        self.model = os.getenv("GEMINI_LIVE_MODEL", MODEL_DEFAULT)
        self.stop_event = threading.Event()
        self.ui_queue = queue.Queue()
        self.thread = None
        self.loop = None
        self.input_device = None
        self.input_devices = {}
        from core.plugin_manager import PluginManager
        self.plugin_manager = PluginManager()
        self.plugins = self.plugin_manager.discover()
        from voice_commands import VoiceCommandExecutor
        self.command_executor = VoiceCommandExecutor(
            gaming=self.plugin_manager.get("gaming"),
            battery=self.plugin_manager.get("battery"),
            network=self.plugin_manager.get("network"),
            on_result=lambda message: self._ui("command_result", message)
        )
        self._last_command_text = ""
        self._last_command_time = 0.0
        from core.memory import MemoryStore
        self.memory = MemoryStore()
        self.avatar_photo = None
        self._build()
        self.win.after(100, self._poll_ui)

    def _build(self):
        tk.Label(self.win, text="HUNHAX KARAOĞLAN", bg=BG, fg=CYAN,
                 font=("Segoe UI", 23, "bold")).pack(pady=(14, 2))
        tk.Label(self.win, text="Boa Hancock karakter arayüzü • Türkçe sesli asistan",
                 bg=BG, fg=MUTED, font=("Segoe UI", 10)).pack(pady=(0, 8))
        hero = tk.Frame(self.win, bg=BG)
        hero.pack(fill="x", padx=18, pady=(2, 4))
        self.avatar_label = tk.Label(
            hero, text="BOA HANCOCK\n\nKarakter görseli bekleniyor\nassets/boa_hancock.png",
            bg=PANEL, fg=CYAN, font=("Segoe UI", 11, "bold"),
            justify="center", width=27, height=12
        )
        self.avatar_label.pack(side="left", padx=(0, 16), pady=4)
        bio = tk.Frame(hero, bg=BG)
        bio.pack(side="left", fill="both", expand=True)
        tk.Label(bio, text="BOA HANCOCK", bg=BG, fg=CYAN,
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(12, 5))
        tk.Label(bio, text="KARAOĞLAN'ın yeni masaüstü karakteri",
                 bg=BG, fg=TEXT, font=("Segoe UI", 10)).pack(anchor="w")
        tk.Label(bio, text="• Eski karakter alanı yerine yeni portre\n• Konuşma durumu göstergesi\n• Yerel hafıza ve Gemini Live korunur",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9), justify="left").pack(anchor="w", pady=10)
        self._load_boa_portrait()
        self.status = tk.Label(self.win, text="Bağlantı bekleniyor", bg=BG,
                               fg=MUTED, font=("Segoe UI", 10, "bold"))
        self.status.pack(pady=4)
        mic_row = tk.Frame(self.win, bg=BG)
        mic_row.pack(fill="x", padx=22, pady=(4, 2))
        tk.Label(mic_row, text="Mikrofon:", bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="left")
        self.mic_var = tk.StringVar(value="Varsayılan mikrofon")
        self.mic_menu = tk.OptionMenu(mic_row, self.mic_var, "Varsayılan mikrofon")
        self.mic_menu.config(bg=PANEL, fg=TEXT, activebackground=PANEL,
                             activeforeground=TEXT, relief="flat", highlightthickness=0)
        self.mic_menu.pack(side="left", padx=8)
        self._refresh_microphones()
        controls = tk.Frame(self.win, bg=BG)
        controls.pack(pady=12)
        self.start_btn = tk.Button(
            controls, text="● SESLİ SOHBETİ BAŞLAT", command=self.start,
            bg=GREEN, fg="#07131b", relief="flat", padx=18, pady=11,
            font=("Segoe UI", 10, "bold"))
        self.start_btn.pack(side="left", padx=6)
        self.stop_btn = tk.Button(
            controls, text="■ DURDUR", command=self.stop,
            bg="#813b4b", fg="white", relief="flat", padx=18, pady=11,
            font=("Segoe UI", 10, "bold"), state="disabled")
        self.stop_btn.pack(side="left", padx=6)
        self.memory_btn = tk.Button(
            controls, text="🧠 HAFIZA", command=self.show_memory,
            bg=PANEL, fg=CYAN, relief="flat", padx=16, pady=11,
            font=("Segoe UI", 10, "bold"))
        self.memory_btn.pack(side="left", padx=6)
        self.transcript = tk.Text(
            self.win, bg=PANEL, fg=TEXT, insertbackground=TEXT,
            font=("Segoe UI", 10), wrap="word", relief="flat",
            padx=14, pady=14)
        self.transcript.pack(fill="both", expand=True, padx=18, pady=14)
        self._write(
            "Mikrofon listesinden doğru cihazı seçip Başlat düğmesine bas. "
            "Karaoğlan Türkçe konuşmanı dinler ve izinli PC komutlarını uygular.\nÖrnek: Hesap makinesini aç, filmi durdur, sesi kıs, oyun modunu aç.\n\n"
            "Güvenlik: Riskli işlemler için açık onay gerekir."
        )
    def _load_boa_portrait(self):
        """Load Boa Hancock portrait from assets/boa_hancock.png."""
        portrait = Path(__file__).resolve().parent / "assets" / "boa_hancock.png"
        if not portrait.is_file():
            return
        try:
            try:
                from PIL import Image, ImageTk
                image = Image.open(portrait).convert("RGBA")
                image.thumbnail((220, 280))
                self.avatar_photo = ImageTk.PhotoImage(image)
            except ImportError:
                self.avatar_photo = tk.PhotoImage(file=str(portrait))
                factor = max(1, (self.avatar_photo.width() + 219) // 220,
                             (self.avatar_photo.height() + 279) // 280)
                if factor > 1:
                    self.avatar_photo = self.avatar_photo.subsample(factor, factor)
            self.avatar_label.configure(image=self.avatar_photo, text="", width=0, height=0)
        except Exception as exc:
            self.avatar_label.configure(
                text="BOA HANCOCK\n\nGörsel yüklenemedi:\n" + str(exc)[:120],
                image=""
            )

    def show_memory(self):
        """Yerel hafızayı görüntüle veya kullanıcı isteğiyle temizle."""
        win = tk.Toplevel(self.win)
        win.title("KARAOĞLAN — Yerel Hafıza")
        win.geometry("650x500")
        win.configure(bg=BG)
        tk.Label(
            win, text="YEREL KONUŞMA HAFIZASI", bg=BG, fg=CYAN,
            font=("Segoe UI", 16, "bold")
        ).pack(pady=(18, 4))
        tk.Label(
            win, text=f"{self.memory.count()} kayıt • Bu bilgisayarda SQLite ile saklanır",
            bg=BG, fg=MUTED, font=("Segoe UI", 9)
        ).pack(pady=(0, 12))
        box = tk.Text(win, bg=PANEL, fg=TEXT, insertbackground=TEXT,
                      font=("Segoe UI", 9), wrap="word", relief="flat",
                      padx=12, pady=12)
        box.pack(fill="both", expand=True, padx=16, pady=8)
        facts = self.memory.facts(50)
        if facts:
            box.insert("end", "HATIRLANAN BİLGİLER\n" + "—" * 28 + "\n")
            for (fact,) in reversed(facts):
                box.insert("end", "• " + fact + "\n")
            box.insert("end", "\nSON KONUŞMALAR\n" + "—" * 28 + "\n")
        for role, content in self.memory.recent(30):
            label = "SEN" if role == "user" else "KARAOĞLAN"
            box.insert("end", f"{label}: {content}\n\n")
        box.config(state="disabled")
        row = tk.Frame(win, bg=BG)
        row.pack(fill="x", padx=16, pady=12)

        def clear_memory():
            if messagebox.askyesno(
                "Hafızayı temizle",
                "Kaydedilmiş konuşmalar ve hatırlanan bilgiler bu bilgisayardan silinsin mi?",
                parent=win
            ):
                self.memory.clear()
                win.destroy()
                self._write("[Yerel hafıza temizlendi.]")

        tk.Button(row, text="HAFIZAYI TEMİZLE", command=clear_memory,
                  bg="#813b4b", fg="white", relief="flat",
                  padx=14, pady=9).pack(side="left")
        tk.Button(row, text="KAPAT", command=win.destroy,
                  bg=PANEL_ALT, fg=TEXT, relief="flat",
                  padx=14, pady=9).pack(side="right")

    def _execute_voice_command(self, transcript):
        import time
        normalized = " ".join((transcript or "").lower().split())
        if not normalized:
            return
        # Avoid executing the same finalized transcription twice.
        now = time.monotonic()
        if normalized == self._last_command_text and now - self._last_command_time < 5:
            return
        self._last_command_text = normalized
        self._last_command_time = now
        self._write("KOMUT: " + transcript)
        self.memory.add("user", transcript)

        # Explicit voice commands manage durable facts locally, without sending
        # the requested memory mutation to the AI provider.
        remember_prefixes = ("bunu hatırla", "şunu hatırla", "hatırla")
        forget_prefixes = ("bunu unut", "şunu unut", "unut")
        for prefix in remember_prefixes:
            if normalized == prefix or normalized.startswith(prefix + " ") or normalized.startswith(prefix + ":"):
                fact = transcript[len(prefix):].lstrip(" :,-")
                if not fact:
                    self._write("KARAOĞLAN: Hatırlamamı istediğin bilgiyi de söyle. Örnek: Bunu hatırla: Ben Python öğreniyorum.")
                elif self.memory.save_fact(fact):
                    self._write("KARAOĞLAN: Tamam, bunu yerel hafızama kaydettim: " + fact)
                else:
                    self._write("KARAOĞLAN: Bu bilgi zaten hafızamda kayıtlı.")
                return
        for prefix in forget_prefixes:
            if normalized == prefix or normalized.startswith(prefix + " ") or normalized.startswith(prefix + ":"):
                phrase = transcript[len(prefix):].lstrip(" :,-")
                if not phrase:
                    self._write("KARAOĞLAN: Unutmamı istediğin bilgiyi belirt. Örnek: Bunu unut: Python öğreniyorum.")
                else:
                    deleted = self.memory.forget_fact(phrase)
                    if deleted:
                        self._write(f"KARAOĞLAN: Tamam, eşleşen {deleted} hafıza kaydını sildim.")
                    else:
                        self._write("KARAOĞLAN: Bu ifadeyle eşleşen kayıt bulamadım.")
                return

        try:
            self.command_executor.handle(transcript)
        except Exception as exc:
            self._write("KARAOĞLAN: Komut çalıştırılamadı: " + str(exc))

    def _refresh_microphones(self):
        if sd is None:
            return
        try:
            devices = sd.query_devices()
            options = {"Varsayılan mikrofon": None}
            for index, device in enumerate(devices):
                if int(device.get("max_input_channels", 0)) > 0:
                    options[f"{index}: {device.get('name', 'Mikrofon')}"] = index
            self.input_devices = options
            menu = self.mic_menu["menu"]
            menu.delete(0, "end")
            for label in options:
                menu.add_command(label=label, command=lambda value=label: self.mic_var.set(value))
            default_label = "Varsayılan mikrofon"
            try:
                default_input = sd.default.device[0]
                for label, index in options.items():
                    if index == default_input:
                        default_label = label
                        break
            except Exception:
                pass
            self.mic_var.set(default_label)
            self.input_device = options.get(default_label)
        except Exception as exc:
            self._ui("text", f"[Mikrofon listesi okunamadı: {exc}]")

    def _selected_microphone(self):
        return self.input_devices.get(self.mic_var.get())

    def _write(self, text):
        self.transcript.insert("end", text + "\n")
        self.transcript.see("end")

    def _ui(self, kind, value):
        self.ui_queue.put((kind, value))

    def _poll_ui(self):
        try:
            while True:
                kind, value = self.ui_queue.get_nowait()
                if kind == "status":
                    self.status.config(text=value[0], fg=value[1])
                elif kind == "text":
                    self._write(value)
                elif kind == "voice_command":
                    self._execute_voice_command(value)
                elif kind == "command_result":
                    self._write("KARAOĞLAN: " + value)
                elif kind == "error":
                    self._write("HATA: " + value)
                    self.status.config(text="Bağlantı hatası", fg=RED)
                    self.start_btn.config(state="normal")
                    self.stop_btn.config(state="disabled")
                elif kind == "finished":
                    self.start_btn.config(state="normal")
                    self.stop_btn.config(state="disabled")
                    self.status.config(text="Sesli sohbet kapalı", fg=MUTED)
        except queue.Empty:
            pass
        if self.win.winfo_exists():
            self.win.after(100, self._poll_ui)

    def start(self):
        if not self.api_key:
            messagebox.showwarning(
                "Gemini API anahtarı yok",
                'PowerShell: setx GEMINI_API_KEY "GEMINI_API_ANAHTARIN"\n'
                "Ardından uygulamayı kapatıp yeniden aç.")
            return
        if sd is None or genai is None or np is None:
            messagebox.showerror(
                "Eksik paket",
                "Gerekli paketleri yükle:\npython -m pip install -r requirements.txt")
            return
        self.input_device = self._selected_microphone()
        self.stop_event.clear()
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.status.config(text="Gemini Live bağlantısı kuruluyor...", fg=CYAN)
        self.thread = threading.Thread(target=self._thread_main, daemon=True)
        self.thread.start()

    def _thread_main(self):
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        try:
            self.loop.run_until_complete(self._live_session())
        except Exception as exc:
            self._ui("error", str(exc))
        finally:
            try:
                self.loop.close()
            except Exception:
                pass
            self._ui("finished", None)

    async def _live_session(self):
        # GoAway / geçici bağlantı hatalarından sonra kontrollü yeniden bağlan.
        client = genai.Client(
            api_key=self.api_key,
            http_options={"api_version": "v1beta"}
        )
        recent = self.memory.recent(10)
        saved_facts = self.memory.facts(30)
        memory_context = ""
        if saved_facts:
            memory_context += "\n\nKullanıcının açıkça hatırlamamı istediği bilgiler:\n" + "\n".join(
                "• " + fact for (fact,) in reversed(saved_facts)
            )
        if recent:
            memory_context += "\n\nSon konuşma bağlamı (yalnızca gerektiğinde kullan):\n" + "\n".join(
                ("Kullanıcı: " if role == "user" else "Karaoğlan: ") + text
                for role, text in recent
            )
        config = {
            "response_modalities": ["AUDIO"],
            "input_audio_transcription": {},
            "output_audio_transcription": {},
            "system_instruction": (
                "Senin adın Karaoğlan. HUNHAX tarafından geliştirilen Türkçe kişisel "
                "yapay zekâ asistanısın. Yalnızca Türkiye Türkçesiyle konuş. Kullanıcının "
                "sözünü dikkatle dinle; emin olmadığında duymadığın kelimeyi uydurmak "
                "yerine tekrar etmesini iste. Kısa, doğal ve anlaşılır cümleler kur. "
                "Bilgisayar işlemlerini yalnızca uygulamanın izinli kontrollü araçları "
                "üzerinden yap; dosya silme, uygulama kaldırma veya sistem ayarı "
                "değiştirme için açık onay iste. API anahtarını isteme."
                + memory_context
            ),
            "speech_config": {
                "voice_config": {
                    "prebuilt_voice_config": {"voice_name": "Aoede"}
                }
            }
        }

        attempt = 0
        max_reconnects = 4
        while not self.stop_event.is_set():
            try:
                self._ui("status", ("Gemini Live'a bağlanıyor...", CYAN))
                live_context = client.aio.live.connect(model=self.model, config=config)
                async with live_context as session:
                    self._ui("status", ("BAĞLANDI — konuşabilirsin", GREEN))
                    self._ui("text", f"[Bağlandı: {self.model}]")
                    capture_task = asyncio.create_task(self._capture_microphone(session))
                    receive_task = asyncio.create_task(self._receive_audio(session))
                    tasks = {capture_task, receive_task}
                    done, pending = await asyncio.wait(
                        tasks, return_when=asyncio.FIRST_COMPLETED
                    )
                    for task in pending:
                        task.cancel()
                    await asyncio.gather(*pending, return_exceptions=True)
                    for task in done:
                        exc = task.exception()
                        if exc:
                            raise exc
                    if self.stop_event.is_set():
                        break
                    raise ConnectionError("Gemini Live görevlerinden biri beklenmedik şekilde sona erdi.")
            except Exception as exc:
                if self.stop_event.is_set():
                    break
                msg = str(exc)
                if "404" in msg or "NOT_FOUND" in msg or "not found" in msg.lower():
                    raise RuntimeError(
                        "Gemini Live bağlantısı HTTP 404 ile reddedildi. "
                        f"Kullanılan model: {self.model!r}; API sürümü: v1beta. "
                        "Model adını ve Gemini Live erişimini kontrol edin. Ayrıntı: " + msg
                    ) from exc

                attempt += 1
                if attempt > max_reconnects:
                    raise RuntimeError(
                        f"Gemini Live bağlantısı {max_reconnects} denemeden sonra kurulamadı. "
                        "İnternetini ve Gemini API erişimini kontrol et. Son hata: " + msg
                    ) from exc

                delay = min(2 ** (attempt - 1), 8)
                self._ui("status", (f"Bağlantı yenileniyor ({attempt}/{max_reconnects})...", YELLOW))
                self._ui("text", f"[Bağlantı kesildi: {msg[:250]} — {delay} sn sonra yeniden bağlanılacak.]")
                await asyncio.sleep(delay)

        self._ui("status", ("Sesli sohbet kapatılıyor...", MUTED))

    async def _capture_microphone(self, session):
        loop = asyncio.get_running_loop()
        audio_queue = asyncio.Queue(maxsize=12)

        def enqueue_chunk(chunk):
            # Keep only recent audio if the network falls behind; never build
            # an unbounded queue and send stale microphone audio later.
            if audio_queue.full():
                try:
                    audio_queue.get_nowait()
                except asyncio.QueueEmpty:
                    pass
            try:
                audio_queue.put_nowait(chunk)
            except asyncio.QueueFull:
                pass

        def callback(indata, frames, time_info, status):
            if status:
                self._ui("text", f"[Mikrofon uyarısı: {status}]")
            chunk = indata.copy().tobytes()
            loop.call_soon_threadsafe(enqueue_chunk, chunk)

        # 100 ms PCM16 mono frames at 16 kHz.
        with sd.InputStream(samplerate=16000, channels=1, dtype="int16",
                            blocksize=1600, callback=callback,
                            device=self.input_device):
            while not self.stop_event.is_set():
                try:
                    chunk = await asyncio.wait_for(audio_queue.get(), timeout=0.25)
                except asyncio.TimeoutError:
                    continue
                await session.send_realtime_input(
                    audio=types.Blob(data=chunk, mime_type="audio/pcm;rate=16000")
                )

    async def _receive_audio(self, session):
        # Audio playback must never block the asyncio loop: doing so prevents
        # websocket ping/pong processing and can cause 1011 keepalive timeouts.
        import queue as thread_queue

        playback_queue = thread_queue.Queue(maxsize=30)
        output = sd.OutputStream(samplerate=24000, channels=1,
                                 dtype="int16", blocksize=2400)
        output.start()

        playback_stop = threading.Event()

        def playback_worker():
            while not playback_stop.is_set() or not playback_queue.empty():
                try:
                    samples = playback_queue.get(timeout=0.1)
                except thread_queue.Empty:
                    continue
                try:
                    output.write(samples)
                except Exception as exc:
                    self._ui("error", f"Hoparlör oynatma hatası: {exc}")
                    break

        worker = threading.Thread(target=playback_worker, daemon=True)
        worker.start()

        try:
            # session.receive() yields one completed turn and then returns.
            # Re-enter it so the next user utterance can be received.
            while not self.stop_event.is_set():
                async for response in session.receive():
                    if self.stop_event.is_set():
                        break
                    # GoAway üst seviye LiveServerMessage alanıdır.
                    go_away = getattr(response, "go_away", None)
                    if go_away is not None:
                        remaining = getattr(go_away, "time_left", None)
                        self._ui("text", f"[Gemini GoAway aldı; oturum yenileniyor. Kalan süre: {remaining}]")
                        raise ReconnectRequested("Gemini sunucusu GoAway gönderdi.")
                    content = getattr(response, "server_content", None)
                    if not content:
                        continue

                    turn = getattr(content, "model_turn", None)
                    if turn and turn.parts:
                        for part in turn.parts:
                            inline = getattr(part, "inline_data", None)
                            if inline and inline.data:
                                samples = np.frombuffer(inline.data, dtype=np.int16).copy()
                                # Bound latency/memory; drop oldest audio if playback lags.
                                if playback_queue.full():
                                    try:
                                        playback_queue.get_nowait()
                                    except thread_queue.Empty:
                                        pass
                                try:
                                    playback_queue.put_nowait(samples)
                                except thread_queue.Full:
                                    pass

                    input_tx = getattr(content, "input_transcription", None)
                    if input_tx and getattr(input_tx, "text", None):
                        recognized = input_tx.text.strip()
                        if recognized:
                            self._ui("text", "Sen: " + recognized)
                            self._ui("voice_command", recognized)
                    output_tx = getattr(content, "output_transcription", None)
                    if output_tx and getattr(output_tx, "text", None):
                        self._ui("text", "Gemini: " + output_tx.text)
                        self.memory.add("assistant", output_tx.text)
        finally:
            playback_stop.set()
            worker.join(timeout=2.0)
            try:
                output.stop()
                output.close()
            except Exception:
                pass

    def stop(self):
        self.stop_event.set()
        self.status.config(text="Sohbet kapatılıyor...", fg=CYAN)

    def close(self):
        self.stop()
        self.win.destroy()
