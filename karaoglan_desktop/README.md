# KARAOĞLAN Desktop — Türkçe Sesli Asistan

Windows 10/11 için yerel masaüstü sesli asistan başlangıç sürümü.

## Özellikler
- Türkçe sesli komut dinleme ve sesli yanıt (SpeechRecognition + Windows ses motoru).
- Bilgisayarın CPU, RAM ve disk kullanımını görüntüleme.
- İzin listesinde bulunan uygulamaları açma (Not Defteri, Hesap Makinesi, Paint, Dosya Gezgini).
- Saat ve tarih bilgisi.
- Tehlikeli sistem komutları çalıştırmaz; serbest CMD/PowerShell komutu kabul etmez.
- Mikrofon dinleme yalnızca kullanıcı "Dinlemeyi başlat" düğmesine bastığında başlar.

## Kurulum
Python 3.10+ önerilir. Windows CMD/PowerShell:

```powershell
cd karaoglan_desktop
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py main.py
```

Mikrofon tanınmazsa Windows Ayarlar > Gizlilik ve güvenlik > Mikrofon izinlerini kontrol edin.
Ses tanıma şu an Google'ın çevrimiçi tanıma servisini kullanır; konuşma metni tanıma için internet gerekir. Sesli yanıt Windows'taki yüklü seslere bağlıdır.

## Komut örnekleri
- "Not Defteri aç"
- "Hesap makinesini aç"
- "Paint aç"
- "Dosya gezginini aç"
- "Sistem durumunu göster"
- "Saat kaç"
- "Dinlemeyi durdur"

## Güvenlik
Bu sürüm yönetici yetkisi istemez. Kayıt defteri, servisler, sürücüler, güvenlik ayarları ve dosyalar üzerinde değişiklik yapmaz. Bilgisayarı kapatma/yeniden başlatma veya dosya silme komutları bulunmaz. Uygulama açma işlemleri sabit izin listesiyle sınırlıdır.

## Sorun giderme
- Mikrofon paketi kurulumu hata verirse: `py -m pip install --upgrade pip` ardından `py -m pip install -r requirements.txt`.
- PyAudio kurulumu başarısız olursa Windows için uygun wheel gerekir; Python sürümünüzle uyumlu PyAudio paketini kurun.
- Türkçe ses yoksa Windows Ayarlar > Saat ve Dil > Dil ve Bölge > Türkçe > Dil seçenekleri bölümünden konuşma/ses bileşenlerini yükleyin.

Ana proje: [KARAOĞLAN](https://github.com/denizirien-wq/hunhax-karaoglan-ai)
