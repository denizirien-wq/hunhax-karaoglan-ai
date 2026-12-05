HUNHAX PC DOKTORU AI v0.4 - ÖNİZLEME

BU SÜRÜMDE
- v0.3.2 sistem teşhisi ve Groq analiz özellikleri korunmuştur.
- Gemini Live sesli sohbet korunmuştur.
- Sistem Kontrolü ekranı eklendi: Windows oturum açılışında otomatik başlatmayı aç/kapat.
- Uyku, hazırda beklet, yeniden başlat ve kapatma seçenekleri eklendi. Güç işlemleri öncesinde onay sorulur.
- Canlı CPU/RAM/disk göstergeleri daha düşük yük için 4 saniyede bir güncellenir.

KURULUM
1. ZIP'i bir klasöre çıkar.
2. Python 3.13 önerilir. PowerShell'de klasöre gir.
3. python -m pip install -r requirements.txt
4. python main.py

API ANAHTARLARI
setx GROQ_API_KEY "GROQ_API_ANAHTARIN"
setx GEMINI_API_KEY "GEMINI_API_ANAHTARIN"
Komutlardan sonra uygulamayı yeniden aç. Anahtarları kaynak koda yazma ve kimseyle paylaşma.

OTOMATİK BAŞLATMA
Uygulama içindeki SİSTEM KONTROLÜ menüsünden etkinleştirilebilir. Ayar yalnızca mevcut Windows kullanıcısının Run kayıt alanına yazılır; yönetici izni gerekmez. Kapatmak için aynı kutunun işaretini kaldır.

GÜÇ KONTROLLERİ
Her işlem onay ister. Kapatma/yeniden başlatma 15 saniye gecikmeli başlar; iptal için Windows'ta shutdown /a kullanılabilir. Uyku/hibernation davranışı bilgisayarın güç ayarlarına bağlıdır.
Bilgisayar tamamen kapalıyken açma bu uygulamayla tek başına yapılamaz; BIOS/UEFI RTC alarmı veya Wake-on-LAN ve uygun ağ/donanım gerekir.

ÖNEMLİ SINIRLAR - SONRAKİ AŞAMA
- “HUNHAX!” yerel uyandırma kelimesi algılayıcısı bu önizlemede henüz etkin değildir. Sürekli mikrofon dinlemeyi gizlice başlatmaz. Yerel algılama modeli, mikrofon göstergesi ve susturma kontrolü ayrı aşamada eklenecek.
- Otomatik RAM temizleme veya rastgele işlem/Windows servisi kapatma yapılmaz. Uygulama süreçleri teşhis eder; güvenli olmayan optimizasyon yapmaz.
- Otomatik çözüm arama ve onarım iş akışı henüz tam otomatik değildir. Bu sürümde mevcut Groq analizi bulunur; onarım adımları işlem bazında onay ve geri dönüş planıyla geliştirilmelidir.
- Bu sürüm Windows ayarlarını sessizce değiştirmez.

EXE OLUŞTURMA
Windows'ta build_exe.bat dosyasını çalıştır. Önerilen çıktı dist\HUNHAX_PC_DOKTORU\HUNHAX_PC_DOKTORU.exe'dir. Dağıtımda dist klasörünün içindeki HUNHAX_PC_DOKTORU klasörünün tamamını taşı.
Python 3.15'te bazı ses/AI paketlerinin uyumluluğu sorun çıkarırsa Python 3.13 kullan.
