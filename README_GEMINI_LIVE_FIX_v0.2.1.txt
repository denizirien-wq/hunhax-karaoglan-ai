HUNHAX JARVIS v0.2.1 - Gemini Live 404 düzeltmesi

Bu güncelleme voice_chat.py dosyasını düzeltir:
- Varsayılan Live modeli: gemini-3.1-flash-live-preview
- google-genai 3.x için API sürümü açıkça v1beta yapılır.
- 404 mesajı artık kullanılan model ve API sürümünü gösterir.

ÖNEMLİ:
- GEMINI_LIVE_MODEL kullanıcı ortam değişkeni, kodun varsayılan modelinden önceliklidir.
  Eski bir değer kalmışsa PowerShell'de çalıştırın:
    [Environment]::SetEnvironmentVariable("GEMINI_LIVE_MODEL", "gemini-3.1-flash-live-preview", "User")
  Sonra uygulamayı ve açık terminalleri kapatıp yeniden açın.
- API anahtarını kaynak koda veya ZIP'e yazmayın.
- Eski/ifşa olmuş anahtarı iptal edip yenisini kullanın; anahtarı sohbete göndermeyin.

Kurulum:
1. ZIP'i yeni bir klasöre çıkarın.
2. Eski uygulamanın açık tüm pencerelerini kapatın.
3. requirements.txt kurulumunu mevcut Python ortamında yapın:
     py -m pip install -r requirements.txt
4. GEMINI_API_KEY ortam değişkeninin tanımlı olduğunu kontrol edin.
5. py main.py ile yeni klasörden başlatın.

Not:
Bu düzeltme 404'ün en belirgin iki nedenini hedefler: google-genai 3.x'in v1 varsayılanı
ve eski model adı. API anahtarı/proje erişimi veya Google tarafındaki geçici sorunlar
ayrıca 404 üretebilir; bu nedenle kesin çözüm garantisi değildir.
