HUNHAX JARVIS v0.2.3 - Gemini Live 1011 keepalive düzeltmesi

voice_chat.py akış düzeltmeleri:
- Hoparlör output.write() artık asyncio event loop üzerinde çalışmıyor;
  ayrı oynatma iş parçacığına taşındı. Böylece WebSocket ping/pong işleyişi
  ses çalarken bloke edilmez.
- session.receive() her tamamlanan model turundan sonra yeniden çağrılır.
- Mikrofon ve hoparlör kuyrukları sınırlandırıldı; geciken eski ses verisi
  sınırsız birikmez.
- Mikrofon kuyruğunda bekleme zaman aşımı var; durdurma komutu takılı kalmaz.

Not:
Bu değişiklikler istemci tarafında event-loop bloke olmasını ve bazı 1011
zaman aşımı nedenlerini azaltır. Ağ kopması veya Gemini sunucu tarafındaki
hataları tamamen ortadan kaldırmayı garanti etmez. Sorun sürerse saat, internet
kararlılığı ve hata oluşma anındaki günlükler incelenmelidir.

Kurulum:
1. Uygulamayı kapatın.
2. ZIP'i yeni bir klasöre çıkarın.
3. Bu klasörden py -m pip install -r requirements.txt
4. py main.py
5. Önce kısa bir test konuşması yapın.
