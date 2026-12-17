# Backtest özeti (hourly) — 10 coin, ~245 aktif gün

Net R = masraf varsayımı sonrası. Son 95 aktif gün holdout; eğitim dönemi holdout öncesi.
İlk 56 gün indikatör ısınmasıdır, performans hesabına girmez.

| Ayar | Dönem | İşlem | Kazanma | Net R | Beklenti | PF |
|---|---|---|---|---|---|---|
| temel | tümü | 572 | %48 | -112.2 | -0.196 | 0.67 |
| temel | eğitim | 289 | %48 | -57.5 | -0.199 | 0.67 |
| temel | holdout | 283 | %47 | -54.7 | -0.193 | 0.67 |
| pb_siki | tümü | 357 | %50 | -58.3 | -0.163 | 0.72 |
| pb_siki | eğitim | 172 | %51 | -24.9 | -0.145 | 0.74 |
| pb_siki | holdout | 185 | %49 | -33.4 | -0.181 | 0.69 |
| pb_cok_siki | tümü | 264 | %48 | -57.2 | -0.217 | 0.64 |
| pb_cok_siki | eğitim | 125 | %50 | -22.4 | -0.179 | 0.69 |
| pb_cok_siki | holdout | 139 | %46 | -34.8 | -0.251 | 0.60 |

## Kontrol testi: rastgele giriş (aynı çıkış mantığı, aynı komisyon)
Giriş sinyali yok; zaman rastgele. 'yön' = yazı-tura yön, 'trend' = 16s trend yönünde. Gerçek strateji bunların belirgin üstünde değilse giriş sinyalinin katkısı yoktur.

| Test | Dönem | İşlem | Kazanma | Net R | Beklenti | PF |
|---|---|---|---|---|---|---|
| rastgele-yon (seed 1) | tümü | 747 | %49 | -115.8 | -0.155 | 0.73 |
| rastgele-yon (seed 2) | tümü | 733 | %48 | -164.3 | -0.224 | 0.63 |
| rastgele-yon (seed 3) | tümü | 762 | %51 | -128.7 | -0.169 | 0.71 |
| rastgele-trend (seed 1) | tümü | 644 | %51 | -79.2 | -0.123 | 0.78 |
| rastgele-trend (seed 2) | tümü | 643 | %49 | -118.4 | -0.184 | 0.69 |
| rastgele-trend (seed 3) | tümü | 620 | %54 | -51.7 | -0.083 | 0.85 |
