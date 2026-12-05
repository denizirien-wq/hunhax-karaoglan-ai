"""HUNHAX PC DOKTORU - limited, explicit Windows controls."""
import os
import sys
import subprocess

RUN_KEY = r"Software\\Microsoft\\Windows\\CurrentVersion\\Run"
VALUE_NAME = "HUNHAX_PC_DOKTORU"


def _startup_command():
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    script = os.path.abspath(os.path.join(os.path.dirname(__file__), "main.py"))
    return f'"{sys.executable}" "{script}"'


def startup_enabled():
    if sys.platform != "win32":
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            winreg.QueryValueEx(key, VALUE_NAME)
        return True
    except (OSError, ImportError):
        return False


def set_startup(enabled: bool):
    if sys.platform != "win32":
        raise RuntimeError("Otomatik başlatma yalnızca Windows'ta kullanılabilir.")
    import winreg
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
        if enabled:
            winreg.SetValueEx(key, VALUE_NAME, 0, winreg.REG_SZ, _startup_command())
        else:
            try:
                winreg.DeleteValue(key, VALUE_NAME)
            except FileNotFoundError:
                pass


def request_power_action(action: str, parent=None):
    """Execute only fixed, enumerated actions after a confirmation dialog."""
    import tkinter.messagebox as mb
    if sys.platform != "win32":
        mb.showerror("Desteklenmiyor", "Bu işlem yalnızca Windows'ta kullanılabilir.", parent=parent)
        return
    commands = {
        "sleep": ["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"],
        "hibernate": ["shutdown.exe", "/h"],
        "restart": ["shutdown.exe", "/r", "/t", "15"],
        "shutdown": ["shutdown.exe", "/s", "/t", "15"],
    }
    labels = {"sleep": "Uyku moduna geç", "hibernate": "Hazırda beklet", "restart": "Yeniden başlat", "shutdown": "Bilgisayarı kapat"}
    if action not in commands:
        raise ValueError("Geçersiz güç işlemi.")
    if not mb.askyesno("İşlemi onayla", f"{labels[action]} işlemi başlatılsın mı?\n\n"
                       "Açık dosyalarını kaydettiğinden emin ol.", parent=parent):
        return
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    subprocess.Popen(commands[action], creationflags=flags)
    if action in ("restart", "shutdown"):
        mb.showinfo("Zamanlandı", "İşlem 15 saniye içinde gerçekleşecek. İptal etmek için: shutdown /a", parent=parent)
