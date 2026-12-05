HUNHAX KARAOĞLAN AI — GITHUB OTOMATİK GÜNCELLEME

Bu paket v0.4.0 tabanına güncelleme merkezi ekler. İlk çalıştırmada GitHub deposunda henüz Release yoksa kontrol başarısız olur; bu normaldir.

GITHUB YAYINI HAZIRLAMA
1. Depoyu herkese açık (Public) yap: hunhax44/hunhax-karaoglan-ai.
2. GitHub > Releases > Create a new release. Tag: v0.4.1 (ve sonraki sürümlerde artır).
3. Güncellenecek uygulamanın TAM klasörünü ZIP yap. ZIP açıldığında tek bir üst klasör ve onun içinde main.py, VERSION, updater/ vb. olmalı.
4. ZIP dosyasının adını tam olarak HUNHAX_KARAOGLAN_AI-Windows.zip yap ve Release asset olarak yükle.
5. Release'i yayınla. Uygulamadaki GÜNCELLEME MERKEZİ > GÜNCELLEMELERİ DENETLE ile kontrol et.

ÖNEMLİ
- GitHub hesabı/token/API anahtarı uygulamaya konmaz. Public Release yeterlidir.
- GitHub API varlık digest alanında SHA-256 sağlamıyorsa kurulum güvenlik nedeniyle durur.
- Güncelleme öncesi yedek alınır; kurulum hatasında geri yükleme denenir.
- .env, config.json, settings.json, logs, reports, backups ve user_data korunur. API anahtarlarını bu dosyalara koyun; kaynak koda/ZIP'e eklemeyin.
- Bu ilk uygulama Python kaynak klasörü içindir. PyInstaller EXE/onedir dağıtımına henüz otomatik güncelleme uygulanmaz.
- Uygulama Windows üzerinde çalıştırılarak ayrıca test edilmelidir. Burada Python sözdizimi, ZIP bütünlüğü ve güvenli ZIP yolu kontrolleri yapılır; Windows/GitHub uçtan uca testi yapılmış değildir.


v0.4.2 SES BAĞLANTISI DÜZELTMESİ
- Gemini Live GoAway olayı algılanır ve oturum kontrollü yenilenir.
- Bağlantı kopmalarında en fazla 4 yeniden bağlanma denemesi yapılır.
- Mikrofon ve alıcı görevlerinden biri sonlanırsa diğeri iptal edilir.
- Tekrar denemeler 1, 2, 4 ve 8 saniye beklemeyle sınırlıdır.
- Sürekli ve sınırsız yeniden bağlanma yapılmaz.
