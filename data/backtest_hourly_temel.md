# Backtest (hourly, ayar: temel) — 60 coin, ~275 gün, komisyon+kayma sonrası net R

Üretim: 2026-12-17 12:05 UTC. Kurulum: aynı `engine.py`.
Not: türev/haber ajanları yok; yalnızca teknik motor. Geçmiş sonuç geleceği garanti etmez; evren bugünün en hacimli coinleri (hayatta kalma yanlılığı var).

## Genel
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Hepsi | 3272 | %52 | %19 | -159.7 | -0.049 | 0.91 |

## Yön
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| LONG | 1102 | %51 | %19 | -72.0 | -0.065 | 0.88 |
| SHORT | 2170 | %52 | %19 | -87.7 | -0.040 | 0.92 |

## Kurulum tipi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Geri çekilme (PB) | 2644 | %53 | %20 | -67.3 | -0.025 | 0.95 |
| Kırılım (BO) | 628 | %45 | %15 | -92.4 | -0.147 | 0.74 |
| Yatay piyasada aralık kırılımı (istisna) | 25 | %52 | %20 | -0.5 | -0.020 | 0.96 |

## Puan eşiği (güç ≥ X)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| güç ≥ 3.5 | 3272 | %52 | %19 | -159.7 | -0.049 | 0.91 |
| güç ≥ 4.5 | 2519 | %52 | %19 | -62.8 | -0.025 | 0.95 |
| güç ≥ 5.0 | 1877 | %53 | %19 | -9.1 | -0.005 | 0.99 |
| güç ≥ 5.5 | 1262 | %52 | %19 | -6.6 | -0.005 | 0.99 |
| güç ≥ 6.0 | 734 | %51 | %18 | -6.3 | -0.009 | 0.98 |
| güç ≥ 6.5 | 257 | %48 | %17 | -11.4 | -0.044 | 0.92 |
| güç ≥ 7.0 | 165 | %46 | %16 | -16.6 | -0.100 | 0.82 |

## R:R (TP2) aralığı
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 1.8-2.2R | 785 | %49 | %25 | -89.0 | -0.113 | 0.80 |
| 2.2-2.8R | 622 | %52 | %20 | -35.3 | -0.057 | 0.89 |
| 2.8-3.6R | 1865 | %52 | %16 | -35.4 | -0.019 | 0.96 |

## 4s ADX
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| ADX 0-18 | 248 | %48 | %19 | -30.9 | -0.125 | 0.78 |
| ADX 18-25 | 650 | %50 | %19 | -52.0 | -0.080 | 0.85 |
| ADX 25-35 | 1021 | %54 | %21 | +8.4 | +0.008 | 1.02 |
| ADX 35-200 | 1353 | %51 | %18 | -85.1 | -0.063 | 0.88 |

## Günlük/üst trend uyumu
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Aynı yönde | 2640 | %51 | %19 | -119.1 | -0.045 | 0.91 |
| Yatay | 621 | %52 | %19 | -41.4 | -0.067 | 0.87 |

## Stop mesafesi (ATR)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 0-1.0 ATR | 1024 | %54 | %21 | -21.8 | -0.021 | 0.96 |
| 1.0-1.5 ATR | 1442 | %52 | %19 | -73.6 | -0.051 | 0.90 |
| 1.5-2.0 ATR | 624 | %51 | %18 | -16.2 | -0.026 | 0.95 |
| 2.0-9 ATR | 182 | %40 | %9 | -48.1 | -0.264 | 0.56 |

## Çıkış nedeni
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| başa baş (TP1 sonrası) | 998 | %99 | %0 | +404.8 | +0.406 | 176.37 |
| hedef | 623 | %100 | %100 | +1074.7 | +1.725 | - |
| stop | 1563 | %0 | %0 | -1700.7 | -1.088 | 0.00 |
| süre doldu | 88 | %82 | %0 | +61.6 | +0.700 | 11.79 |

## En kötü 5 / en iyi 5 coin (net R)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| BTC | 69 | %43 | %12 | -22.9 | -0.331 | 0.48 |
| ALGO | 61 | %39 | %10 | -20.8 | -0.341 | 0.48 |
| HYPE | 53 | %43 | %11 | -14.4 | -0.271 | 0.56 |
| AVAX | 69 | %43 | %17 | -14.3 | -0.207 | 0.67 |
| ICP | 73 | %45 | %18 | -12.4 | -0.170 | 0.71 |
| ADA | 72 | %60 | %22 | +8.8 | +0.122 | 1.28 |
| AAVE | 69 | %57 | %29 | +11.3 | +0.164 | 1.35 |
| BARD | 71 | %62 | %24 | +12.6 | +0.178 | 1.43 |
| MON | 71 | %65 | %21 | +13.6 | +0.191 | 1.52 |
| TRUMP | 54 | %63 | %30 | +14.1 | +0.261 | 1.65 |

## Komisyon etkisi
Ortalama brüt beklenti +0.042R, ortalama komisyon+kayma payı 0.091R → net -0.049R.

## Yeni dönem (ayarları belirlerken görmediğimiz, son 95 günden ESKİ) ve eski dönem
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Yeni dönem — hepsi | 1745 | %52 | %19 | -98.4 | -0.056 | 0.89 |
| Eski dönem — hepsi | 1527 | %51 | %19 | -61.3 | -0.040 | 0.92 |
| Yeni dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 262 | %52 | %18 | -6.5 | -0.025 | 0.95 |
| Eski dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 258 | %62 | %20 | +50.8 | +0.197 | 1.49 |

## Zaman bölünmesi (walk-forward): eğitimde seç, testte doğrula
Eğitim: 2184 işlem, test: 1088 işlem.
| Tüm işlemler | İşlem | Kazanma | Beklenti | PF |
|---|---|---|---|---|
| Eğitim | 2184 | %52 | -0.044 | 0.92 |
| Test | 1088 | %51 | -0.058 | 0.89 |

En iyi eğitim filtreleri ve TEST sonuçları:
| Filtre | Eğitim işlem | Eğitim kazanma | Eğitim beklenti | TEST işlem | TEST kazanma | TEST beklenti | TEST PF |
|---|---|---|---|---|---|---|---|
| PB, güç≥6.0, ADX≥0, R:R≥1.8, günlük uyumlu | 229 | %54 | +0.046 | 115 | %65 | +0.272 | 1.73 |
| PB, güç≥6.0, ADX≥0, R:R≥2.2, günlük uyumlu | 199 | %54 | +0.043 | 102 | %68 | +0.318 | 1.92 |
| PB, güç≥6.0, ADX≥25, R:R≥1.8, günlük uyumlu | 216 | %55 | +0.043 | 102 | %70 | +0.383 | 2.18 |
| PB, güç≥6.0, ADX≥0, R:R≥1.8 | 230 | %54 | +0.041 | 115 | %65 | +0.272 | 1.73 |
| PB, güç≥5.5, ADX≥18, R:R≥2.2 | 383 | %54 | +0.041 | 240 | %64 | +0.204 | 1.54 |
| PB, güç≥6.0, ADX≥25, R:R≥2.2, günlük uyumlu | 186 | %55 | +0.039 | 91 | %71 | +0.418 | 2.37 |
| PB, güç≥4.5, ADX≥0, R:R≥2.2, günlük uyumlu | 773 | %55 | +0.039 | 499 | %59 | +0.094 | 1.22 |
| PB, güç≥5.5, ADX≥18, R:R≥1.8 | 487 | %54 | +0.039 | 289 | %62 | +0.160 | 1.4 |
| PB, güç≥6.0, ADX≥0, R:R≥2.2 | 200 | %54 | +0.038 | 102 | %68 | +0.318 | 1.92 |
| PB, güç≥6.0, ADX≥25, R:R≥1.8 | 217 | %55 | +0.038 | 102 | %70 | +0.383 | 2.18 |

## Yorum
3272 işlemde sıfıra yakın beklenti: işlem başına -0.049R, PF 0.91, maks. düşüş 174.5R. Segment tablolarında beklentisi pozitif ve örnek sayısı yeterli olan filtreleri canlıya alın.
