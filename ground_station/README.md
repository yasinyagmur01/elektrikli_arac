# İzleme Merkezi (yer istasyonu)

Mimari plan §5.4. Python + PySide6. Resmî yarış kaydının tutulduğu yer **burasıdır**;
araç yalnızca bağlantı kesinti penceresini kaydeder (B3 md. 9.2-e).  [R-A2, A3]

Sözleşme: çerçeve biçimi `common/protocol/telemetry_frame.h`'dedir ve
`tools/gen_signals.py` çıktısıyla aynı sinyal tanımlarını kullanır.
CSV yazma kodu **tek bir modülde** olur; başka hiçbir yerden dosyaya yazılmaz.
