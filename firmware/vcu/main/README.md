# AKS — başlatma ve glue (`port` katmanı)

Bu dizin, deponun satıcı başlığı dâhil etmesine **izin verilen** iki yerinden biridir
(diğeri `common_hal/port/`). İçeriği mümkün olduğunca ince tutulur:

1. saat/pin/çevre birim başlatma,
2. görev oluşturma (`[K-15]` sonrası FreeRTOS) veya süper döngü,
3. uygulama/servis modüllerinin bağlanması.

Buraya **iş mantığı yazılmaz**; yazılırsa PC'de test edilemez hâle gelir.
`main_host.c` ise aynı uygulama kodunu PC'de, mock HAL ile koşturan girdi noktasıdır.
