# Backtest (hourly) — 25 coin, ~95 gün, komisyon+kayma sonrası net R

Üretim: 2026-12-17 11:37 UTC. Kurulum: aynı `engine.py`.
Not: türev/haber ajanları yok; yalnızca teknik motor. Geçmiş sonuç geleceği garanti etmez; evren bugünün en hacimli coinleri (hayatta kalma yanlılığı var).

## Genel
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Hepsi | 585 | %52 | %17 | -17.6 | -0.030 | 0.94 |

## Yön
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| LONG | 133 | %53 | %16 | -5.0 | -0.038 | 0.92 |
| SHORT | 452 | %52 | %18 | -12.6 | -0.028 | 0.95 |

## Kurulum tipi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Geri çekilme (PB) | 476 | %54 | %17 | -7.7 | -0.016 | 0.97 |
| Kırılım (BO) | 109 | %45 | %17 | -9.9 | -0.091 | 0.84 |
| Yatay piyasada aralık kırılımı (istisna) | 1 | %0 | %0 | -1.2 | -1.157 | 0.00 |

## Puan eşiği (güç ≥ X)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| güç ≥ 3.5 | 585 | %52 | %17 | -17.6 | -0.030 | 0.94 |
| güç ≥ 4.5 | 458 | %55 | %18 | +7.9 | +0.017 | 1.04 |
| güç ≥ 5.0 | 351 | %55 | %19 | +16.7 | +0.048 | 1.10 |
| güç ≥ 5.5 | 244 | %55 | %19 | +14.5 | +0.060 | 1.12 |
| güç ≥ 6.0 | 133 | %50 | %17 | +3.0 | +0.023 | 1.04 |
| güç ≥ 6.5 | 54 | %54 | %19 | +5.5 | +0.102 | 1.21 |
| güç ≥ 7.0 | 34 | %56 | %24 | +6.2 | +0.181 | 1.40 |

## R:R (TP2) aralığı
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 1.8-2.2R | 119 | %46 | %22 | -19.8 | -0.166 | 0.71 |
| 2.2-2.8R | 101 | %53 | %23 | -0.9 | -0.009 | 0.98 |
| 2.8-3.6R | 365 | %54 | %15 | +3.1 | +0.008 | 1.02 |

## 4s ADX
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| ADX 0-18 | 43 | %53 | %21 | +0.4 | +0.009 | 1.02 |
| ADX 18-25 | 118 | %50 | %16 | -11.8 | -0.100 | 0.81 |
| ADX 25-35 | 154 | %58 | %20 | +17.7 | +0.115 | 1.26 |
| ADX 35-200 | 270 | %50 | %16 | -23.9 | -0.089 | 0.83 |

## Günlük/üst trend uyumu
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Aynı yönde | 493 | %53 | %18 | -9.3 | -0.019 | 0.96 |
| Yatay | 92 | %52 | %15 | -8.3 | -0.090 | 0.83 |

## Stop mesafesi (ATR)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 0-1.0 ATR | 169 | %63 | %21 | +21.0 | +0.124 | 1.31 |
| 1.0-1.5 ATR | 272 | %49 | %16 | -24.8 | -0.091 | 0.83 |
| 1.5-2.0 ATR | 118 | %47 | %17 | -10.2 | -0.086 | 0.84 |
| 2.0-9 ATR | 26 | %42 | %15 | -3.6 | -0.138 | 0.77 |

## Çıkış nedeni
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| başa baş (TP1 sonrası) | 183 | %99 | %0 | +75.1 | +0.410 | 288.32 |
| hedef | 102 | %100 | %100 | +180.3 | +1.768 | - |
| stop | 275 | %0 | %0 | -294.7 | -1.072 | 0.00 |
| süre doldu | 25 | %92 | %0 | +21.6 | +0.865 | 33.01 |

## En kötü 5 / en iyi 5 coin (net R)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| HYPE | 24 | %38 | %8 | -9.5 | -0.398 | 0.41 |
| DOGE | 31 | %39 | %16 | -9.4 | -0.304 | 0.55 |
| WLD | 37 | %41 | %16 | -8.1 | -0.218 | 0.64 |
| O | 17 | %35 | %12 | -6.7 | -0.395 | 0.43 |
| STRK | 20 | %45 | %5 | -4.6 | -0.232 | 0.60 |
| TRUMP | 20 | %60 | %15 | +2.6 | +0.130 | 1.30 |
| EDEN | 20 | %65 | %20 | +3.7 | +0.185 | 1.50 |
| GRVT | 23 | %61 | %22 | +6.0 | +0.263 | 1.63 |
| PEPE | 10 | %60 | %60 | +6.4 | +0.640 | 2.54 |
| LTC | 31 | %68 | %29 | +9.4 | +0.302 | 1.87 |

## Zaman bölünmesi (walk-forward): eğitimde seç, testte doğrula
Eğitim: 391 işlem, test: 194 işlem.
| Tüm işlemler | İşlem | Kazanma | Beklenti | PF |
|---|---|---|---|---|
| Eğitim | 391 | %56 | +0.038 | 1.08 |
| Test | 194 | %46 | -0.167 | 0.71 |

En iyi eğitim filtreleri ve TEST sonuçları:
| Filtre | Eğitim işlem | Eğitim kazanma | Eğitim beklenti | TEST işlem | TEST kazanma | TEST beklenti | TEST PF |
|---|---|---|---|---|---|---|---|
| BO, güç≥6.0, ADX≥25, R:R≥1.8 | 39 | %62 | +0.352 | 24 | %25 | -0.539 | 0.31 |
| BO, güç≥6.0, ADX≥25, R:R≥2.2 | 38 | %61 | +0.349 | 23 | %26 | -0.515 | 0.33 |
| PB, güç≥5.5, ADX≥25, R:R≥2.2, günlük uyumlu | 72 | %68 | +0.342 | 27 | %63 | +0.218 | 1.55 |
| PB, güç≥5.5, ADX≥25, R:R≥2.2 | 76 | %67 | +0.326 | 27 | %63 | +0.218 | 1.55 |
| PB+BO, güç≥5.5, ADX≥25, R:R≥2.2, günlük uyumlu | 108 | %65 | +0.312 | 50 | %46 | -0.119 | 0.79 |
| BO, güç≥6.0, ADX≥0, R:R≥1.8 | 44 | %59 | +0.308 | 28 | %21 | -0.613 | 0.25 |
| BO, güç≥6.0, ADX≥18, R:R≥1.8 | 44 | %59 | +0.308 | 28 | %21 | -0.613 | 0.25 |
| BO, güç≥6.0, ADX≥0, R:R≥2.2 | 43 | %58 | +0.304 | 27 | %22 | -0.595 | 0.26 |
| BO, güç≥6.0, ADX≥18, R:R≥2.2 | 43 | %58 | +0.304 | 27 | %22 | -0.595 | 0.26 |
| PB+BO, güç≥5.5, ADX≥25, R:R≥2.2 | 117 | %63 | +0.298 | 50 | %46 | -0.119 | 0.79 |

## Yorum
585 işlemde sıfıra yakın beklenti: işlem başına -0.030R, PF 0.94, maks. düşüş 40.9R. Segment tablolarında beklentisi pozitif ve örnek sayısı yeterli olan filtreleri canlıya alın.
