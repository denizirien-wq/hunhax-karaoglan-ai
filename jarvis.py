"""HUNHAX KARAOĞLAN - token-saving local command layer.
Simple actions run locally. No AI/API call is made for these commands.
Social sites are opened for the user to sign in manually; posting is not automated.
"""
import os
import re
import subprocess
import tkinter as tk
from tkinter import messagebox
import webbrowser
from pathlib import Path

BG = "#0d151d"
PANEL = "#192936"
CYAN = "#00d9f5"
TEXT = "#eaf2f7"
MUTED = "#91a6b5"
GREEN = "#00e69a"
YELLOW = "#ffc857"

SITES = {
    "x": "https://x.com",
    "twitter": "https://x.com",
    "youtube": "https://youtube.com",
    "google": "https://google.com",
    "gmail": "https://mail.google.com",
    "facebook": "https://facebook.com",
    "instagram": "https://instagram.com",
    "reddit": "https://reddit.com",
    "tiktok": "https://tiktok.com",
    "hunhax": "https://hunhax.com",
}
APPS = {
    "not defteri": ["notepad.exe"],
    "notepad": ["notepad.exe"],
    "hesap makinesi": ["calc.exe"],
    "calculator": ["calc.exe"],
    "dosya gezgini": ["explorer.exe"],
    "explorer": ["explorer.exe"],
    "görev yöneticisi": ["taskmgr.exe"],
    "task manager": ["taskmgr.exe"],
    "ayarlar": ["cmd", "/c", "start", "ms-settings:"],
}

class JarvisWindow:
    def __init__(self, parent):
        self.win = tk.Toplevel(parent)
        self.win.title("HUNHAX KARAOĞLAN AI")
        self.win.geometry("850x620")
        self.win.configure(bg=BG)
        self.win.minsize(700, 500)
        from core.plugin_manager import PluginManager
        self.plugin_manager = PluginManager()
        self.plugins = self.plugin_manager.discover()
        self.gaming = self.plugin_manager.get("gaming")
        self.network = self.plugin_manager.get("network")
        self.battery = self.plugin_manager.get("battery")

        tk.Label(self.win, text="HUNHAX KARAOĞLAN", bg=BG, fg=CYAN,
                 font=("Segoe UI", 23, "bold")).pack(anchor="w", padx=22, pady=(20, 2))
        tk.Label(self.win, text="Yerel komutlar ücretsizdir; basit işlemler token tüketmez.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", padx=22, pady=(0, 12))

        self.log = tk.Text(self.win, bg=PANEL, fg=TEXT, insertbackground=TEXT,
                           font=("Segoe UI", 10), wrap="word", relief="flat",
                           padx=14, pady=12)
        self.log.pack(fill="both", expand=True, padx=20, pady=8)
        self.log.insert("end",
            "KARAOĞLAN: Sistem hazır. Örnek komutlar:\n"
            "• Chrome'u aç / YouTube'u aç / X'i aç\n"
            "• Not Defteri'ni aç / Hesap makinesini aç\n"
            "• Şunu yaz: toplantı notlarım...\n"
            "• X için paylaşım taslağı hazırla: ...\n"
            "• Oyun modunu aç / oyun modunu kapat\n"
            "• Pil durumunu söyle / pil raporu oluştur\n"
            "• Sistem durumunu analiz et\n"
            "• İnternetimi optimize et / internet durumunu kontrol et\n"
            "• DNS önbelleğini temizle\n\n"
            "Bilgi: X ve diğer sosyal ağlarda oturum açmayı sen yaparsın. "
            "Bu ilk sürüm gönderi yayınlamaz; taslak oluşturur ve onayını bekler.\n\n")
        row = tk.Frame(self.win, bg=BG)
        row.pack(fill="x", padx=20, pady=(4, 18))
        self.entry = tk.Entry(row, bg=PANEL, fg=TEXT, insertbackground=TEXT,
                              relief="flat", font=("Segoe UI", 11))
        self.entry.pack(side="left", fill="x", expand=True, ipady=11, padx=(0, 8))
        self.entry.bind("<Return>", lambda e: self.run_command())
        tk.Button(row, text="GÖNDER", command=self.run_command, bg=CYAN, fg=BG,
                  relief="flat", padx=20, pady=10, font=("Segoe UI", 9, "bold")).pack(side="right")
        self.entry.focus_set()

    def say(self, text):
        self.log.insert("end", "KARAOĞLAN: " + text + "\n\n")
        self.log.see("end")

    def run_command(self):
        raw = self.entry.get().strip()
        self.entry.delete(0, "end")
        if not raw:
            return
        self.log.insert("end", "SEN: " + raw + "\n")
        low = raw.lower().strip()


        # Local, read-only system and battery commands. No AI call required.
        if any(x in low for x in ("oyun modunu aç", "oyun modunu ac", "oyun izlemeyi aç", "oyun izlemeyi ac")):
            if self.gaming:
                self.gaming.set_active(True)
                self.say("Oyun izleme açıldı. CPU ve RAM kullanımını düşük sıklıkta takip edeceğim; hiçbir işlemi kendiliğimden kapatmayacağım.")
            else:
                self.say("Oyun eklentisi yüklenemedi.")
            return

        if any(x in low for x in ("oyun modunu kapat", "oyun izlemeyi kapat")):
            if self.gaming:
                self.gaming.set_active(False)
                self.say("Oyun izleme kapatıldı.")
            return

        if any(x in low for x in ("oyun durumunu", "oyun performansını", "oyun performansini", "oyun modunu kontrol")):
            if self.gaming:
                snap = self.gaming.snapshot()
                game_names = ", ".join(g["name"] for g in snap["games"]) or "algılanmadı"
                tips = " ".join(self.gaming.advice(snap))
                self.say(f"CPU yüzde {snap['cpu_percent']}, RAM yüzde {snap['ram_percent']}, kullanılabilir RAM {snap['available_ram_gb']} GB. Oyunlar: {game_names}. {tips}")
            return

        if any(x in low for x in ("pil durumunu", "şarjımı", "sarjimi", "pilimi kontrol")):
            if self.battery:
                b = self.battery.status()
                if b.get("available"):
                    self.say(f"Pil yüzde {b['percent']}. {b['message']}")
                else:
                    self.say(b["message"])
            return

        if "pil raporu oluştur" in low or "pil raporu olustur" in low:
            if self.battery:
                b = self.battery.report()
                if b.get("report_path"):
                    self.say(f"Windows pil raporunu oluşturdum: {b['report_path']}")
                    try:
                        os.startfile(b["report_path"])
                    except Exception:
                        pass
                else:
                    self.say(b.get("message", "Pil raporu oluşturulamadı."))
            return

        if any(x in low for x in ("sistem durumunu analiz et", "bilgisayarı analiz et", "bilgisayari analiz et")):
            if self.gaming:
                snap = self.gaming.snapshot()
                self.say(f"CPU yüzde {snap['cpu_percent']}; RAM yüzde {snap['ram_percent']}; kullanılabilir RAM {snap['available_ram_gb']} GB.")
            return

        # Read-only network diagnosis; it does not change network settings.
        if any(x in low for x in ("internetimi optimize et", "internet durumunu kontrol et",
                                  "ağımı kontrol et", "agimi kontrol et", "internet hızımı kontrol et")):
            if self.network:
                report = self.network.diagnose()
                adapters = ", ".join(
                    f"{a['name']} ({a['speed_mbps']} Mbps)" if a["speed_mbps"] else a["name"]
                    for a in report["adapters"]
                ) or "Etkin bağdaştırıcı bulunamadı"
                ping = report["internet_ping"]
                ping_text = f"{ping} ms" if isinstance(ping, int) else str(ping)
                tips = " ".join(report["tips"])
                self.say(f"Ağ: {adapters}. DNS: {report['dns_test']}. Ping: {ping_text}. {tips} Bu kontrol internet hızını artırmayı garanti etmez.")
            else:
                self.say("İnternet eklentisi yüklenemedi.")
            return

        if "dns önbelleğini temizle" in low or "dns onbellegini temizle" in low:
            if self.network and messagebox.askyesno(
                "Karaoğlan - Onay",
                "Windows DNS önbelleği temizlensin mi? Bu işlem ağ ayarlarını değiştirmez."
            ):
                result = self.network.flush_dns_cache()
                output = (result.stdout or result.stderr or "").strip()
                self.say(output if result.returncode == 0 else f"DNS temizleme başarısız: {output}")
            else:
                self.say("DNS önbelleği temizleme iptal edildi.")
            return

        # Open named websites locally; no model call.
        for name, url in SITES.items():
            if re.search(r"\b" + re.escape(name) + r"\b", low) and any(v in low for v in ("aç", "ac", "gir", "git")):
                webbrowser.open(url)
                self.say(f"{name.upper()} tarayıcıda açılıyor. Giriş gerekiyorsa kendin tamamla.")
                return

        # Open common Windows applications using fixed executable allowlist only.
        for name, command in APPS.items():
            if name in low and any(v in low for v in ("aç", "ac", "başlat", "çalıştır")):
                try:
                    subprocess.Popen(command, shell=False)
                    self.say(f"{name} açılıyor.")
                except Exception as exc:
                    self.say(f"Uygulama açılamadı: {exc}")
                return

        # Write text safely to a local draft, never inject into arbitrary active windows.
        if low.startswith("şunu yaz:") or low.startswith("sunu yaz:") or low.startswith("not al:"):
            content = raw.split(":", 1)[1].strip() if ":" in raw else ""
            if not content:
                self.say("Yazılacak metni iki noktadan sonra ekle.")
                return
            folder = Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "HUNHAX_JARVIS" / "taslaklar"
            folder.mkdir(parents=True, exist_ok=True)
            path = folder / "jarvis_notu.txt"
            path.write_text(content, encoding="utf-8")
            subprocess.Popen(["notepad.exe", str(path)], shell=False)
            self.say("Metni taslak dosyasına yazdım ve Not Defteri'nde açtım.")
            return

        # Social post draft is saved locally; user reviews and manually publishes.
        if low.startswith("x için paylaşım taslağı hazırla:") or low.startswith("twitter için paylaşım taslağı hazırla:"):
            content = raw.split(":", 1)[1].strip() if ":" in raw else ""
            if not content:
                self.say("Taslak metnini iki noktadan sonra yaz.")
                return
            folder = Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "HUNHAX_JARVIS" / "taslaklar"
            folder.mkdir(parents=True, exist_ok=True)
            path = folder / "x_paylasim_taslagi.txt"
            path.write_text(content, encoding="utf-8")
            webbrowser.open("https://x.com/compose/post")
            subprocess.Popen(["notepad.exe", str(path)], shell=False)
            self.say("Taslağı kaydettim. X gönderi ekranını ve metni açtım. Kontrol edip kendin yayınla.")
            return

        self.say("Bu komut şu an yerel komut listemde yok. Basit uygulama/site açma veya taslak yazma komutlarını kullan. Karmaşık konuşma ve araştırma için Gemini/Groq entegrasyonunu sonraki aşamada bağlayacağız.")
