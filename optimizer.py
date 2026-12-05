"""HUNHAX PC DOKTORU AI - Safe, user-controlled optimizer.
No registry cleaning, service disabling, driver changes, forced kills or arbitrary commands.
"""
import os
import time
import threading
import tkinter as tk
from tkinter import ttk, messagebox
import psutil

BG = "#0d151d"
PANEL = "#192936"
PANEL_ALT = "#213543"
CYAN = "#00d9f5"
GREEN = "#00e69a"
TEXT = "#eaf2f7"
MUTED = "#91a6b5"
YELLOW = "#ffc857"
RED = "#ff657a"

# Processes that must never be offered for closure by this tool.
PROTECTED = {
    "system", "system idle process", "registry", "smss.exe", "csrss.exe",
    "wininit.exe", "winlogon.exe", "services.exe", "lsass.exe",
    "svchost.exe", "fontdrvhost.exe", "dwm.exe", "explorer.exe",
    "spoolsv.exe", "audiodg.exe", "runtimebroker.exe", "securityhealthservice.exe",
    "msmpeng.exe", "nissrv.exe", "taskhostw.exe", "sihost.exe",
    "ctfmon.exe", "conhost.exe", "winlogon.exe"
}

def _safe_name(proc):
    try:
        return (proc.info.get("name") or "").lower()
    except Exception:
        return ""

class OptimizerWindow:
    def __init__(self, parent):
        self.win = tk.Toplevel(parent)
        self.win.title("HUNHAX - Akıllı Optimizasyon")
        self.win.geometry("920x650")
        self.win.configure(bg=BG)
        self.win.minsize(760, 520)
        self.rows = {}
        self.scanning = False

        tk.Label(self.win, text="AKILLI SİSTEM OPTİMİZASYONU",
                 bg=BG, fg=CYAN, font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=20, pady=(18, 4))
        tk.Label(self.win, text="Önce ölçer ve önerir. Uygulamaları yalnızca sen seçip onaylarsan kapatır.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=20, pady=(0, 12))

        cards = tk.Frame(self.win, bg=BG)
        cards.pack(fill="x", padx=16)
        self.cpu = self._card(cards, "CPU")
        self.ram = self._card(cards, "RAM")
        self.avail = self._card(cards, "KULLANILABİLİR RAM")

        bar = tk.Frame(self.win, bg=BG)
        bar.pack(fill="x", padx=20, pady=12)
        tk.Button(bar, text="ŞİMDİ ANALİZ ET", command=self.refresh,
                  bg=CYAN, fg=BG, relief="flat", padx=14, pady=9,
                  font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 8))
        tk.Button(bar, text="SEÇİLİ UYGULAMAYI KAPAT", command=self.close_selected,
                  bg="#a64b55", fg="white", relief="flat", padx=14, pady=9,
                  font=("Segoe UI", 9, "bold")).pack(side="left", padx=8)
        tk.Button(bar, text="GEÇİCİ DOSYALARI İNCELE", command=self.review_temp,
                  bg=PANEL_ALT, fg=TEXT, relief="flat", padx=14, pady=9,
                  font=("Segoe UI", 9, "bold")).pack(side="left", padx=8)

        frame = tk.Frame(self.win, bg=PANEL)
        frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        cols = ("name", "pid", "cpu", "memory", "status")
        self.tree = ttk.Treeview(frame, columns=cols, show="headings", height=14)
        for col, title, width in [
            ("name", "UYGULAMA / İŞLEM", 260), ("pid", "PID", 80),
            ("cpu", "CPU %", 100), ("memory", "RAM", 130),
            ("status", "DURUM", 220)
        ]:
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width, anchor="w")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.advice = tk.Text(self.win, height=5, bg=PANEL, fg=TEXT,
                              insertbackground=TEXT, relief="flat",
                              font=("Segoe UI", 9), wrap="word")
        self.advice.pack(fill="x", padx=20, pady=(0, 16))
        self._say("Hazır. Analiz için 'ŞİMDİ ANALİZ ET' düğmesine bas.")
        self.win.after(500, self.refresh)

    def _card(self, parent, title):
        box = tk.Frame(parent, bg=PANEL, padx=18, pady=10)
        box.pack(side="left", fill="x", expand=True, padx=(0, 10))
        tk.Label(box, text=title, bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack()
        value = tk.Label(box, text="—", bg=PANEL, fg=CYAN,
                         font=("Segoe UI", 20, "bold"))
        value.pack(pady=(5, 0))
        return value

    def _say(self, text):
        self.advice.delete("1.0", "end")
        self.advice.insert("end", text)

    def refresh(self):
        if self.scanning:
            return
        self.scanning = True
        self._say("İşlemler ölçülüyor... CPU örneklemesi kısa sürebilir.")
        threading.Thread(target=self._collect, daemon=True).start()

    def _collect(self):
        try:
            cpu = psutil.cpu_percent(interval=0.35)
            vm = psutil.virtual_memory()
            items = []
            for p in psutil.process_iter(["pid", "name", "memory_info"]):
                try:
                    p.cpu_percent(None)
                    items.append(p)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            time.sleep(0.45)
            rows = []
            for p in items:
                try:
                    info = p.as_dict(attrs=["pid", "name", "memory_info"])
                    cpu_pct = p.cpu_percent(None)
                    mem = info["memory_info"].rss if info.get("memory_info") else 0
                    if mem > 25 * 1024 * 1024 or cpu_pct >= 1:
                        name = info.get("name") or "Bilinmeyen"
                        protected = name.lower() in PROTECTED or info["pid"] in (0, 4, os.getpid())
                        state = "KORUMALI - kapatılamaz" if protected else "Kullanıcı onayı gerekir"
                        rows.append((name, info["pid"], cpu_pct, mem, state, protected))
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
            rows.sort(key=lambda x: x[3], reverse=True)
            self.win.after(0, lambda: self._display(cpu, vm, rows))
        except Exception as exc:
            self.win.after(0, lambda: self._failed(str(exc)))
        finally:
            self.scanning = False

    def _failed(self, message):
        self._say("Analiz başarısız: " + message)

    def _display(self, cpu, vm, rows):
        self.cpu.config(text=f"{cpu:.1f}%")
        self.ram.config(text=f"{vm.percent:.1f}%")
        self.avail.config(text=f"{vm.available / (1024**3):.1f} GB")
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.rows.clear()
        for name, pid, cpu_pct, mem, status, protected in rows[:40]:
            iid = self.tree.insert("", "end", values=(
                name, pid, f"{cpu_pct:.1f}", f"{mem / (1024**2):.0f} MB", status
            ))
            self.rows[iid] = {"pid": pid, "name": name, "protected": protected}
        if vm.percent >= 90:
            note = "KRİTİK RAM baskısı. Önce listede en çok RAM kullanan uygulamaları incele. Windows sistem işlemlerini kapatma."
        elif vm.percent >= 80:
            note = "RAM kullanımı yüksek. En çok bellek kullanan kullanıcı uygulamalarını kapatmayı düşünebilirsin."
        elif cpu >= 80:
            note = "CPU kullanımı yüksek. CPU sütununa göre sıralayıp yoğun uygulamayı belirle."
        else:
            note = "Kaynak kullanımı şu an kritik görünmüyor. Gereksiz uygulamaları sırf RAM boşaltmak için kapatmak gerekli değil."
        self._say(f"Analiz tamamlandı. CPU: {cpu:.1f}% | RAM: {vm.percent:.1f}% | Kullanılabilir RAM: {vm.available/(1024**3):.1f} GB\n{note}\nNot: RAM boşaltıcı/registry temizleyici kullanılmaz; Windows'un bellek yönetimi korunur.")

    def close_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Seçim gerekli", "Listeden kapatmak istediğin kullanıcı uygulamasını seç.", parent=self.win)
            return
        row = self.rows.get(sel[0])
        if not row or row["protected"]:
            messagebox.showwarning("Korunan işlem", "Bu işlem güvenlik nedeniyle kapatılamaz.", parent=self.win)
            return
        pid, name = row["pid"], row["name"]
        if not messagebox.askyesno("Uygulamayı kapat", 
                f"{name} (PID {pid}) normal şekilde kapatılmaya çalışılacak.\n\n"
                "Kaydedilmemiş çalışmalar kaybolabilir. Devam edilsin mi?", parent=self.win):
            return
        try:
            proc = psutil.Process(pid)
            if proc.name().lower() != name.lower():
                raise RuntimeError("İşlem kimliği değişmiş. Yeniden analiz et.")
            if proc.pid in (0, 4, os.getpid()) or proc.name().lower() in PROTECTED:
                raise RuntimeError("Bu Windows işlemi koruma altında.")
            proc.terminate()  # graceful request only; no kill() fallback
            self._say(f"{name} için normal kapatma isteği gönderildi. Zorla sonlandırma yapılmadı.")
            self.win.after(1200, self.refresh)
        except psutil.AccessDenied:
            messagebox.showerror("İzin yok", "Windows bu uygulamanın kapatılmasına izin vermedi.", parent=self.win)
        except psutil.NoSuchProcess:
            self._say("Uygulama zaten kapanmış.")
        except Exception as exc:
            messagebox.showerror("Kapatılamadı", str(exc), parent=self.win)

    def review_temp(self):
        temp_dirs = [os.environ.get("TEMP"), os.environ.get("TMP")]
        candidates = []
        cutoff = time.time() - 14 * 24 * 60 * 60
        for folder in dict.fromkeys(x for x in temp_dirs if x):
            root = os.path.abspath(folder)
            if not os.path.isdir(root):
                continue
            for base, dirs, files in os.walk(root):
                dirs[:] = [d for d in dirs if not os.path.islink(os.path.join(base, d))]
                for filename in files:
                    path = os.path.join(base, filename)
                    try:
                        if not os.path.islink(path) and os.path.getmtime(path) < cutoff:
                            candidates.append(path)
                    except OSError:
                        pass
        total = 0
        for path in candidates:
            try:
                total += os.path.getsize(path)
            except OSError:
                pass
        if not candidates:
            messagebox.showinfo("Geçici dosyalar", "14 günden eski silinebilir geçici dosya bulunamadı.", parent=self.win)
            return
        if not messagebox.askyesno("Temizlik onayı",
                f"14 günden eski {len(candidates)} geçici dosya bulundu.\n"
                f"Tahmini alan: {total/(1024**2):.1f} MB\n\n"
                "Yalnızca erişilebilen dosyalar silinecek. Kilitli dosyalar atlanacak. Devam edilsin mi?",
                parent=self.win):
            return
        deleted = 0
        freed = 0
        for path in candidates:
            try:
                size = os.path.getsize(path)
                os.remove(path)
                deleted += 1
                freed += size
            except OSError:
                continue
        messagebox.showinfo("Temizlik tamamlandı",
            f"Silinen dosya: {deleted}\nBoşaltılan alan: {freed/(1024**2):.1f} MB",
            parent=self.win)
        self.refresh()
