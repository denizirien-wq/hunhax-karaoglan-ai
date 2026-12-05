"""Strict allow-list voice commands for Karaoğlan.

Only fixed actions are executable. Arbitrary shell commands and model-generated
commands are never accepted.
"""
import os
import subprocess
import webbrowser
import ctypes
from tkinter import messagebox

SITES = {
    "google": "https://www.google.com",
    "youtube": "https://www.youtube.com",
    "gmail": "https://mail.google.com",
    "whatsapp": "https://web.whatsapp.com",
    "x": "https://x.com",
    "hunhax": "https://hunhax.com",
}

APP_COMMANDS = {
    "not defteri": ["notepad.exe"],
    "hesap makinesi": ["calc.exe"],
    "dosya gezgini": ["explorer.exe"],
    "görev yöneticisi": ["taskmgr.exe"],
}

def normalize(text):
    return " ".join((text or "").lower().strip().replace("’", "'").split())

class VoiceCommandExecutor:
    def __init__(self, gaming=None, battery=None, network=None, on_result=None):
        self.gaming = gaming
        self.battery = battery
        self.network = network
        self.on_result = on_result or (lambda message: None)
        self.last_command = None

    def _reply(self, message):
        self.on_result(message)
        return True

    def handle(self, raw):
        text = normalize(raw)
        if not text:
            return False

        # Browser and website opening.
        if any(x in text for x in ("tarayıcıyı aç", "tarayiciyi ac", "chrome'u aç", "edge'i aç")):
            webbrowser.open("https://www.google.com")
            return self._reply("Varsayılan tarayıcıyı açtım.")
        for name, url in SITES.items():
            aliases = {
                "google": ("google'ı aç", "google'i aç", "google aç"),
                "youtube": ("youtube'u aç", "youtube aç"),
                "gmail": ("gmail'i aç", "gmail aç"),
                "whatsapp": ("whatsapp'ı aç", "whatsapp'i aç", "whatsapp aç"),
                "x": ("x'i aç", "x aç", "twitter'ı aç"),
                "hunhax": ("hunhax'ı aç", "hunhax aç"),
            }[name]
            if any(alias in text for alias in aliases):
                webbrowser.open(url)
                return self._reply(f"{name.upper()} açılıyor. Giriş gerekiyorsa tarayıcıda tamamla.")

        # Fixed Windows application allow-list.
        for name, command in APP_COMMANDS.items():
            if name in text and any(v in text for v in ("aç", "ac", "başlat", "başlatsana")):
                try:
                    self._launch_app(name, command)
                    return self._reply(f"{name} için Windows başlatma isteği gönderildi.")
                except Exception as exc:
                    return self._reply(f"{name} başlatılamadı: {exc}")

        # Media keys (Windows multimedia keyboard events).
        if any(x in text for x in ("filmi durdur", "videoyu durdur", "müziği durdur", "duraklat", "oynatmayı durdur")):
            self._media_key(0xB3)  # VK_MEDIA_PLAY_PAUSE
            return self._reply("Oynatmayı duraklat komutu gönderdim.")
        if any(x in text for x in ("filmi oynat", "videoyu oynat", "devam et", "oynatmaya devam et", "müziği sürdür")):
            self._media_key(0xB3)
            return self._reply("Oynat/devam komutu gönderdim.")
        if any(x in text for x in ("sesi aç", "sesi yükselt", "ses yükselt")):
            self._media_key(0xAF)  # VK_VOLUME_UP
            return self._reply("Sesi bir kademe yükselttim.")
        if any(x in text for x in ("sesi kıs", "ses azalt", "sesi azalt")):
            self._media_key(0xAE)  # VK_VOLUME_DOWN
            return self._reply("Sesi bir kademe azalttım.")
        if any(x in text for x in ("sesi sustur", "sessize al", "mute")):
            self._media_key(0xAD)  # VK_VOLUME_MUTE
            return self._reply("Sessize alma komutu gönderdim.")

        # System read-only diagnostics.
        if any(x in text for x in ("bilgisayarımı analiz et", "bilgisayarı analiz et",
                                   "sistem durumunu söyle", "pc durumunu söyle")):
            if self.gaming:
                snap = self.gaming.snapshot()
                return self._reply(
                    f"İşlemci kullanımı yüzde {snap['cpu_percent']}, "
                    f"RAM kullanımı yüzde {snap['ram_percent']}, "
                    f"kullanılabilir RAM {snap['available_ram_gb']} GB."
                )
            return self._reply("Sistem analiz modülü şu anda kullanılamıyor.")

        if any(x in text for x in ("oyun modunu aç", "oyun modunu ac", "oyun izlemeyi başlat")):
            if self.gaming:
                self.gaming.set_active(True)
                snap = self.gaming.snapshot()
                return self._reply(
                    f"Oyun izleme açıldı. CPU yüzde {snap['cpu_percent']}, "
                    f"RAM yüzde {snap['ram_percent']}. Şimdilik yalnızca izleme yapıyorum; "
                    "uygulamaları kendiliğimden kapatmıyorum."
                )
            return self._reply("Oyun izleme modülü yüklenemedi.")

        if any(x in text for x in ("oyun modunu kapat", "oyun izlemeyi durdur")):
            if self.gaming:
                self.gaming.set_active(False)
            return self._reply("Oyun izleme kapatıldı.")

        if any(x in text for x in ("pil durumunu söyle", "şarjımı söyle", "pilimi kontrol et")):
            if self.battery:
                b = self.battery.status()
                if b.get("available"):
                    return self._reply(f"Pil seviyesi yüzde {b['percent']}. {b['message']}")
                return self._reply(b.get("message", "Pil bilgisi okunamadı."))
            return self._reply("Pil modülü yüklenemedi.")

        if any(x in text for x in ("internetimi optimize et", "internet bağlantımı kontrol et",
                                   "internet durumunu kontrol et", "ağımı kontrol et")):
            if self.network:
                report = self.network.diagnose()
                ping = report.get("internet_ping")
                ping_text = f"{ping} milisaniye" if isinstance(ping, int) else str(ping)
                return self._reply(
                    f"DNS: {report.get('dns_test')}. Ping: {ping_text}. "
                    + " ".join(report.get("tips", []))
                    + " Bu işlem teşhistir; internet hızını artırmayı garanti etmez."
                )
            return self._reply("Ağ teşhis modülü yüklenemedi.")

        if "dns önbelleğini temizle" in text or "dns onbelleğini temizle" in text:
            if not self.network:
                return self._reply("Ağ modülü yüklenemedi.")
            if messagebox.askyesno(
                "Karaoğlan - Onay",
                "Windows DNS önbelleği temizlensin mi?"
            ):
                result = self.network.flush_dns_cache()
                output = (result.stdout or result.stderr or "").strip()
                return self._reply(output or "DNS önbelleği temizleme komutu tamamlandı.")
            return self._reply("DNS temizleme iptal edildi.")

        # Explicitly supported lock action; confirmation avoids accidental activation.
        if "bilgisayarı kilitle" in text or "ekranı kilitle" in text:
            if messagebox.askyesno("Karaoğlan - Onay", "Bilgisayar şimdi kilitlensin mi?"):
                try:
                    ctypes.windll.user32.LockWorkStation()
                    return self._reply("Bilgisayar kilitleniyor.")
                except Exception as exc:
                    return self._reply(f"Kilit işlemi başarısız: {exc}")
            return self._reply("Kilitleme iptal edildi.")

        return self._reply(
            "Bu sesli komutu henüz tanımlamadım. Şu an uygulama açma, web sitesi açma, "
            "medya kontrolü, pil, oyun izleme ve ağ teşhisi komutlarını destekliyorum."
        )

    @staticmethod
    def _launch_app(name, command):
        """Launch only a fixed allow-listed Windows app."""
        if os.name != "nt":
            raise OSError("Windows uygulamaları yalnızca Windows'ta açılabilir.")

        # Modern Windows Calculator is a packaged app; URI activation is
        # generally more reliable than relying only on calc.exe being on PATH.
        if name == "hesap makinesi":
            try:
                os.startfile("calculator:")
                return
            except (AttributeError, OSError):
                pass

        subprocess.Popen(command, shell=False, close_fds=True)

    @staticmethod
    def _media_key(vk):
        if os.name != "nt":
            raise OSError("Medya tuşları yalnızca Windows'ta desteklenir.")
        user32 = ctypes.windll.user32
        user32.keybd_event(vk, 0, 0, 0)
        user32.keybd_event(vk, 0, 2, 0)
