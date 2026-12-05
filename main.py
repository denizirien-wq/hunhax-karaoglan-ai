# HUNHAX PC DOKTORU AI - v0.4
# Read-only diagnostics + optional Groq analysis.
# No repair command is executed in this version.

import os
import sys
import json
import time
import queue
import threading
import subprocess
import platform
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

try:
    import psutil
except ImportError:
    psutil = None

try:
    from groq import Groq
except ImportError:
    Groq = None


APP_NAME = "HUNHAX KARAOĞLAN AI"
APP_VERSION = "JARVIS-0.1"
# Keep user data outside the PyInstaller temporary extraction directory.
if getattr(sys, "frozen", False):
    APP_DIR = Path(sys.executable).resolve().parent
else:
    APP_DIR = Path(__file__).resolve().parent

USER_DATA_DIR = Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "HUNHAX_PC_DOKTORU"
REPORT_DIR = USER_DATA_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

BG = "#0d151d"
SIDEBAR = "#172633"
PANEL = "#192936"
PANEL_ALT = "#213543"
CYAN = "#00d9f5"
GREEN = "#00e69a"
TEXT = "#eaf2f7"
MUTED = "#91a6b5"
YELLOW = "#ffc857"
RED = "#ff657a"


def human_bytes(value):
    units = ["B", "KB", "MB", "GB", "TB"]
    number = float(value)
    for unit in units:
        if number < 1024 or unit == units[-1]:
            return f"{number:.1f} {unit}"
        number /= 1024
    return f"{number:.1f} TB"


def run_powershell_readonly(script, timeout=25):
    """Run a fixed, read-only PowerShell query. No user input is interpolated."""
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    completed = subprocess.run(
        [
            "powershell.exe", "-NoProfile", "-NonInteractive",
            "-ExecutionPolicy", "Bypass", "-Command", script
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        creationflags=flags
    )
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout or "PowerShell sorgusu başarısız.").strip()
        raise RuntimeError(detail[:1200])
    output = completed.stdout.strip()
    if not output:
        return []
    parsed = json.loads(output)
    if isinstance(parsed, dict):
        return [parsed]
    return parsed


class HunHaxDoctor:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} | v{(APP_DIR / 'VERSION').read_text(encoding='utf-8').strip()}")
        self.root.geometry("1250x800")
        self.root.minsize(1050, 680)
        self.root.configure(bg=BG)

        self.events = queue.Queue()
        self.report = None
        self.busy = False
        self.cpu_history = []

        self._setup_style()
        self._build_ui()
        self.root.after(150, self._process_ui_queue)
        self.root.after(1000, self._refresh_live_metrics)

    def _setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(
            "Treeview",
            background=PANEL,
            foreground=TEXT,
            fieldbackground=PANEL,
            rowheight=27,
            borderwidth=0
        )
        style.configure(
            "Treeview.Heading",
            background=PANEL_ALT,
            foreground=CYAN,
            font=("Segoe UI", 9, "bold"),
            relief="flat"
        )
        style.map("Treeview", background=[("selected", "#14536a")])
        style.configure(
            "TProgressbar",
            troughcolor=PANEL_ALT,
            background=CYAN,
            bordercolor=PANEL_ALT,
            lightcolor=CYAN,
            darkcolor=CYAN
        )

    def _build_ui(self):
        sidebar = tk.Frame(self.root, bg=SIDEBAR, width=245)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar, text="HUNHAX", bg=SIDEBAR, fg=CYAN,
            font=("Segoe UI", 25, "bold")
        ).pack(pady=(28, 0))
        tk.Label(
            sidebar, text="PC DOKTORU AI", bg=SIDEBAR, fg=TEXT,
            font=("Segoe UI", 11)
        ).pack(pady=(0, 28))

        menu_items = [
            ("PC DOKTORU ANA PANEL", self.show_dashboard),
            ("SİSTEM TEŞHİSİ", self.show_diagnostics),
            ("ONARIM RAPORLARI", self.show_reports),
        ]
        for label, command in menu_items:
            tk.Button(
                sidebar, text=label, command=command,
                bg=SIDEBAR, fg=TEXT, activebackground="#24506a",
                activeforeground="white", relief="flat",
                anchor="w", padx=22, pady=15,
                font=("Segoe UI", 10, "bold"), cursor="hand2"
            ).pack(fill="x")

        tk.Frame(sidebar, bg="#2b4050", height=1).pack(fill="x", padx=18, pady=18)
        tk.Label(
            sidebar, text="ÇALIŞMA MODU: TEŞHİS + GÜVENLİ ONARIM",
            bg=SIDEBAR, fg=GREEN, font=("Segoe UI", 8, "bold"),
            wraplength=205, justify="left"
        ).pack(anchor="w", padx=18)
        tk.Label(
            sidebar, text="Yalnızca izinli Windows bakım komutları çalıştırılır.",
            bg=SIDEBAR, fg=MUTED, font=("Segoe UI", 8),
            wraplength=205, justify="left"
        ).pack(anchor="w", padx=18, pady=(8, 0))

        self.content = tk.Frame(self.root, bg=BG)
        self.content.pack(side="right", fill="both", expand=True, padx=25, pady=22)

        header = tk.Frame(self.content, bg=BG)
        header.pack(fill="x")
        tk.Label(
            header, text="AKILLI SİSTEM TEŞHİS MERKEZİ",
            bg=BG, fg=TEXT, font=("Segoe UI", 21, "bold")
        ).pack(anchor="w")
        tk.Label(
            header, text="Windows 11 • Donanım izleme • Olay günlükleri • Groq AI",
            bg=BG, fg=MUTED, font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(5, 0))

        self.status_label = tk.Label(
            self.content, text="HAZIR — Tarama başlatılmadı",
            bg=BG, fg=GREEN, font=("Segoe UI", 10, "bold")
        )
        self.status_label.pack(anchor="w", pady=(15, 10))

        cards = tk.Frame(self.content, bg=BG)
        cards.pack(fill="x", pady=(4, 15))
        self.cpu_value = self._metric_card(cards, "CPU KULLANIMI")
        self.ram_value = self._metric_card(cards, "RAM KULLANIMI")
        self.disk_value = self._metric_card(cards, "C: DOLULUK")

        actions = tk.Frame(self.content, bg=BG)
        actions.pack(fill="x", pady=(0, 12))
        self.scan_button = self._button(actions, "TAM SİSTEM TARAMASI", self.start_scan, CYAN, BG)
        self.scan_button.pack(side="left", padx=(0, 8))
        self.repair_button = self._button(actions, "OTOMATİK ONARIMI BAŞLAT", self.start_auto_repair, GREEN, BG)
        self.repair_button.pack(side="left", padx=8)
        self.ai_button = self._button(actions, "GROQ İLE ANALİZ ET", self.start_ai, GREEN, BG)
        self.ai_button.pack(side="left", padx=8)
        self.save_button = self._button(actions, "RAPORU KAYDET", self.save_report, PANEL_ALT, TEXT)
        self.save_button.pack(side="left", padx=8)
        self.advanced_button = self._button(actions, "GELİŞMİŞ DONANIM / WINDOWS", self.start_advanced_scan, "#6b4eff", "white")
        self.advanced_button.pack(side="left", padx=8)

        self.notebook = ttk.Notebook(self.content)
        self.notebook.pack(fill="both", expand=True)

        self.overview_tab = tk.Frame(self.notebook, bg=BG)
        self.process_tab = tk.Frame(self.notebook, bg=BG)
        self.events_tab = tk.Frame(self.notebook, bg=BG)
        self.ai_tab = tk.Frame(self.notebook, bg=BG)

        self.notebook.add(self.overview_tab, text="Genel Bakış")
        self.notebook.add(self.process_tab, text="En Çok Kaynak Kullananlar")
        self.notebook.add(self.events_tab, text="Windows Hataları")
        self.notebook.add(self.ai_tab, text="AI Analizi")

        self.overview_text = self._text_area(self.overview_tab)
        self._build_process_table()
        self._build_events_table()
        self.ai_text = self._text_area(self.ai_tab)
        self._configure_ai_text_styles()

        self.show_dashboard()

        # Kaynak tüketimini düşük tutmak için canlı ölçümler 2 saniye yerine 4 saniyede bir alınır.

    def _metric_card(self, parent, title):
        card = tk.Frame(parent, bg=PANEL, padx=18, pady=14)
        card.pack(side="left", fill="both", expand=True, padx=(0, 12))
        tk.Label(card, text=title, bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack()
        value = tk.Label(card, text="—", bg=PANEL, fg=CYAN,
                         font=("Segoe UI", 24, "bold"))
        value.pack(pady=(8, 2))
        return value

    def _button(self, parent, text, command, bg, fg):
        return tk.Button(
            parent, text=text, command=command,
            bg=bg, fg=fg, activebackground="#36758a",
            activeforeground="white", relief="flat",
            padx=15, pady=10, font=("Segoe UI", 9, "bold"),
            cursor="hand2"
        )

    def _text_area(self, parent):
        frame = tk.Frame(parent, bg=PANEL)
        frame.pack(fill="both", expand=True, padx=8, pady=8)
        text = tk.Text(
            frame, bg=PANEL, fg=TEXT, insertbackground=TEXT,
            font=("Consolas", 10), wrap="word",
            relief="flat", padx=12, pady=12
        )
        scroll = ttk.Scrollbar(frame, command=text.yview)
        text.configure(yscrollcommand=scroll.set)
        text.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        return text

    def _build_process_table(self):
        columns = ("name", "pid", "cpu", "memory")
        self.process_tree = ttk.Treeview(
            self.process_tab, columns=columns, show="headings"
        )
        headings = {
            "name": ("İşlem", 310),
            "pid": ("PID", 90),
            "cpu": ("CPU %", 120),
            "memory": ("RAM", 150)
        }
        for col, (title, width) in headings.items():
            self.process_tree.heading(col, text=title)
            self.process_tree.column(col, width=width, anchor="w")
        self.process_tree.pack(fill="both", expand=True, padx=8, pady=8)

    def _build_events_table(self):
        columns = ("time", "id", "provider", "level", "message")
        self.event_tree = ttk.Treeview(
            self.events_tab, columns=columns, show="headings"
        )
        headings = [
            ("time", "Zaman", 145),
            ("id", "Olay ID", 75),
            ("provider", "Kaynak", 190),
            ("level", "Seviye", 90),
            ("message", "Mesaj (kısaltılmış)", 500)
        ]
        for col, title, width in headings:
            self.event_tree.heading(col, text=title)
            self.event_tree.column(col, width=width, anchor="w")
        self.event_tree.pack(fill="both", expand=True, padx=8, pady=8)

    def _set_status(self, text, color=GREEN):
        self.status_label.config(text=text, fg=color)

    def _append(self, widget, text):
        widget.insert("end", text + "\n")
        widget.see("end")

    def _clear(self, widget):
        widget.delete("1.0", "end")

    def _process_ui_queue(self):
        try:
            while True:
                kind, payload = self.events.get_nowait()
                if kind == "status":
                    self._set_status(*payload)
                elif kind == "scan_done":
                    self._on_scan_done(payload)
                elif kind == "ai_done":
                    self._on_ai_done(payload)
                elif kind == "repair_done":
                    self._on_repair_done(payload)
                elif kind == "error":
                    self._set_status("İŞLEM TAMAMLANAMADI", RED)
                    messagebox.showerror("HUNHAX PC DOKTORU", payload)
                elif kind == "busy":
                    self.busy = payload
                    state = "disabled" if payload else "normal"
                    self.scan_button.config(state=state)
                    self.repair_button.config(state=state)
                    self.ai_button.config(state=state)
        except queue.Empty:
            pass
        self.root.after(150, self._process_ui_queue)

    def _refresh_live_metrics(self):
        if psutil:
            try:
                cpu = psutil.cpu_percent(interval=None)
                ram = psutil.virtual_memory().percent
                disk = psutil.disk_usage("C:\\").percent
                self.cpu_value.config(text=f"{cpu:.1f}%")
                self.ram_value.config(text=f"{ram:.1f}%")
                self.disk_value.config(text=f"{disk:.1f}%")
            except Exception:
                pass
        self.root.after(4000, self._refresh_live_metrics)

    def _start_worker(self, target):
        if self.busy:
            return
        self.events.put(("busy", True))
        threading.Thread(target=target, daemon=True).start()

    def start_auto_repair(self):
        from repair_engine import is_admin

        if not is_admin():
            messagebox.showwarning(
                "Yönetici izni gerekli",
                "Windows sistem dosyalarını onarmak için uygulamayı Yönetici olarak açmalısın.\n\n"
                "CMD'yi Yönetici olarak açıp proje klasöründe şu komutu çalıştır:\n"
                "py main.py"
            )
            return

        approved = messagebox.askyesno(
            "Otomatik Windows onarımı",
            "HUNHAX şu sabit işlemleri sırayla çalıştıracak:\n\n"
            "1. DISM /Online /Cleanup-Image /RestoreHealth\n"
            "2. SFC /scannow\n"
            "3. CHKDSK C: /scan (çevrimiçi tarama)\n\n"
            "İşlem birkaç dakika veya daha uzun sürebilir. Bilgisayarını kapatma. "
            "Kişisel dosyalar silinmez; yine de önemli dosyalarının yedeğini almış ol.\n\n"
            "Başlatılsın?"
        )
        if approved:
            self._start_worker(self._run_auto_repair)

    def _run_auto_repair(self):
        try:
            from repair_engine import run_automatic_repairs, save_repair_report

            self.events.put(("status", ("GÜVENLİ WINDOWS ONARIMI ÇALIŞIYOR...", YELLOW)))
            report = run_automatic_repairs(
                progress=lambda label: self.events.put(("status", (label.upper(), YELLOW)))
            )
            report_path = save_repair_report(report, REPORT_DIR)
            report["report_path"] = str(report_path)
            self.events.put(("repair_done", report))
        except Exception as exc:
            self.events.put(("error", "Otomatik onarım başarısız: " + str(exc)))
            self.events.put(("busy", False))

    def _on_repair_done(self, report):
        self.events.put(("busy", False))
        self._set_status("ONARIM TAMAMLANDI" if report.get("success") else "ONARIM KISMEN TAMAMLANDI / HATA VAR", GREEN if report.get("success") else YELLOW)
        lines = ["", "HUNHAX OTOMATİK ONARIM RAPORU", "Zaman: " + report.get("created_at", ""), "Sonuç: " + ("BAŞARILI" if report.get("success") else "TAMAMLANAMADI / KISMİ")]
        for step in report.get("steps", []):
            lines.append(("[OK] " if step.get("success") else "[HATA] ") + step.get("label", "İşlem") + " | çıkış kodu: " + str(step.get("returncode")))
            output = step.get("output", "").strip()
            if output:
                lines.append(output[-1800:])
        lines += ["", "Rapor dosyası: " + report.get("report_path", "kaydedilemedi")]
        self._append(self.overview_text, "\n".join(lines))
        self.notebook.select(self.overview_tab)
        messagebox.showinfo("HUNHAX PC DOKTORU", ("Onarım adımları tamamlandı. Sonuçları kontrol et." if report.get("success") else "Bazı onarım adımları başarısız oldu veya tamamlanamadı. Raporu incele.") + "\n\n" + report.get("report_path", ""))

    def start_scan(self):
        if not psutil:
            messagebox.showerror(
                "Eksik paket",
                "psutil kurulu değil. PowerShell'de: python -m pip install psutil"
            )
            return
        self._start_worker(self._collect_diagnostics)

    def _collect_diagnostics(self):
        try:
            self.events.put(("status", ("SİSTEM TARAMASI YAPILIYOR...", YELLOW)))

            # Prime per-process CPU counters, then sample after a short interval.
            proc_objects = []
            for proc in psutil.process_iter(["pid", "name", "memory_info"]):
                try:
                    proc.cpu_percent(interval=None)
                    proc_objects.append(proc)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            cpu_total = psutil.cpu_percent(interval=0.7)
            time.sleep(0.35)

            processes = []
            for proc in proc_objects:
                try:
                    info = proc.as_dict(attrs=["pid", "name", "memory_info"])
                    cpu = proc.cpu_percent(interval=None)
                    mem = info.get("memory_info")
                    processes.append({
                        "name": info.get("name") or "Bilinmeyen",
                        "pid": info.get("pid"),
                        "cpu_percent": round(cpu, 1),
                        "memory_bytes": int(mem.rss) if mem else 0
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            top_cpu = sorted(processes, key=lambda x: x["cpu_percent"], reverse=True)[:10]
            top_memory = sorted(processes, key=lambda x: x["memory_bytes"], reverse=True)[:10]

            vm = psutil.virtual_memory()
            swap = psutil.swap_memory()
            disks = []
            for part in psutil.disk_partitions(all=False):
                if "cdrom" in part.opts.lower():
                    continue
                try:
                    usage = psutil.disk_usage(part.mountpoint)
                    disks.append({
                        "device": part.device,
                        "mountpoint": part.mountpoint,
                        "total_bytes": usage.total,
                        "used_bytes": usage.used,
                        "free_bytes": usage.free,
                        "percent": usage.percent
                    })
                except (PermissionError, OSError):
                    continue

            boot_time = datetime.fromtimestamp(psutil.boot_time()).isoformat(timespec="seconds")
            event_data, event_error = self._read_windows_events()

            report = {
                "created_at": datetime.now().isoformat(timespec="seconds"),
                "app_version": APP_VERSION,
                "system": {
                    "platform": platform.platform(),
                    "windows_release": platform.release(),
                    "processor": platform.processor(),
                    "logical_cpu_count": psutil.cpu_count(logical=True),
                    "physical_cpu_count": psutil.cpu_count(logical=False),
                    "boot_time": boot_time,
                    "cpu_percent": cpu_total,
                    "ram_total_bytes": vm.total,
                    "ram_available_bytes": vm.available,
                    "ram_used_percent": vm.percent,
                    "swap_total_bytes": swap.total,
                    "swap_used_bytes": swap.used,
                    "swap_percent": swap.percent,
                    "disks": disks
                },
                "top_cpu_processes": top_cpu,
                "top_memory_processes": top_memory,
                "windows_events": event_data,
                "windows_events_error": event_error,
                "notes": [
                    "Bu rapor salt okunur sistem ölçümlerinden oluşturuldu.",
                    "Disk doluluk yüzdesi, SSD/HDD fiziksel sağlık yüzdesi değildir.",
                    "İşlem CPU yüzdeleri kısa örnekleme aralığına aittir."
                ]
            }

            self.events.put(("scan_done", report))
        except Exception as exc:
            self.events.put(("error", f"Sistem taraması hatası: {exc}"))
            self.events.put(("busy", False))

    def _read_windows_events(self):
        # Last 24h, System log, Critical + Error only; read-only.
        script = r"""
        $since = (Get-Date).AddHours(-24)
        $items = @(Get-WinEvent -FilterHashtable @{
            LogName='System'; Level=1,2; StartTime=$since
        } -MaxEvents 30 -ErrorAction SilentlyContinue |
        Select-Object -Property @{
            Name='TimeCreated';Expression={$_.TimeCreated.ToString('yyyy-MM-dd HH:mm:ss')}
        }, Id, ProviderName, LevelDisplayName, @{
            Name='Message';Expression={ if ($_.Message) { $_.Message } else { '' } }
        })
        ConvertTo-Json -InputObject $items -Depth 3 -Compress
        """
        try:
            events = run_powershell_readonly(script, timeout=30)
            clean = []
            for item in events[:30]:
                clean.append({
                    "time": str(item.get("TimeCreated", "")),
                    "id": str(item.get("Id", "")),
                    "provider": str(item.get("ProviderName", "")),
                    "level": str(item.get("LevelDisplayName", "")),
                    "message": str(item.get("Message", "")).replace("\r", " ").replace("\n", " ")[:900]
                })
            return clean, None
        except Exception as exc:
            return [], str(exc)[:500]

    def _on_scan_done(self, report):
        self.report = report
        self.events.put(("busy", False))
        self._set_status("TARAMA TAMAMLANDI — Rapor hazır", GREEN)

        system = report["system"]
        self._clear(self.overview_text)
        lines = [
            f"HUNHAX PC DOKTORU AI — SÜRÜM {APP_VERSION}",
            f"Tarama zamanı: {report['created_at']}",
            "",
            "SİSTEM",
            f"İşletim sistemi: {system['platform']}",
            f"İşlemci: {system['processor']}",
            f"CPU çekirdekleri: {system['physical_cpu_count']} fiziksel / {system['logical_cpu_count']} mantıksal",
            f"Son açılış: {system['boot_time']}",
            f"Anlık CPU kullanımı: %{system['cpu_percent']}",
            f"RAM: {human_bytes(system['ram_total_bytes'])} toplam",
            f"RAM kullanımı: %{system['ram_used_percent']} (kullanılabilir {human_bytes(system['ram_available_bytes'])})",
            f"Sanal bellek kullanımı: %{system['swap_percent']}",
            "",
            "DİSKLER"
        ]
        for disk in system["disks"]:
            lines.append(
                f"{disk['device']} {disk['mountpoint']} — %{disk['percent']} dolu "
                f"({human_bytes(disk['free_bytes'])} boş / {human_bytes(disk['total_bytes'])} toplam)"
            )
        lines += ["", "WINDOWS OLAY GÜNLÜĞÜ"]
        if report["windows_events_error"]:
            lines.append("Olay günlükleri okunamadı: " + report["windows_events_error"])
        else:
            lines.append(f"Son 24 saatte bulunan kritik/hata olayı: {len(report['windows_events'])}")
            if not report["windows_events"]:
                lines.append("Bu filtrede olay bulunamadı. Bu, sistemde hiç sorun olmadığı anlamına gelmez.")
        lines += [
            "",
            "Not: Bu sürüm teşhis yapar; hiçbir Windows ayarını değiştirmez ve onarım komutu çalıştırmaz."
        ]
        self._append(self.overview_text, "\n".join(lines))

        for row in self.process_tree.get_children():
            self.process_tree.delete(row)
        for item in report["top_memory_processes"]:
            self.process_tree.insert(
                "", "end",
                values=(
                    item["name"], item["pid"],
                    f"{item['cpu_percent']:.1f}",
                    human_bytes(item["memory_bytes"])
                )
            )

        for row in self.event_tree.get_children():
            self.event_tree.delete(row)
        for item in report["windows_events"]:
            self.event_tree.insert(
                "", "end",
                values=(item["time"], item["id"], item["provider"],
                        item["level"], item["message"][:180])
            )

        self.notebook.select(self.overview_tab)

    def start_ai(self):
        if not self.report:
            messagebox.showwarning("Önce tarama", "Önce tam sistem taraması yap.")
            return
        if not Groq:
            messagebox.showerror(
                "Groq paketi eksik",
                "PowerShell'de şu komutu çalıştır:\npython -m pip install groq"
            )
            return
        if not os.getenv("GROQ_API_KEY"):
            messagebox.showwarning(
                "API anahtarı bulunamadı",
                "GROQ_API_KEY ortam değişkeni tanımlı değil.\n"
                "PowerShell: setx GROQ_API_KEY \"API_ANAHTARIN\"\n"
                "Sonra uygulamayı tamamen kapatıp yeniden aç."
            )
            return

        consent = messagebox.askyesno(
            "Groq'a veri gönderilecek",
            "AI analizi için sistem özeti, çalışan işlem adları/kullanım değerleri "
            "ve son 24 saatteki en fazla 30 Windows System hata/critical olayının "
            "mesajları Groq API'ye gönderilecek.\n\n"
            "Bu bilgiler bilgisayarından çıkar. Devam etmek istiyor musun?"
        )
        if not consent:
            return
        self._start_worker(self._analyze_with_groq)

    def _analyze_with_groq(self):
        try:
            self.events.put(("status", ("GROQ AI ANALİZ EDİYOR...", YELLOW)))
            model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
            client = Groq(api_key=os.getenv("GROQ_API_KEY"))

            # Keep the payload compact and avoid sending full command lines or file contents.
            compact = {
                "system": self.report["system"],
                "top_memory_processes": self.report["top_memory_processes"],
                "top_cpu_processes": self.report["top_cpu_processes"],
                "windows_events": self.report["windows_events"][:20],
                "windows_events_error": self.report["windows_events_error"],
                "advanced_hardware": getattr(self, "advanced_report", None)
            }
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Sen HUNHAX PC DOKTORU AI adlı Windows teşhis asistanısın. "
                            "Yalnızca verilen rapora dayan; kanıt olmayan arızayı kesinmiş gibi sunma. "
                            "CPU/RAM anlık ölçümlerinin tek başına arıza kanıtı olmadığını, disk doluluk "
                            "oranının fiziksel disk sağlığı olmadığını belirt. Bu sürüm sadece teşhis yapar. "
                            "advanced_hardware.TPMStatus NOT_PRESENT ise TPM bulunmamasını arıza, kritik/yüksek "
                            "risk veya onarım gereksinimi olarak sınıflandırma; TPM-WMI/TPM sertifika olaylarını "
                            "bu cihaz için beklenen/ilgili olmayan bilgi olarak değerlendir ve çözüm adımı üretme. "
                            "TPM durumu UNKNOWN ise yok diye varsayma; yalnızca doğrulanamadığını söyle. "
                            "TPM 2.0 sürümü doğrulanmadıysa TPM 2.0 varmış gibi konuşma. Secure Boot, TPM'den "
                            "ayrı bir özelliktir; TPM yok diye Secure Boot hakkında çıkarım yapma. "
                            "Yanıtını SADECE geçerli JSON olarak üret, markdown veya tablo kullanma. "
                            "Şu şemayı kullan: {\"summary\":\"kısa genel değerlendirme\","
                            "\"findings\":[{\"category\":\"CPU/RAM/Disk/Windows/Donanım/Güvenlik\","
                            "\"title\":\"bulgu başlığı\",\"severity\":\"Kritik/Yüksek/Orta/Düşük/Bilgi\","
                            "\"evidence\":\"rapordaki kanıt\",\"possible_causes\":[\"olası neden\"],"
                            "\"safe_checks\":[\"zararsız kontrol adımı\"],"
                            "\"repair_required\":true}],\"next_steps\":[\"öncelikli sonraki adım\"]}. "
                            "Her bulguyu ayrı kayıt yap. Veri yoksa boş liste kullan. Komut çalıştırma, "
                            "dosya silme, servis kapatma veya kayıt defteri değişikliği önermeden önce riskleri açıkla."
                        )
                    },
                    {
                        "role": "user",
                        "content": "Aşağıdaki salt okunur sistem raporunu analiz et:\n"
                                   + json.dumps(compact, ensure_ascii=False, default=str)
                    }
                ],
                max_completion_tokens=1800
            )
            answer = response.choices[0].message.content or "AI yanıt üretmedi."
            self.events.put(("ai_done", (answer, model)))
        except Exception as exc:
            self.events.put(("error", f"Groq analiz hatası: {exc}"))
            self.events.put(("busy", False))

    def _configure_ai_text_styles(self):
        self.ai_text.tag_configure("title", foreground=CYAN, font=("Segoe UI", 15, "bold"), spacing3=8)
        self.ai_text.tag_configure("section", foreground=GREEN, font=("Segoe UI", 11, "bold"), spacing1=10, spacing3=5)
        self.ai_text.tag_configure("normal", foreground=TEXT, font=("Segoe UI", 10))
        self.ai_text.tag_configure("muted", foreground=MUTED, font=("Segoe UI", 9))
        self.ai_text.tag_configure("critical", foreground="#ff5268", font=("Segoe UI", 10, "bold"))
        self.ai_text.tag_configure("high", foreground="#ff9955", font=("Segoe UI", 10, "bold"))
        self.ai_text.tag_configure("medium", foreground=YELLOW, font=("Segoe UI", 10, "bold"))
        self.ai_text.tag_configure("low", foreground=GREEN, font=("Segoe UI", 10, "bold"))
        self.ai_text.tag_configure("info", foreground=CYAN, font=("Segoe UI", 10, "bold"))
        self.ai_text.tag_configure("card", lmargin1=12, lmargin2=12, rmargin=10, spacing1=3, spacing3=7)

    def _insert_ai_line(self, text, tag="normal"):
        self.ai_text.insert("end", text + "\n", tag)

    def _render_ai_report(self, answer, model):
        self._clear(self.ai_text)
        self._insert_ai_line("HUNHAX AI TEŞHİS RAPORU", "title")
        self._insert_ai_line(f"Model: {model}  |  {datetime.now().strftime('%d.%m.%Y %H:%M')}", "muted")
        self._insert_ai_line("ÖNEMLİ: Bu analiz öneridir; bu sürüm bilgisayarında onarım yapmaz.", "muted")
        self._insert_ai_line("", "normal")

        data = None
        try:
            cleaned = answer.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\n", 1)[-1]
                if cleaned.endswith("```"):
                    cleaned = cleaned[:-3]
            data = json.loads(cleaned)
        except Exception:
            data = None

        if not isinstance(data, dict):
            # Readable fallback for older model replies that are not JSON.
            for line in answer.splitlines():
                stripped = line.strip()
                if not stripped:
                    self._insert_ai_line("", "normal")
                elif stripped.startswith("#") or stripped.startswith("##"):
                    self._insert_ai_line(stripped.lstrip("# ").upper(), "section")
                elif "**Kritik" in stripped or "**Yüksek" in stripped:
                    self._insert_ai_line(stripped.replace("**", ""), "high")
                else:
                    self._insert_ai_line(stripped.replace("**", ""), "normal")
            self._insert_ai_line("", "normal")
            self._insert_ai_line("Not: Daha düzenli renkli rapor için sonraki AI analizinde yapılandırılmış çıktı kullanılacak.", "muted")
            return

        self._insert_ai_line("GENEL DEĞERLENDİRME", "section")
        self._insert_ai_line(str(data.get("summary", "Genel değerlendirme verilmedi.")), "normal")

        findings = data.get("findings", [])
        if not isinstance(findings, list):
            findings = []
        self._insert_ai_line("BULGULAR VE KATEGORİLER", "section")
        if not findings:
            self._insert_ai_line("Belirtilen raporda sınıflandırılabilir bir bulgu bildirilmedi.", "normal")

        severity_tags = {"kritik": "critical", "yüksek": "high", "orta": "medium", "düşük": "low", "bilgi": "info"}
        for index, item in enumerate(findings, 1):
            if not isinstance(item, dict):
                continue
            severity = str(item.get("severity", "Bilgi"))
            tag = severity_tags.get(severity.casefold(), "info")
            category = str(item.get("category", "Genel"))
            title = str(item.get("title", f"Bulgu {index}"))
            self._insert_ai_line(f"{index}.  {category.upper()}  •  {title}", "section")
            self._insert_ai_line(f"ÖNEM: {severity.upper()}", tag)
            self._insert_ai_line("KANIT", "muted")
            self._insert_ai_line(str(item.get("evidence", "Raporda açık kanıt belirtilmedi.")), "normal")
            causes = item.get("possible_causes", [])
            if isinstance(causes, list) and causes:
                self._insert_ai_line("OLASI NEDENLER", "muted")
                for cause in causes:
                    self._insert_ai_line("• " + str(cause), "normal")
            checks = item.get("safe_checks", [])
            if isinstance(checks, list) and checks:
                self._insert_ai_line("GÜVENLİ KONTROLLER", "muted")
                for step_no, check in enumerate(checks, 1):
                    self._insert_ai_line(f"{step_no}) {check}", "normal")
            self._insert_ai_line("", "normal")

        steps = data.get("next_steps", [])
        if isinstance(steps, list) and steps:
            self._insert_ai_line("ÖNCELİKLİ SONRAKİ ADIMLAR", "section")
            for index, step in enumerate(steps, 1):
                self._insert_ai_line(f"{index}) {step}", "normal")

    def _on_ai_done(self, payload):
        answer, model = payload
        self.events.put(("busy", False))
        self._set_status(f"AI ANALİZİ TAMAMLANDI — {model}", GREEN)
        self._render_ai_report(answer, model)
        self.notebook.select(self.ai_tab)

    def start_advanced_scan(self):
        from advanced_diagnostics import collect_advanced
        self.advanced_button.config(state="disabled", text="KONTROL EDİLİYOR...")
        self._set_status("TPM / SECURE BOOT / DİSK / WINDOWS KONTROL EDİLİYOR...", YELLOW)
        def worker():
            try:
                result = collect_advanced()
                self.root.after(0, lambda: self._show_advanced_result(result))
            except Exception as exc:
                self.root.after(0, lambda: messagebox.showerror("Gelişmiş kontrol hatası", str(exc)))
            finally:
                self.root.after(0, lambda: self.advanced_button.config(state="normal", text="GELİŞMİŞ DONANIM / WINDOWS"))
        threading.Thread(target=worker, daemon=True).start()

    def _show_advanced_result(self, data):
        self.advanced_report = data
        win = tk.Toplevel(self.root)
        win.title("HUNHAX | Gelişmiş Donanım ve Windows Teşhisi")
        win.geometry("900x700")
        win.configure(bg=BG)
        tk.Label(win, text="GELİŞMİŞ SİSTEM TEŞHİSİ", bg=BG, fg=TEXT,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=20, pady=(18, 4))
        tk.Label(win, text="Salt okunur kontrol • Hiçbir ayar değiştirilmedi", bg=BG, fg=GREEN,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=20, pady=(0, 12))
        box = tk.Text(win, bg=PANEL, fg=TEXT, insertbackground=TEXT, wrap="word",
                      font=("Segoe UI", 10), relief="flat", padx=16, pady=14)
        box.pack(fill="both", expand=True, padx=18, pady=(0, 18))
        for tag, color in [("good", GREEN), ("warn", YELLOW), ("bad", RED), ("head", CYAN), ("muted", MUTED)]:
            box.tag_configure(tag, foreground=color, font=("Segoe UI", 10, "bold"))
        def line(title, value, tag="muted"):
            box.insert("end", title + " ", "head")
            box.insert("end", str(value) + "\n", tag)
        line("Kontrol zamanı:", data.get("checked_at", "—"))
        box.insert("end", "\nSECURE BOOT\n", "head")
        sb = data.get("SecureBoot")
        if sb is True: line("Durum:", "Etkin", "good")
        elif sb is False: line("Durum:", "Devre dışı", "warn")
        else: line("Durum:", "Okunamadı / UEFI olmayan sistem veya izin kısıtı", "warn")
        if data.get("SecureBootError"): line("Ayrıntı:", data["SecureBootError"])
        box.insert("end", "\nTPM\n", "head")
        t = data.get("TPM")
        tpm_status = data.get("TPMStatus", "UNKNOWN")
        if tpm_status == "NOT_PRESENT" or (t and t.get("Present") is False):
            line("Durum:", "TPM donanımı algılanmadı. Bu bir arıza değildir; bilgilendirme.", "muted")
            line("TPM 2.0:", "Mevcut değil / algılanmadı", "muted")
        elif t:
            for key, label in [("Present", "Mevcut"), ("Ready", "Hazır"), ("Enabled", "Etkin"), ("Activated", "Aktif")]:
                val = t.get(key)
                line(label + ":", "Evet" if val is True else "Hayır" if val is False else "Bilinmiyor", "good" if val is True else "warn")
            line("TPM sürümü:", t.get("SpecVersion") or "Sürüm doğrulanamadı", "muted")
            line("Üretici:", t.get("Manufacturer") or "Belirtilmemiş")
        else:
            line("Durum:", "TPM durumu doğrulanamadı: " + data.get("TPMError", "bilgi alınamadı"), "warn")
        box.insert("end", "\nBIOS / UEFI BİLGİSİ\n", "head")
        bios = data.get("BIOS") or {}
        line("Üretici:", bios.get("Manufacturer", data.get("BIOSError", "Bilinmiyor")))
        line("Sürüm:", bios.get("Version", "Bilinmiyor"))
        line("Tarih:", bios.get("ReleaseDate", "Bilinmiyor"))
        box.insert("end", "\nSSD / HDD SAĞLIK BİLGİSİ\n", "head")
        disks = data.get("PhysicalDisks") or []
        if disks:
            for d in disks:
                health = d.get("HealthStatus", "Bilinmiyor")
                tag = "good" if str(health).lower() == "healthy" else "warn"
                line(d.get("FriendlyName", "Disk"), f"{health} | {d.get('OperationalStatus')} | {d.get('MediaType')} | {round((d.get('Size') or 0)/1024**3,1)} GB", tag)
        else:
            line("Disk bilgisi:", data.get("PhysicalDiskError", "Windows bu disk için sağlık verisi sunmadı."), "warn")
        counters = data.get("StorageCounters") or []
        if counters:
            for i, c in enumerate(counters, 1):
                line(f"Sürücü sayaçları {i}:", json.dumps(c, ensure_ascii=False))
        else:
            line("SMART / güvenilirlik sayaçları:", "Sürücü veya denetleyici desteklemiyor olabilir; veri alınamadı.", "warn")
        box.insert("end", "\nWINDOWS UPDATE\n", "head")
        wu = data.get("WindowsUpdateService")
        if wu: line("Servis:", f"{wu.get('Status')} | Başlangıç: {wu.get('StartType')}", "good" if wu.get("Status") == "Running" else "warn")
        else: line("Servis:", data.get("WindowsUpdateServiceError", "Bilgi alınamadı"), "warn")
        box.insert("end", "\nSON YÜKLENEN GÜNCELLEMELER\n", "head")
        for u in data.get("RecentUpdates", []):
            line(u.get("HotFixID", "KB"), f"{u.get('Description')} | {u.get('InstalledOn')}")
        if data.get("RecentUpdatesError"): line("Güncelleme listesi:", data["RecentUpdatesError"], "warn")
        box.insert("end", "\nÖNEMLİ NOTLAR\n", "head")
        box.insert("end", "• Disk doluluk oranı fiziksel disk sağlığı değildir.\n• SMART sayaçları her cihazda sunulmayabilir.\n• Secure Boot sorgusunun başarısız olması tek başına Secure Boot kapalı demek değildir.\n• BIOS sürümünün güncel olup olmadığı bu kontrolle doğrulanmaz.\n• Bu sürüm BIOS/TPM/Windows ayarlarını değiştirmez ve onarım yapmaz.\n", "muted")
        box.configure(state="disabled")
        self._set_status("GELİŞMİŞ KONTROLLER TAMAMLANDI", GREEN)

    def save_report(self):
        if not self.report:
            messagebox.showinfo("Rapor yok", "Önce sistem taraması yap.")
            return
        default_name = "hunhax_teshis_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".json"
        path = filedialog.asksaveasfilename(
            title="Teşhis raporunu kaydet",
            initialdir=str(REPORT_DIR),
            initialfile=default_name,
            defaultextension=".json",
            filetypes=[("JSON raporu", "*.json")]
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as file:
                json.dump(self.report, file, ensure_ascii=False, indent=2, default=str)
            messagebox.showinfo("Kaydedildi", f"Rapor kaydedildi:\n{path}")
        except Exception as exc:
            messagebox.showerror("Kayıt hatası", str(exc))

    def open_jarvis(self):
        try:
            from jarvis import JarvisWindow
            JarvisWindow(self.root)
        except Exception as exc:
            messagebox.showerror("JARVIS açılamadı", str(exc))

    def open_optimizer(self):
        try:
            from optimizer import OptimizerWindow
            OptimizerWindow(self.root)
        except Exception as exc:
            messagebox.showerror("Optimizasyon açılamadı", str(exc))

    def open_update_center(self):
        from updater.ui import open_update_center
        open_update_center(self.root, APP_DIR)

    def open_voice_chat(self):
        try:
            from voice_chat import GeminiVoiceChat
            GeminiVoiceChat(self.root)
        except Exception as exc:
            messagebox.showerror("Karaoğlan sesli asistan başlatılamadı", str(exc))

    def show_system_controls(self):
        """Safe Windows controls: current-user startup and confirmed power actions."""
        import tkinter as tk
        from tkinter import messagebox
        from system_controls import set_startup, startup_enabled, request_power_action

        win = tk.Toplevel(self.root)
        win.title("HUNHAX - Sistem Kontrolü")
        win.geometry("620x500")
        win.configure(bg=BG)
        tk.Label(win, text="SİSTEM KONTROL MERKEZİ", bg=BG, fg=CYAN,
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", padx=22, pady=(20, 8))
        tk.Label(win, text="Başlangıç ve güç işlemleri yalnızca senin onayınla uygulanır.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=22, pady=(0, 15))

        startup_var = tk.BooleanVar(value=startup_enabled())
        def toggle_startup():
            try:
                set_startup(startup_var.get())
                messagebox.showinfo("Başlangıç ayarı", "Windows başlangıç ayarı güncellendi.", parent=win)
            except Exception as exc:
                startup_var.set(startup_enabled())
                messagebox.showerror("Ayar değiştirilemedi", str(exc), parent=win)
        tk.Checkbutton(win, text="Windows açıldığında HUNHAX otomatik başlasın",
                       variable=startup_var, command=toggle_startup, bg=BG, fg=TEXT,
                       selectcolor=PANEL, activebackground=BG, activeforeground=TEXT,
                       font=("Segoe UI", 10)).pack(anchor="w", padx=22, pady=12)

        tk.Label(win, text="BİLGİSAYAR GÜÇ KONTROLÜ", bg=BG, fg=CYAN,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=22, pady=(18, 8))
        actions = [("Uyku Modu", "sleep"), ("Hazırda Beklet", "hibernate"),
                   ("Yeniden Başlat", "restart"), ("Bilgisayarı Kapat", "shutdown")]
        for label, action in actions:
            tk.Button(win, text=label, command=lambda a=action: request_power_action(a, win),
                      bg=PANEL_ALT, fg=TEXT, activebackground="#24506a", relief="flat",
                      font=("Segoe UI", 10, "bold"), padx=14, pady=9, cursor="hand2").pack(fill="x", padx=22, pady=4)

        tk.Label(win, text="Not: Tamamen kapalı bilgisayarı açmak yazılımla tek başına mümkün değildir.\n"
                 "Wake-on-LAN veya BIOS/UEFI zamanlayıcı desteği gerekir.",
                 bg=BG, fg=YELLOW, font=("Segoe UI", 9), justify="left").pack(anchor="w", padx=22, pady=16)

    def show_dashboard(self):
        self.notebook.select(self.overview_tab)

    def show_diagnostics(self):
        self.notebook.select(self.process_tab)

    def show_ai(self):
        self.notebook.select(self.ai_tab)

    def show_reports(self):
        self.save_report()


def main():
    if sys.platform != "win32":
        print("HUNHAX PC DOKTORU bu sürümde Windows için tasarlanmıştır.")
    root = tk.Tk()
    HunHaxDoctor(root)
    root.mainloop()


if __name__ == "__main__":
    main()
