# HUNHAX KARAOĞLAN AI

Türkçe sesli asistan ve Windows yardımcı uygulaması.

## Özellikler
- Gemini Live ile gerçek zamanlı Türkçe sesli sohbet
- İzin listesiyle sınırlandırılmış Windows uygulama ve web sitesi açma
- Medya tuşları ve temel sesli PC kontrolü
- HUNHAX PC Doktoru paneli: CPU/RAM/disk izlemesi ve salt okunur sistem teşhisi
- İsteğe bağlı Groq analizi
- Kullanıcı onaylı sınırlı optimizasyon işlemleri

## Gereksinimler
- Windows 10/11
- Python 3.13 önerilir (ses paketleri için uyumluluğu kontrol edin)
- Mikrofon ve hoparlör
- Gemini API anahtarı; Groq analizi için isteğe bağlı Groq API anahtarı

## Kurulum
```powershell
py -m pip install -r requirements.txt
```

Gemini Live için anahtar:
```powershell
setx GEMINI_API_KEY "ANAHTARINI_BURAYA_YAZ"
```
İsteğe bağlı Groq:
```powershell
setx GROQ_API_KEY "GROQ_ANAHTARINI_BURAYA_YAZ"
```
Terminali ve uygulamayı kapatıp yeniden açın. Anahtarları sohbete, kaynak koda veya GitHub'a koymayın. Daha önce paylaşılmış bir anahtarı iptal edip yenisini üretin.

## Başlatma
```powershell
py main.py
```

## Güvenlik
- Sesli komutlar `voice_commands.py` içindeki sabit izin listesiyle sınırlıdır.
- Gemini'nin serbest metni doğrudan PowerShell veya CMD'ye çalıştırılmaz.
- Bu sürüm sistem dosyalarını/ayarlarını kendiliğinden değiştirmez.
- Onay gerektiren işlemler kullanıcı onayı olmadan yürütülmez.
- Sistem teşhisleri mümkün olduğunca salt okunur çalışır.

## Bilinen sınırlamalar
- Gemini Live model erişimi, API anahtarı, Google hesabı ve kota/ücretlendirme koşullarına bağlıdır.
- Mikrofon, hoparlör, Windows ve ağ üzerinde gerçek cihaz testi gerekir.
- Hesap Makinesi modern Windows'ta `calculator:` URI'siyle etkinleştirilir; diğer izinli uygulamalar doğrudan başlatılır. Windows penceresinin görünmesi gerçek cihazda ayrıca doğrulanmalıdır.
- Başlatıcı için temel birim testleri `py -m unittest discover -s tests` komutuyla çalıştırılabilir.
- Otomatik güncelleme için GitHub Release/asset hazırlığı ve uçtan uca test gerekir.
- Bu depo için Windows uçtan uca test edilmiş olduğu iddia edilmez.

## Geliştirme
PR ve hata bildirimleri memnuniyetle karşılanır.
