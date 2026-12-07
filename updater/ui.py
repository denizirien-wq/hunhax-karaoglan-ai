"""KARAOĞLAN GitHub release checker.

Checks public GitHub Releases without requiring a token. It never installs or
replaces files automatically; the user opens the verified release page.
"""
import json
import threading
import urllib.request
import webbrowser
import tkinter as tk
from tkinter import messagebox

REPOSITORY = "denizirien-wq/hunhax-karaoglan-ai"
RELEASE_API = f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
COMMITS_API = f"https://api.github.com/repos/{REPOSITORY}/commits/main"


def _version_tuple(value):
    parts = []
    for item in str(value).strip().lstrip("vV").split("."):
        digits = "".join(ch for ch in item if ch.isdigit())
        parts.append(int(digits or 0))
    return tuple((parts + [0, 0, 0])[:3])


def open_update_center(parent, app_dir, current_version="0.6.0"):
    win = tk.Toplevel(parent)
    win.title("KARAOĞLAN | Güncelleme Merkezi")
    win.geometry("720x540")
    win.configure(bg="#0d151d")
    win.transient(parent)

    title = tk.Label(win, text="KARAOĞLAN GÜNCELLEME MERKEZİ",
                     bg="#0d151d", fg="#00d9f5",
                     font=("Segoe UI", 17, "bold"))
    title.pack(anchor="w", padx=22, pady=(20, 8))
    status = tk.Label(win, text="GitHub sürümü kontrol ediliyor...",
                      bg="#0d151d", fg="#ffc857",
                      font=("Segoe UI", 10))
    status.pack(anchor="w", padx=22, pady=(0, 12))
    details = tk.Text(win, bg="#192936", fg="#eaf2f7",
                      insertbackground="#eaf2f7", wrap="word",
                      relief="flat", font=("Segoe UI", 10),
                      padx=14, pady=12)
    details.pack(fill="both", expand=True, padx=20, pady=(0, 14))
    details.insert("end", f"Kurulu sürüm: {current_version}\n\n")
    details.insert("end", "Güvenlik: Bu merkez dosyaları kendi kendine değiştirmez. "
                          "Önce GitHub sürümünü ve yayın notlarını gösterir.\n")
    details.configure(state="disabled")

    actions = tk.Frame(win, bg="#0d151d")
    actions.pack(fill="x", padx=20, pady=(0, 18))
    release_url = {"value": f"https://github.com/{REPOSITORY}/releases"}

    def show_result(data):
        latest = data.get("tag_name", "bilinmiyor")
        body = data.get("body") or "Bu sürüm için yayın notu eklenmemiş."
        is_new = _version_tuple(latest) > _version_tuple(current_version)
        status.config(text=("YENİ SÜRÜM VAR: " + latest) if is_new
                      else "GÜNCELSİN — En son yayınlanan sürüm kurulu.",
                      fg="#00e69a" if not is_new else "#ffc857")
        details.configure(state="normal")
        details.delete("1.0", "end")
        details.insert("end", f"Kurulu sürüm: {current_version}\n")
        details.insert("end", f"GitHub sürümü: {latest}\n")
        details.insert("end", f"Yayın tarihi: {data.get('published_at', 'Bilinmiyor')}\n\n")
        details.insert("end", "YAYIN NOTLARI\n" + body + "\n\n")
        details.insert("end", "İndirme sayfası: " + release_url["value"])
        details.configure(state="disabled")

    def check():
        def worker():
            try:
                request = urllib.request.Request(
                    RELEASE_API,
                    headers={"Accept": "application/vnd.github+json",
                             "User-Agent": "Karaoglan-Update-Checker"}
                )
                with urllib.request.urlopen(request, timeout=15) as response:
                    data = json.loads(response.read().decode("utf-8"))
                url = data.get("html_url") or release_url["value"]
                release_url["value"] = url
                win.after(0, lambda: show_result(data))
            except Exception as exc:
                # A repository with no published GitHub Release returns HTTP 404
                # from /releases/latest. Fall back to the latest main-branch commit
                # so the update center explains the situation instead of showing
                # a misleading connection error.
                if getattr(exc, "code", None) == 404:
                    try:
                        request = urllib.request.Request(
                            COMMITS_API,
                            headers={"Accept": "application/vnd.github+json",
                                     "User-Agent": "Karaoglan-Update-Checker"}
                        )
                        with urllib.request.urlopen(request, timeout=15) as response:
                            commit = json.loads(response.read().decode("utf-8"))
                        commit_data = commit.get("commit", {})
                        message = (commit_data.get("message") or "Commit açıklaması yok").splitlines()[0]
                        sha = (commit.get("sha") or "")[:12]
                        date = (commit_data.get("committer", {}).get("date") or "Bilinmiyor")
                        def show_no_release():
                            status.config(
                                text="GitHub bağlantısı çalışıyor; henüz yayınlanmış Release yok.",
                                fg="#ffc857")
                            details.configure(state="normal")
                            details.delete("1.0", "end")
                            details.insert("end", f"Kurulu sürüm: {current_version}\\n")
                            details.insert("end", "GitHub Releases: Henüz yayın yok.\\n")
                            details.insert("end", f"Son main commit: {sha}\\nTarih: {date}\\nAçıklama: {message}\\n\\n")
                            details.insert("end", "Bu nedenle otomatik sürüm paketi indirilemiyor. Kaynak kodu GitHub deposundan güncelleyebilirsin.")
                            details.configure(state="disabled")
                            release_url["value"] = f"https://github.com/{REPOSITORY}"
                        win.after(0, show_no_release)
                        return
                    except Exception as fallback_exc:
                        exc = fallback_exc
                error_text = str(exc)[:180]
                win.after(0, lambda error=error_text: status.config(
                    text="Güncelleme kontrol edilemedi: " + error,
                    fg="#ff657a"))
        threading.Thread(target=worker, daemon=True).start()

    tk.Button(actions, text="TEKRAR KONTROL ET", command=check,
              bg="#213543", fg="#eaf2f7", relief="flat",
              padx=14, pady=9).pack(side="left")
    tk.Button(actions, text="GITHUB YAYINLARINI AÇ",
              command=lambda: webbrowser.open(release_url["value"]),
              bg="#00d9f5", fg="#0d151d", relief="flat",
              padx=14, pady=9).pack(side="right")
    check()
    return win
