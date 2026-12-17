# Backtest özeti (h4) — 60 coin, ~650 gün

Net R = komisyon+kayma sonrası. 'Yeni dönem' = ayarları seçerken görmediğimiz, daha eski veri.

| Ayar | Dönem | İşlem | Kazanma | Net R | Beklenti | PF |
|---|---|---|---|---|---|---|
| temel | tümü | 2394 | %52 | -22.5 | -0.009 | 0.98 |
| temel | yeni dönem | 1824 | %50 | -97.4 | -0.053 | 0.90 |
| temel | eski dönem | 570 | %58 | +74.9 | +0.131 | 1.30 |
| pb_siki | tümü | 1515 | %51 | -49.6 | -0.033 | 0.94 |
| pb_siki | yeni dönem | 1131 | %50 | -71.5 | -0.063 | 0.88 |
| pb_siki | eski dönem | 384 | %54 | +21.9 | +0.057 | 1.12 |
| pb_cok_siki | tümü | 1061 | %52 | -28.7 | -0.027 | 0.95 |
| pb_cok_siki | yeni dönem | 803 | %51 | -28.0 | -0.035 | 0.93 |
| pb_cok_siki | eski dönem | 258 | %52 | -0.7 | -0.003 | 0.99 |

## Kontrol testi: rastgele giriş (aynı çıkış mantığı, aynı komisyon)
Giriş sinyali yok; zaman rastgele. 'yön' = yazı-tura yön, 'trend' = 16s trend yönünde. Gerçek strateji bunların belirgin üstünde değilse giriş sinyalinin katkısı yoktur.

| Test | Dönem | İşlem | Kazanma | Net R | Beklenti | PF |
|---|---|---|---|---|---|---|
| rastgele-yon (seed 1) | tümü | 2857 | %48 | -198.9 | -0.070 | 0.87 |
| rastgele-yon (seed 2) | tümü | 2884 | %49 | -182.7 | -0.063 | 0.88 |
| rastgele-yon (seed 3) | tümü | 2983 | %50 | -77.5 | -0.026 | 0.95 |
| rastgele-trend (seed 1) | tümü | 2412 | %52 | +73.1 | +0.030 | 1.06 |
| rastgele-trend (seed 2) | tümü | 2473 | %52 | +16.2 | +0.007 | 1.01 |
| rastgele-trend (seed 3) | tümü | 2486 | %52 | +36.5 | +0.015 | 1.03 |
