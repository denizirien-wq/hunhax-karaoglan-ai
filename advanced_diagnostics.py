"""HUNHAX PC DOKTORU AI v0.3 - read-only advanced Windows checks."""
import json, subprocess, platform
from datetime import datetime

PS_SCRIPT = r'''
$ErrorActionPreference = 'Continue'
$result = [ordered]@{}
# Secure Boot: may be unavailable on legacy BIOS or without suitable permissions.
try { $result.SecureBoot = [bool](Confirm-SecureBootUEFI -ErrorAction Stop); $result.SecureBootError = $null }
catch { $result.SecureBoot = $null; $result.SecureBootError = $_.Exception.Message }
# TPM
try {
  $t = Get-Tpm -ErrorAction Stop
  $spec = $null
  try {
    $w = Get-CimInstance -Namespace 'root\CIMV2\Security\MicrosoftTpm' -ClassName Win32_Tpm -ErrorAction Stop | Select-Object -First 1
    if ($w) { $spec = $w.SpecVersion }
  } catch {}
  $result.TPM = [ordered]@{
    Present=[bool]$t.TpmPresent; Ready=[bool]$t.TpmReady; Enabled=[bool]$t.TpmEnabled;
    Activated=[bool]$t.TpmActivated; Manufacturer=$t.ManufacturerIdTxt; SpecVersion=$spec
  }
  if (-not $t.TpmPresent) { $result.TPMStatus = 'NOT_PRESENT' }
  elseif ($spec -and $spec -notmatch '2\.0') { $result.TPMStatus = 'TPM_2_NOT_CONFIRMED' }
  elseif ($spec -match '2\.0') { $result.TPMStatus = 'TPM_2_PRESENT' }
  else { $result.TPMStatus = 'PRESENT_VERSION_UNKNOWN' }
} catch {
  $result.TPM = $null
  $result.TPMStatus = 'UNKNOWN'
  $result.TPMError = $_.Exception.Message
}
# BIOS identity/version (not a firmware update check)
try {
  $b = Get-CimInstance Win32_BIOS -ErrorAction Stop | Select-Object -First 1
  $result.BIOS = [ordered]@{ Manufacturer=$b.Manufacturer; Version=($b.SMBIOSBIOSVersion -join ', '); ReleaseDate= if ($b.ReleaseDate) { $b.ReleaseDate.ToString('yyyy-MM-dd') } else { $null } }
} catch { $result.BIOSError = $_.Exception.Message }
# Physical disks: health/operational state if provider exposes it
try {
  $ds = @(Get-PhysicalDisk -ErrorAction Stop | Select-Object FriendlyName, MediaType, BusType, HealthStatus, OperationalStatus, Size)
  $result.PhysicalDisks = $ds
} catch { $result.PhysicalDisks = @(); $result.PhysicalDiskError = $_.Exception.Message }
# Storage reliability counters (not supported by all drives/controllers)
try {
  $counters = @(Get-PhysicalDisk -ErrorAction Stop | Get-StorageReliabilityCounter -ErrorAction Stop | Select-Object Temperature, Wear, ReadErrorsTotal, WriteErrorsTotal, ReadErrorsUncorrected, WriteErrorsUncorrected)
  $result.StorageCounters = $counters
} catch { $result.StorageCounters = @(); $result.StorageCountersNote = $_.Exception.Message }
# Windows Update service state only; no start/stop action
try {
  $svc = Get-Service -Name wuauserv -ErrorAction Stop
  $result.WindowsUpdateService = [ordered]@{ Status=$svc.Status.ToString(); StartType=(Get-CimInstance Win32_Service -Filter "Name='wuauserv'").StartMode }
} catch { $result.WindowsUpdateServiceError = $_.Exception.Message }
# Installed update hotfixes, latest 8
try {
  $result.RecentUpdates = @(Get-HotFix -ErrorAction Stop | Sort-Object InstalledOn -Descending | Select-Object -First 8 HotFixID, Description, InstalledOn)
} catch { $result.RecentUpdates = @(); $result.RecentUpdatesError = $_.Exception.Message }
ConvertTo-Json -InputObject $result -Depth 6 -Compress
'''

def collect_advanced():
    if platform.system() != 'Windows':
        raise RuntimeError('Bu kontrol yalnızca Windows üzerinde çalışır.')
    flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
    p = subprocess.run(
        ['powershell.exe', '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-Command', PS_SCRIPT],
        capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=45, creationflags=flags
    )
    if p.returncode != 0:
        raise RuntimeError((p.stderr or p.stdout or 'PowerShell sorgusu başarısız.').strip()[:1500])
    raw = json.loads(p.stdout.strip() or '{}')
    raw['checked_at'] = datetime.now().isoformat(timespec='seconds')
    return raw
