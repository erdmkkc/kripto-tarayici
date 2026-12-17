# Backtest (hourly, ayar: pb_siki) — 25 coin, ~95 gün, komisyon+kayma sonrası net R

Üretim: 2026-12-17 17:11 UTC. Kurulum: aynı `engine.py`.
Not: türev/haber ajanları yok; yalnızca teknik motor. Geçmiş sonuç geleceği garanti etmez; evren bugünün en hacimli coinleri (hayatta kalma yanlılığı var).

## Genel
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Hepsi | 421 | %54 | %17 | -4.4 | -0.011 | 0.98 |

## Yön
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| LONG | 93 | %48 | %18 | -9.0 | -0.097 | 0.82 |
| SHORT | 328 | %55 | %17 | +4.6 | +0.014 | 1.03 |

## Kurulum tipi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Geri çekilme (PB) | 421 | %54 | %17 | -4.4 | -0.011 | 0.98 |
| Kırılım (BO) | 0 | - | - | - | - | - |
| Yatay piyasada aralık kırılımı (istisna) | 0 | - | - | - | - | - |

## Puan eşiği (güç ≥ X)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| güç ≥ 3.5 | 421 | %54 | %17 | -4.4 | -0.011 | 0.98 |
| güç ≥ 4.5 | 319 | %56 | %18 | +11.9 | +0.037 | 1.08 |
| güç ≥ 5.0 | 226 | %58 | %20 | +22.0 | +0.097 | 1.22 |
| güç ≥ 5.5 | 139 | %60 | %20 | +20.4 | +0.147 | 1.34 |
| güç ≥ 6.0 | 54 | %54 | %15 | +1.2 | +0.022 | 1.05 |
| güç ≥ 6.5 | 10 | %50 | %10 | -1.7 | -0.171 | 0.68 |
| güç ≥ 7.0 | 2 | %100 | %0 | +0.9 | +0.429 | - |

## R:R (TP2) aralığı
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 1.8-2.2R | 0 | - | - | - | - | - |
| 2.2-2.8R | 116 | %53 | %27 | +3.2 | +0.027 | 1.05 |
| 2.8-3.6R | 305 | %54 | %14 | -7.6 | -0.025 | 0.95 |

## 4s ADX
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| ADX 0-18 | 24 | %75 | %29 | +11.3 | +0.472 | 2.80 |
| ADX 18-25 | 75 | %61 | %20 | +9.6 | +0.128 | 1.32 |
| ADX 25-35 | 103 | %54 | %16 | +1.4 | +0.014 | 1.03 |
| ADX 35-200 | 219 | %48 | %16 | -26.8 | -0.122 | 0.78 |

## Günlük/üst trend uyumu
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Aynı yönde | 365 | %53 | %18 | +0.6 | +0.002 | 1.00 |
| Yatay | 56 | %55 | %11 | -5.0 | -0.089 | 0.82 |


## BTC 4s rejimi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| BTC up | 72 | %51 | %21 | -1.3 | -0.018 | 0.97 |
| BTC down | 307 | %55 | %17 | +3.6 | +0.012 | 1.02 |
| BTC range | 22 | %41 | %14 | -5.9 | -0.268 | 0.57 |
| BTC - | 20 | %55 | %15 | -0.9 | -0.043 | 0.91 |
## Stop mesafesi (ATR)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 0-1.0 ATR | 176 | %62 | %19 | +20.0 | +0.114 | 1.27 |
| 1.0-1.5 ATR | 241 | %47 | %17 | -24.1 | -0.100 | 0.82 |
| 1.5-2.0 ATR | 4 | %75 | %0 | -0.4 | -0.088 | 0.74 |
| 2.0-9 ATR | 0 | - | - | - | - | - |

## Çıkış nedeni
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| başa baş (TP1 sonrası) | 143 | %99 | %0 | +58.3 | +0.408 | 223.95 |
| hedef | 73 | %100 | %100 | +134.5 | +1.843 | - |
| stop | 192 | %0 | %0 | -207.2 | -1.079 | 0.00 |
| süre doldu | 13 | %85 | %0 | +10.0 | +0.771 | 15.58 |

## En kötü 5 / en iyi 5 coin (net R)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| SOL | 22 | %45 | %9 | -6.3 | -0.286 | 0.52 |
| STRK | 16 | %44 | %0 | -5.9 | -0.369 | 0.38 |
| ETH | 23 | %48 | %17 | -3.4 | -0.148 | 0.75 |
| DOGE | 18 | %44 | %17 | -3.3 | -0.185 | 0.70 |
| PIEVERSE | 7 | %29 | %14 | -3.0 | -0.430 | 0.44 |
| O | 12 | %67 | %25 | +2.7 | +0.229 | 1.63 |
| SUI | 15 | %67 | %20 | +3.5 | +0.230 | 1.66 |
| RIVER | 14 | %64 | %21 | +3.8 | +0.268 | 1.71 |
| ENA | 24 | %54 | %29 | +4.6 | +0.193 | 1.40 |
| LTC | 22 | %68 | %27 | +6.2 | +0.281 | 1.86 |

## Komisyon etkisi
Ortalama brüt beklenti +0.075R, ortalama komisyon+kayma payı 0.085R → net -0.011R.

## Yeni dönem (ayarları belirlerken görmediğimiz, son 95 günden ESKİ) ve eski dönem
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Yeni dönem — hepsi | 0 | - | - | - | - | - |
| Eski dönem — hepsi | 421 | %54 | %17 | -4.4 | -0.011 | 0.98 |
| Yeni dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 0 | - | - | - | - | - |
| Eski dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 112 | %59 | %21 | +16.3 | +0.145 | 1.33 |

## Zaman bölünmesi (walk-forward): eğitim, embargo, test
Eğitim: 247 işlem, test: 134 işlem, sınır çevresindeki embargo dönemi çıkarıldı (40 işlem).
| Tüm işlemler | İşlem | Kazanma | Beklenti | PF |
|---|---|---|---|---|
| Eğitim | 247 | %53 | -0.023 | 0.95 |
| Test | 134 | %51 | -0.090 | 0.83 |

En iyi eğitim filtreleri ve TEST sonuçları:
| Filtre | Eğitim işlem | Eğitim kazanma | Eğitim beklenti | TEST işlem | TEST kazanma | TEST beklenti | TEST PF |
|---|---|---|---|---|---|---|---|
| PB+BO, güç≥4.5, ADX≥18, R:R≥1.8, günlük uyumlu | 142 | %58 | +0.143 | 98 | %50 | -0.143 | 0.73 |
| PB+BO, güç≥4.5, ADX≥18, R:R≥2.2, günlük uyumlu | 142 | %58 | +0.143 | 98 | %50 | -0.143 | 0.73 |
| PB, güç≥4.5, ADX≥18, R:R≥1.8, günlük uyumlu | 142 | %58 | +0.143 | 98 | %50 | -0.143 | 0.73 |
| PB, güç≥4.5, ADX≥18, R:R≥2.2, günlük uyumlu | 142 | %58 | +0.143 | 98 | %50 | -0.143 | 0.73 |
| PB+BO, güç≥4.5, ADX≥0, R:R≥1.8, günlük uyumlu | 149 | %58 | +0.136 | 103 | %51 | -0.117 | 0.77 |
| PB+BO, güç≥4.5, ADX≥0, R:R≥2.2, günlük uyumlu | 149 | %58 | +0.136 | 103 | %51 | -0.117 | 0.77 |
| PB, güç≥4.5, ADX≥0, R:R≥1.8, günlük uyumlu | 149 | %58 | +0.136 | 103 | %51 | -0.117 | 0.77 |
| PB, güç≥4.5, ADX≥0, R:R≥2.2, günlük uyumlu | 149 | %58 | +0.136 | 103 | %51 | -0.117 | 0.77 |
| PB+BO, güç≥4.5, ADX≥25, R:R≥1.8, günlük uyumlu | 114 | %55 | +0.117 | 75 | %45 | -0.280 | 0.52 |
| PB+BO, güç≥4.5, ADX≥25, R:R≥2.2, günlük uyumlu | 114 | %55 | +0.117 | 75 | %45 | -0.280 | 0.52 |

## Yorum
421 işlemde sıfıra yakın beklenti: işlem başına -0.011R, PF 0.98, maks. düşüş 24.7R. Segment tablolarında beklentisi pozitif ve örnek sayısı yeterli olan filtreleri canlıya alın.
