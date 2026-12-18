# KARAOĞLAN

KARAOĞLAN, Windows için sesli asistan, sistem teşhisi ve kontrollü bakım özelliklerini bir araya getirmeyi hedefleyen masaüstü yardımcı uygulamasıdır.

Windows bilgisayarını taramak, Windows sistem dosyalarını güvenli ve kontrollü şekilde onarmak, işlem sonucunu doğrulamak ve raporlamak için geliştirilen masaüstü uygulaması.

## Bu sürümde

- CPU, RAM, disk ve Windows olay günlüklerini salt okunur olarak inceler.
- Tek düğmeyle sabit onarım akışını başlatır: DISM RestoreHealth, SFC /scannow ve CHKDSK C: /scan.
- Her komutun çıkış kodunu ve çıktısını kaydeder.
- Onarım raporlarını `%LOCALAPPDATA%\KARAOGLAN\reports` klasörüne JSON olarak yazar.
- Yönetici izni yoksa onarım komutlarını çalıştırmaz.
- Komutlar sabit izin listesinde; kullanıcı girdisi komut satırına eklenmez ve shell kullanımı kapalıdır.

## Gereksinimler

- Windows 10 veya Windows 11
- Python 3.10 veya üzeri
- Yönetici yetkisi (yalnızca onarım için)
- İnternet bağlantısı (DISM'in gerekli Windows bileşenlerini edinmesi gerekebilir)

## Kurulum

CMD'yi açıp proje klasörüne geç:

```cmd
py -m pip install -r requirements.txt
py main.py
```

Onarım yapmak için CMD'yi **Yönetici olarak** aç ve aynı komutları proje klasöründe çalıştır.

## Otomatik onarım akışı

1. `DISM.exe /Online /Cleanup-Image /RestoreHealth` — Windows bileşen deposunu onarmayı dener.
2. `sfc.exe /scannow` — korunan Windows sistem dosyalarını tarar ve onarılabilenleri düzeltir.
3. `chkdsk.exe C: /scan` — C: sürücüsünü çevrimiçi tarar. `/f` veya `/r` kullanılmaz.

Herhangi bir adım başarısız olursa akış güvenli tarafta kalmak için durur. Uzun sürebilir; bilgisayarı kapatma. Uygulama başlamadan önce yapılacak işlemleri gösterir ve onay ister.

## Güvenlik sınırları

Bu sürüm otomatik olarak kayıt defteri değiştirmez, sürücü kaldırmaz/güncellemez, Windows servislerini kapatmaz, disk biçimlendirmez, kişisel dosya silmez ve zorla yeniden başlatmaz. CHKDSK yalnızca çevrimiçi tarama modunda çalışır. Onarımın başarılı olması garanti edilmez; rapordaki her adımın sonucu kontrol edilmelidir. Önemli dosyaların yedeğini almak önerilir.

Bu proje tam otomatik donanım tamiri yapamaz. Fiziksel disk/SSD arızası, RAM arızası, BIOS/UEFI ve donanım sorunları ayrıca değerlendirilmelidir.

## Testler

```cmd
py -m unittest discover -s tests
```

Testler komut akışını taklit eder; gerçek Windows onarımı veya donanım testi gerçekleştirmez.


## Türkçe sesli masaüstü asistanı

Yeni başlangıç sürümü `karaoglan_desktop/` klasöründedir. Windows üzerinde mikrofonla Türkçe komut alır, sesli yanıt verir, CPU/RAM/disk durumunu raporlar ve yalnızca izin listesindeki temel Windows uygulamalarını açar.

Hızlı başlangıç:

```powershell
cd karaoglan_desktop
py -m venv .venv
.venv\\Scripts\\activate
py -m pip install -r requirements.txt
py main.py
```

Ayrıntılar ve güvenlik sınırları için [masaüstü asistanı README](karaoglan_desktop/README.md) dosyasına bakın.
