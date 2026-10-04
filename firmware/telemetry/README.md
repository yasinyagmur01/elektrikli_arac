# `telemetry` düğümü

Henüz iskelet. Her düğüm AKS ile **aynı katman düzenini** kullanır:

```
telemetry/
├── app/        # donanımsız mantık, PC'de test edilir
├── service/    # sinyal havuzu, zaman, parametre, kayıt
├── comm/       # DBC'den üretilmiş encode/decode + protokoller
├── main/       # başlatma/glue (satıcı başlığına izin verilen tek yer)
└── generated/  # üretilmiş kod — elle düzenlenmez
```

Geliştirme sırası (mimari plan §13.1): **telemetry → vcu → bms → imd → hmi**.
