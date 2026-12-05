HUNHAX KARAOĞLAN v0.4 - Sesli PC komut yönlendirme

Önceki sürümde Gemini Live yalnızca sesi konuşmaya dönüştürüp ekranda gösteriyordu.
Transkripsiyon metni PC komut motoruna aktarılmadığı için bilgisayar yönetimi yapmıyordu.
Bu sürümde input_transcription -> VoiceCommandExecutor bağlantısı eklendi.

Sesli komut örnekleri:
- "Google'ı aç", "WhatsApp'ı aç", "Gmail'i aç", "YouTube'u aç"
- "Not defterini aç", "Hesap makinesini aç", "Dosya gezginini aç", "Görev yöneticisini aç"
- "Filmi durdur", "oynatmaya devam et", "sesi aç", "sesi kıs", "sessize al"
- "Bilgisayarımı analiz et", "oyun modunu aç", "oyun modunu kapat"
- "Pil durumunu söyle", "internetimi optimize et"
- "DNS önbelleğini temizle" (onay penceresi çıkar)
- "Bilgisayarı kilitle" (onay penceresi çıkar)

Güvenlik:
- Yalnızca voice_commands.py içindeki sabit izin listesi çalıştırılır.
- Gemini'nin ürettiği serbest metin/komut hiçbir zaman shell'e gönderilmez.
- Uygulama kaldırma, dosya silme, PowerShell, kayıt defteri değişikliği ve
  rastgele komut çalıştırma bu sürümde yoktur.
- Oyun modu bu sürümde CPU/RAM ölçümü ve izleme bayrağıdır; otomatik FPS
  artırma veya işlem kapatma yapmaz.

Kurulum:
1. Önceki sürümü kapatın.
2. Bu ZIP'i yeni klasöre çıkarın.
3. py -m pip install -r requirements.txt
4. py main.py
5. Karaoğlan Sesli Sohbet'i açın, mikrofon seçin ve Başlat'a basın.
6. Önce kısa komutlarla deneyin: "Hesap makinesini aç", "Filmi durdur".

Kod sözdizimi kontrolünden geçirildi. Gerçek Gemini Live mikrofon transkripsiyonu
ve Windows cihazlarında uçtan uca davranış ayrıca test edilmelidir.
