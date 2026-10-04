# Gerçek MCU portu

Bu dizin `[K-17]` (MCU seçimi) karara bağlandığında doldurulacak. Her port,
`../include/hal/*.h` altındaki arayüzün **tamamını** implemente etmek zorundadır;
fazlasını değil.

```
port/
└── <mcu>/            # ör. stm32g4/, stm32f4/, rp2040/
    ├── hal_time.c
    ├── hal_can.c
    ├── hal_adc.c
    ├── hal_gpio.c
    └── vendor/       # satıcı HAL'i — satıcı başlığı SADECE burada ve bu dizinde geçebilir
```

Port yazıldığında `tools/check_layers.py` içindeki `hal_impl` katmanı satıcı
başlıklarına izin verdiği için CI kırmızıya düşmez; aynı başlık `app/` içinde
geçerse düşer.
