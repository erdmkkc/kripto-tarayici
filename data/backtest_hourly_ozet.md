# Backtest özeti (hourly) — 25 coin, ~95 gün

Net R = komisyon+kayma sonrası. 'Yeni dönem' = ayarları seçerken görmediğimiz, daha eski veri.

| Ayar | Dönem | İşlem | Kazanma | Net R | Beklenti | PF |
|---|---|---|---|---|---|---|
| temel | tümü | 614 | %52 | -17.0 | -0.028 | 0.95 |
| temel | yeni dönem | 2 | %100 | +0.9 | +0.431 | - |
| temel | eski dönem | 612 | %52 | -17.9 | -0.029 | 0.94 |
| pb_siki | tümü | 421 | %54 | -4.4 | -0.011 | 0.98 |
| pb_siki | yeni dönem | 0 | - | - | - | - |
| pb_siki | eski dönem | 421 | %54 | -4.4 | -0.011 | 0.98 |
| pb_cok_siki | tümü | 289 | %52 | -12.8 | -0.044 | 0.91 |
| pb_cok_siki | yeni dönem | 0 | - | - | - | - |
| pb_cok_siki | eski dönem | 289 | %52 | -12.8 | -0.044 | 0.91 |

## Kontrol testi: rastgele giriş (aynı çıkış mantığı, aynı komisyon)
Giriş sinyali yok; zaman rastgele. 'yön' = yazı-tura yön, 'trend' = 16s trend yönünde. Gerçek strateji bunların belirgin üstünde değilse giriş sinyalinin katkısı yoktur.

| Test | Dönem | İşlem | Kazanma | Net R | Beklenti | PF |
|---|---|---|---|---|---|---|
| rastgele-yon (seed 1) | tümü | 771 | %53 | +17.4 | +0.023 | 1.05 |
| rastgele-yon (seed 2) | tümü | 776 | %47 | -113.3 | -0.146 | 0.74 |
| rastgele-yon (seed 3) | tümü | 783 | %49 | -61.0 | -0.078 | 0.86 |
| rastgele-trend (seed 1) | tümü | 687 | %57 | +47.8 | +0.070 | 1.15 |
| rastgele-trend (seed 2) | tümü | 682 | %52 | +1.0 | +0.001 | 1.00 |
| rastgele-trend (seed 3) | tümü | 672 | %52 | +1.2 | +0.002 | 1.00 |
