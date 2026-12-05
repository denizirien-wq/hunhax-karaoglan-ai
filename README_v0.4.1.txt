HUNHAX PC DOKTORU AI v0.4.1 - TPM RAPORLAMA DÜZELTMESİ

Bu güncellemede:
- TPM donanımı algılanmadığında durum arıza yerine bilgilendirme olarak gösterilir.
- TPM 2.0 sürümü Win32_Tpm SpecVersion alanından okunmaya çalışılır.
- TPM sorgusu başarısız olursa donanımın kesinlikle bulunmadığı varsayılmaz; durum doğrulanamadı gösterilir.
- Groq analizine gelişmiş donanım raporu eklenir (gelişmiş tarama yapılmışsa).
- TPM bulunmadığı doğrulanmışsa Groq'dan TPM-WMI/TPM sertifika kayıtlarını kritik arıza olarak sunmaması istenir.
- Secure Boot'un TPM'den ayrı olduğu özellikle belirtilir.

Güvenlik:
- Bu güncelleme TPM/BIOS/UEFI ayarlarını değiştirmez.
- TPM'yi etkinleştirme, BIOS güncelleme veya kayıt defteri düzenleme yapmaz.
- TPM bulunmadığı sonucu, Get-Tpm sorgusunun TpmPresent=False döndürmesine dayanır. Sorgu hatası tek başına TPM yok demek değildir.

Kurulum: Önceki sürümün üzerine dosyaları çıkarın veya bu klasörden çalıştırın.
Windows'ta: python -m pip install -r requirements.txt
Ardından: python main.py
EXE için build_exe.bat dosyasını çalıştırın.


HUNHAX PC DOKTORU AI v0.4.2 - AKILLI OPTİMİZASYON
------------------------------------------------
Yeni "AKILLI OPTİMİZASYON" ekranı:
- CPU/RAM kullanımını ölçer ve en çok kaynak tüketen işlemleri listeler.
- Korunan Windows işlemlerini kapatma listesi dışında tutar.
- Kullanıcı uygulaması yalnızca seçilip onaylanırsa normal kapatma isteği alır.
- Zorla sonlandırma (kill), servis kapatma, kayıt defteri temizliği ve sürücü değişikliği yapmaz.
- TEMP/TMP içindeki 14 günden eski dosyaları önce listeler; silme yalnızca açık onayla yapılır.
- Optimizasyon penceresi kendi başına sürekli tarama yapmaz; düğmeye basınca ölçüm yapar.

Kurulum:
1. ZIP'i yeni bir klasöre çıkarın (eski klasörün üstüne doğrudan yazmayın).
2. python -m pip install -r requirements.txt
3. python main.py

Önemli:
Bu sürüm RAM'i sihirli biçimde boşaltmaz. RAM tüketen uygulamayı kapatmak belleği azaltabilir;
ancak kaydedilmemiş çalışmalar kaybolabilir. Windows'un sistem işlemleri korunur.
Arka planda otomatik uygulama kapatma yapılmaz. Her kapatma işlemi kullanıcı onayı gerektirir.
