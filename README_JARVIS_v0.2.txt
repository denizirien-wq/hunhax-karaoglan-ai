HUNHAX JARVIS AI v0.2 - Modüler başlangıç sürümü

Bu sürüm, önceki JARVIS AI v0.1 paketini temel alır.
Eklenenler:
- Eklenti klasörleri ve PluginManager (plugins/).
- Oyun Asistanı: CPU/RAM ve bilinen oyun süreçlerini salt okunur izleme.
- Pil Koruma: pil yüzdesi/şarj durumu okuma ve Windows battery report üretme.
- JARVIS metin komutları: oyun izlemeyi aç/kapat, oyun durumunu kontrol et,
  pil durumunu söyle, pil raporu oluştur, sistem durumunu analiz et.

Güvenlik sınırları:
- Bu sürüm otomatik FPS artırmaz ve uygulama/process kapatmaz.
- Pil şarj sınırını değiştirmez; üretici desteği ayrıca araştırılmalıdır.
- Uygulama kaldırmaz, Defender ayarlarını değiştirmez, kayıt defterine dokunmaz.
- Gemini Live ses modülünün bağlantı/keepalive sorunu bu pakette çözülmüş sayılmaz.
- Oyun algılama süreç adına dayalı ipuçları kullanır; tüm oyunları algılamayabilir.

Kurulum:
  py -m pip install -r requirements.txt
  py main.py

Not:
API anahtarlarını ZIP'e veya kaynak koda koymayın. Ortam değişkenleri kullanın.
