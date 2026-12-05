HUNHAX PC DOKTORU AI v0.3

YENİ ÖZELLİKLER
- Önceki sürümün temel paneli, canlı CPU/RAM/disk izlemesi ve temel teşhisi
- Gelişmiş salt okunur Windows kontrolleri:
  * Secure Boot durumu (UEFI/izin destekliyorsa)
  * TPM mevcut/hazır/etkin/aktif durumu
  * BIOS üretici, sürüm ve tarih bilgisi
  * Windows'un sunduğu fiziksel disk sağlık/çalışma durumu
  * Destekleniyorsa depolama güvenilirlik sayaçları (sıcaklık/aşınma/hata sayaçları)
  * Windows Update servis durumu ve başlangıç türü
  * Son yüklenen Windows güncellemeleri

KURULUM (PowerShell)
1. ZIP'i C:\HUNHAX_PC_DOKTORU_v0.3 klasörüne çıkar.
2. PowerShell aç:
   cd C:\HUNHAX_PC_DOKTORU_v0.3
   python -m pip install -r requirements.txt
3. Başlat:
   python main.py

GROQ
Groq AI için API anahtarı gerekir:
   setx GROQ_API_KEY "GROQ_API_ANAHTARIN"
İsteğe bağlı model:
   setx GROQ_MODEL "openai/gpt-oss-20b"
setx sonrası uygulamayı ve terminali kapatıp yeniden aç.

GÜVENLİK VE SINIRLAR
- Bu sürüm salt okunur teşhis yapar. BIOS/UEFI ayarı, TPM, servis, sürücü veya disk üzerinde değişiklik yapmaz.
- Disk sağlık verisi bazı SSD/HDD/RAID/USB denetleyicilerinde görünmeyebilir. Veri alınamaması arıza kanıtı değildir.
- Get-PhysicalDisk HealthStatus, üreticinin SMART ayrıntılarının tamamı değildir; fiziksel sağlık için tek başına kesin hüküm sayılmaz.
- Secure Boot sorgusu bazı eski BIOS/Legacy veya izin kısıtlı sistemlerde sonuç vermeyebilir.
- BIOS sürüm bilgisi gösterilir; en son sürümle karşılaştırma yapılmaz ve BIOS güncellemesi başlatılmaz.
- Windows Update servisi yalnızca okunur; başlatılmaz/durdurulmaz.
- Groq analizi kullanıldığında kullanıcı onayından sonra rapor verileri Groq API'ye gönderilir.
- Onarım işlemleri sonraki sürümde, işlem bazında onay ve geri dönüş planıyla ayrıca eklenecektir.


## v0.3.1 — Gemini Live sesli sohbet
- Ana menüye Gemini Live sesli sohbet seçeneği eklendi.
- Mikrofon sesi gerçek zamanlı olarak Gemini Live API'ye aktarılır.
- Gemini'nin sesli yanıtı varsayılan hoparlörden çalınır.
- Sesli sohbet modülü bilgisayarda komut çalıştırmaz; PC onarım/yönetim yetkisi yoktur.

### API anahtarı
PowerShell:
setx GEMINI_API_KEY "GEMINI_API_ANAHTARIN"

İsteğe bağlı model:
setx GEMINI_LIVE_MODEL "gemini-2.5-flash-native-audio-preview-12-2025"

setx sonrasında PowerShell'i ve uygulamayı kapatıp yeniden aç.

### Kurulum ve çalıştırma
python -m pip install -r requirements.txt
python main.py

Mikrofon ve hoparlör erişimi gerekir. Ses Gemini servisine aktarılır. Model erişimi,
API anahtarı, kota ve ücretlendirme Google hesabına bağlıdır. API anahtarını
kaynak koduna yazmayın veya paylaşmayın.

Python 3.15'te ses paketlerinin wheel desteği sorun çıkarırsa Python 3.13
sanal ortamı kullanılması daha uyumlu olabilir.


## EXE oluşturma
Windows üzerinde `build_exe.bat` çalıştır. Önerilen çıktı `dist\\HUNHAX_PC_DOKTORU\\HUNHAX_PC_DOKTORU.exe` dosyasıdır. Dağıtımda dist içindeki klasörün tamamını taşı. Ayrıntılar için `EXE_OLUSTURMA.txt` dosyasına bak.
