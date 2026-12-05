"""HUNHAX PC Doktoru: fixed, auditable Windows repair workflow.

Only Microsoft servicing and online disk-scan commands are allowed here.
No registry edits, driver removal, service disabling, formatting, or file deletion.
Run the application from an elevated terminal for DISM/SFC repairs.
"""
import ctypes
import json
import platform
import subprocess
from datetime import datetime
from pathlib import Path


def is_admin():
    if platform.system() != "Windows":
        return False
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def _run_fixed_command(label, args, timeout, runner=subprocess.run):
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    started = datetime.now().isoformat(timespec="seconds")
    try:
        completed = runner(
            args,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            creationflags=flags,
            shell=False,
        )
        output = (completed.stdout or "") + "\n" + (completed.stderr or "")
        return {
            "label": label,
            "command": args,
            "returncode": completed.returncode,
            "success": completed.returncode in (0, 3010),
            "reboot_required": completed.returncode == 3010,
            "started_at": started,
            "finished_at": datetime.now().isoformat(timespec="seconds"),
            "output": output.strip()[-12000:],
        }
    except subprocess.TimeoutExpired as exc:
        output = exc.stdout or ""
        if isinstance(output, bytes):
            output = output.decode("utf-8", errors="replace")
        return {
            "label": label, "command": args, "returncode": None,
            "success": False, "timed_out": True, "started_at": started,
            "finished_at": datetime.now().isoformat(timespec="seconds"),
            "output": str(output)[-12000:] + "\nKomut zaman aşımına uğradı.",
        }


def run_automatic_repairs(progress=None, runner=subprocess.run, admin_check=is_admin):
    """Run a conservative, fixed Windows repair sequence and return its report."""
    if platform.system() != "Windows":
        raise RuntimeError("Otomatik onarım yalnızca Windows 10/11 üzerinde çalışır.")
    if not admin_check():
        raise PermissionError(
            "DISM ve SFC onarımı için HUNHAX PC DOKTORU'nu Yönetici olarak başlat."
        )

    steps = [
        ("Windows imajını DISM ile onarma",
         ["DISM.exe", "/Online", "/Cleanup-Image", "/RestoreHealth"], 2700),
        ("Windows sistem dosyalarını SFC ile onarma",
         ["sfc.exe", "/scannow"], 2700),
        ("C: diskini çevrimiçi tarama (onarım/değişiklik yapmaz)",
         ["chkdsk.exe", "C:", "/scan"], 1800),
    ]
    report = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "workflow": "conservative_windows_repair_v1",
        "steps": [],
        "success": False,
        "notes": [
            "Yalnızca sabit Microsoft onarım/tarama komutları çalıştırıldı.",
            "chkdsk /scan çevrimiçi taramadır; /f veya /r kullanılmadı.",
            "Kayıt defteri, sürücüler, kişisel dosyalar ve başlangıç girdileri değiştirilmedi.",
            "Bu işlem geri alma garantisi vermez; önemli dosyaların yedeği önerilir.",
        ],
    }
    for label, args, timeout in steps:
        if progress:
            progress(label)
        result = _run_fixed_command(label, args, timeout, runner=runner)
        report["steps"].append(result)
        # Do not continue with later repairs if the Windows image repair fails.
        if not result["success"]:
            report["stopped_after_failure"] = label
            break
    report["success"] = (
        len(report["steps"]) == len(steps)
        and all(item["success"] for item in report["steps"])
    )
    return report


def save_repair_report(report, directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / ("repair_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".json")
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return path
