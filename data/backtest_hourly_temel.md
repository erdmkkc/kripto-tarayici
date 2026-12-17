# Backtest (hourly, ayar: temel) — 25 coin, ~95 gün, komisyon+kayma sonrası net R

Üretim: 2026-12-17 17:10 UTC. Kurulum: aynı `engine.py`.
Not: türev/haber ajanları yok; yalnızca teknik motor. Geçmiş sonuç geleceği garanti etmez; evren bugünün en hacimli coinleri (hayatta kalma yanlılığı var).

## Genel
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Hepsi | 614 | %52 | %19 | -17.0 | -0.028 | 0.95 |

## Yön
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| LONG | 156 | %53 | %19 | -4.5 | -0.029 | 0.94 |
| SHORT | 458 | %52 | %19 | -12.5 | -0.027 | 0.95 |

## Kurulum tipi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Geri çekilme (PB) | 506 | %55 | %19 | +4.0 | +0.008 | 1.02 |
| Kırılım (BO) | 108 | %41 | %15 | -21.0 | -0.195 | 0.68 |
| Yatay piyasada aralık kırılımı (istisna) | 1 | %0 | %0 | -1.2 | -1.157 | 0.00 |

## Puan eşiği (güç ≥ X)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| güç ≥ 3.5 | 614 | %52 | %19 | -17.0 | -0.028 | 0.95 |
| güç ≥ 4.5 | 481 | %53 | %18 | -4.4 | -0.009 | 0.98 |
| güç ≥ 5.0 | 359 | %54 | %18 | +4.3 | +0.012 | 1.02 |
| güç ≥ 5.5 | 242 | %52 | %19 | +1.0 | +0.004 | 1.01 |
| güç ≥ 6.0 | 131 | %46 | %15 | -12.5 | -0.096 | 0.83 |
| güç ≥ 6.5 | 55 | %51 | %18 | +1.3 | +0.023 | 1.04 |
| güç ≥ 7.0 | 38 | %53 | %21 | +3.5 | +0.091 | 1.19 |

## R:R (TP2) aralığı
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 1.8-2.2R | 130 | %50 | %25 | -11.7 | -0.090 | 0.83 |
| 2.2-2.8R | 120 | %52 | %24 | -3.2 | -0.026 | 0.95 |
| 2.8-3.6R | 364 | %53 | %15 | -2.1 | -0.006 | 0.99 |

## 4s ADX
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| ADX 0-18 | 36 | %58 | %22 | +3.4 | +0.095 | 1.21 |
| ADX 18-25 | 129 | %51 | %19 | -6.8 | -0.052 | 0.90 |
| ADX 25-35 | 164 | %56 | %21 | +9.9 | +0.060 | 1.13 |
| ADX 35-200 | 285 | %50 | %16 | -23.5 | -0.083 | 0.85 |

## Günlük/üst trend uyumu
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Aynı yönde | 534 | %52 | %19 | -6.4 | -0.012 | 0.98 |
| Yatay | 80 | %51 | %14 | -10.6 | -0.132 | 0.75 |


## BTC 4s rejimi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| BTC up | 123 | %53 | %20 | -0.1 | -0.001 | 1.00 |
| BTC down | 421 | %52 | %19 | -5.5 | -0.013 | 0.97 |
| BTC range | 39 | %49 | %13 | -5.9 | -0.151 | 0.72 |
| BTC - | 31 | %52 | %10 | -5.5 | -0.178 | 0.65 |
## Stop mesafesi (ATR)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 0-1.0 ATR | 173 | %61 | %21 | +16.8 | +0.097 | 1.23 |
| 1.0-1.5 ATR | 291 | %49 | %18 | -21.8 | -0.075 | 0.86 |
| 1.5-2.0 ATR | 119 | %48 | %16 | -10.5 | -0.088 | 0.84 |
| 2.0-9 ATR | 31 | %48 | %16 | -1.6 | -0.050 | 0.91 |

## Çıkış nedeni
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| başa baş (TP1 sonrası) | 185 | %99 | %0 | +76.2 | +0.412 | 292.66 |
| hedef | 114 | %100 | %100 | +197.4 | +1.731 | - |
| stop | 289 | %0 | %0 | -309.5 | -1.071 | 0.00 |
| süre doldu | 26 | %88 | %0 | +18.9 | +0.727 | 15.76 |

## En kötü 5 / en iyi 5 coin (net R)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| STRK | 27 | %37 | %4 | -11.0 | -0.406 | 0.39 |
| HYPE | 26 | %38 | %8 | -10.2 | -0.393 | 0.41 |
| DOGE | 35 | %40 | %17 | -10.1 | -0.288 | 0.56 |
| WLD | 37 | %41 | %16 | -8.1 | -0.218 | 0.64 |
| BTC | 31 | %52 | %10 | -5.5 | -0.178 | 0.65 |
| EDEN | 17 | %59 | %24 | +2.4 | +0.144 | 1.33 |
| PEPE | 10 | %50 | %50 | +3.4 | +0.345 | 1.66 |
| TRUMP | 22 | %64 | %18 | +4.2 | +0.190 | 1.49 |
| NEAR | 24 | %67 | %21 | +5.8 | +0.240 | 1.68 |
| LTC | 31 | %68 | %29 | +10.1 | +0.326 | 1.98 |

## Komisyon etkisi
Ortalama brüt beklenti +0.051R, ortalama komisyon+kayma payı 0.078R → net -0.028R.

## Yeni dönem (ayarları belirlerken görmediğimiz, son 95 günden ESKİ) ve eski dönem
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Yeni dönem — hepsi | 2 | %100 | %0 | +0.9 | +0.431 | - |
| Eski dönem — hepsi | 612 | %52 | %19 | -17.9 | -0.029 | 0.94 |
| Yeni dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 0 | - | - | - | - | - |
| Eski dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 97 | %62 | %20 | +18.6 | +0.192 | 1.48 |

## Zaman bölünmesi (walk-forward): eğitim, embargo, test
Eğitim: 364 işlem, test: 195 işlem, sınır çevresindeki embargo dönemi çıkarıldı (55 işlem).
| Tüm işlemler | İşlem | Kazanma | Beklenti | PF |
|---|---|---|---|---|
| Eğitim | 364 | %54 | -0.024 | 0.95 |
| Test | 195 | %45 | -0.172 | 0.7 |

En iyi eğitim filtreleri ve TEST sonuçları:
| Filtre | Eğitim işlem | Eğitim kazanma | Eğitim beklenti | TEST işlem | TEST kazanma | TEST beklenti | TEST PF |
|---|---|---|---|---|---|---|---|
| PB, güç≥4.5, ADX≥18, R:R≥2.2, günlük uyumlu | 130 | %62 | +0.189 | 87 | %53 | -0.071 | 0.86 |
| PB, güç≥4.5, ADX≥25, R:R≥2.2, günlük uyumlu | 102 | %60 | +0.185 | 71 | %48 | -0.202 | 0.64 |
| PB, güç≥4.5, ADX≥0, R:R≥2.2, günlük uyumlu | 138 | %62 | +0.182 | 92 | %53 | -0.076 | 0.85 |
| PB, güç≥4.5, ADX≥25, R:R≥2.2 | 120 | %60 | +0.144 | 72 | %49 | -0.171 | 0.69 |
| PB, güç≥4.5, ADX≥0, R:R≥2.2 | 167 | %60 | +0.126 | 93 | %54 | -0.053 | 0.89 |
| PB, güç≥4.5, ADX≥18, R:R≥2.2 | 157 | %61 | +0.124 | 88 | %53 | -0.047 | 0.91 |
| PB+BO, güç≥4.5, ADX≥25, R:R≥2.2, günlük uyumlu | 135 | %56 | +0.119 | 95 | %42 | -0.287 | 0.53 |
| PB+BO, güç≥4.5, ADX≥18, R:R≥2.2, günlük uyumlu | 175 | %58 | +0.115 | 123 | %46 | -0.188 | 0.67 |
| PB, güç≥4.5, ADX≥25, R:R≥1.8, günlük uyumlu | 138 | %59 | +0.113 | 85 | %51 | -0.110 | 0.79 |
| PB+BO, güç≥4.5, ADX≥0, R:R≥2.2, günlük uyumlu | 183 | %58 | +0.112 | 128 | %46 | -0.187 | 0.67 |

## Yorum
614 işlemde sıfıra yakın beklenti: işlem başına -0.028R, PF 0.95, maks. düşüş 47.6R. Segment tablolarında beklentisi pozitif ve örnek sayısı yeterli olan filtreleri canlıya alın.
