# Backtest (h4, ayar: pb_cok_siki) — 60 coin, ~650 gün, komisyon+kayma sonrası net R

Üretim: 2026-12-17 12:38 UTC. Kurulum: aynı `engine.py`.
Not: türev/haber ajanları yok; yalnızca teknik motor. Geçmiş sonuç geleceği garanti etmez; evren bugünün en hacimli coinleri (hayatta kalma yanlılığı var).

## Genel
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Hepsi | 1061 | %52 | %15 | -28.7 | -0.027 | 0.95 |

## Yön
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| LONG | 302 | %45 | %12 | -55.1 | -0.182 | 0.69 |
| SHORT | 759 | %54 | %16 | +26.3 | +0.035 | 1.07 |

## Kurulum tipi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Geri çekilme (PB) | 1061 | %52 | %15 | -28.7 | -0.027 | 0.95 |
| Kırılım (BO) | 0 | - | - | - | - | - |
| Yatay piyasada aralık kırılımı (istisna) | 0 | - | - | - | - | - |

## Puan eşiği (güç ≥ X)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| güç ≥ 3.5 | 1061 | %52 | %15 | -28.7 | -0.027 | 0.95 |
| güç ≥ 4.5 | 820 | %54 | %16 | +22.2 | +0.027 | 1.06 |
| güç ≥ 5.0 | 573 | %53 | %14 | -2.6 | -0.005 | 0.99 |
| güç ≥ 5.5 | 385 | %52 | %15 | -6.5 | -0.017 | 0.97 |
| güç ≥ 6.0 | 170 | %51 | %15 | -6.1 | -0.036 | 0.93 |
| güç ≥ 6.5 | 37 | %62 | %24 | +10.7 | +0.288 | 1.73 |
| güç ≥ 7.0 | 0 | - | - | - | - | - |

## R:R (TP2) aralığı
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 1.8-2.2R | 0 | - | - | - | - | - |
| 2.2-2.8R | 121 | %55 | %18 | +2.0 | +0.017 | 1.04 |
| 2.8-3.6R | 940 | %51 | %14 | -30.7 | -0.033 | 0.94 |

## 4s ADX
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| ADX 0-18 | 94 | %51 | %16 | -5.4 | -0.058 | 0.89 |
| ADX 18-25 | 149 | %52 | %17 | +3.4 | +0.023 | 1.05 |
| ADX 25-35 | 318 | %51 | %14 | -16.4 | -0.052 | 0.90 |
| ADX 35-200 | 500 | %52 | %14 | -10.3 | -0.021 | 0.96 |

## Günlük/üst trend uyumu
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Aynı yönde | 1014 | %52 | %15 | -20.4 | -0.020 | 0.96 |
| Yatay | 47 | %45 | %13 | -8.3 | -0.176 | 0.70 |

## Stop mesafesi (ATR)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 0-1.0 ATR | 647 | %51 | %15 | -32.4 | -0.050 | 0.90 |
| 1.0-1.5 ATR | 414 | %53 | %14 | +3.7 | +0.009 | 1.02 |
| 1.5-2.0 ATR | 0 | - | - | - | - | - |
| 2.0-9 ATR | 0 | - | - | - | - | - |

## Çıkış nedeni
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| başa baş (TP1 sonrası) | 362 | %100 | %0 | +163.3 | +0.451 | - |
| hedef | 155 | %100 | %100 | +311.2 | +2.008 | - |
| stop | 513 | %0 | %0 | -537.3 | -1.047 | 0.00 |
| süre doldu | 31 | %97 | %0 | +34.0 | +1.097 | 189.92 |

## En kötü 5 / en iyi 5 coin (net R)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| XLM | 29 | %41 | %0 | -11.5 | -0.395 | 0.36 |
| TRUMP | 26 | %38 | %8 | -9.6 | -0.370 | 0.43 |
| WLD | 24 | %33 | %12 | -8.5 | -0.353 | 0.49 |
| AAVE | 31 | %45 | %6 | -8.2 | -0.264 | 0.54 |
| OKB | 18 | %33 | %11 | -7.2 | -0.398 | 0.43 |
| NEAR | 23 | %65 | %22 | +6.4 | +0.280 | 1.78 |
| GRAM | 6 | %100 | %50 | +7.2 | +1.199 | - |
| ONDO | 28 | %71 | %18 | +7.5 | +0.267 | 1.89 |
| ALGO | 32 | %66 | %19 | +7.7 | +0.242 | 1.67 |
| MON | 11 | %82 | %45 | +11.6 | +1.051 | 6.44 |

## Komisyon etkisi
Ortalama brüt beklenti +0.020R, ortalama komisyon+kayma payı 0.047R → net -0.027R.

## Yeni dönem (ayarları belirlerken görmediğimiz, son 95 günden ESKİ) ve eski dönem
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Yeni dönem — hepsi | 803 | %51 | %14 | -28.0 | -0.035 | 0.93 |
| Eski dönem — hepsi | 258 | %52 | %16 | -0.7 | -0.003 | 0.99 |
| Yeni dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 234 | %53 | %14 | -4.3 | -0.018 | 0.96 |
| Eski dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 90 | %52 | %17 | +2.4 | +0.027 | 1.05 |

## Zaman bölünmesi (walk-forward): eğitimde seç, testte doğrula
Eğitim: 710 işlem, test: 351 işlem.
| Tüm işlemler | İşlem | Kazanma | Beklenti | PF |
|---|---|---|---|---|
| Eğitim | 710 | %52 | -0.023 | 0.95 |
| Test | 351 | %51 | -0.036 | 0.93 |

En iyi eğitim filtreleri ve TEST sonuçları:
| Filtre | Eğitim işlem | Eğitim kazanma | Eğitim beklenti | TEST işlem | TEST kazanma | TEST beklenti | TEST PF |
|---|---|---|---|---|---|---|---|
| PB+BO, güç≥4.5, ADX≥25, R:R≥1.8, günlük uyumlu | 404 | %57 | +0.090 | 215 | %51 | -0.041 | 0.92 |
| PB+BO, güç≥4.5, ADX≥25, R:R≥2.2, günlük uyumlu | 404 | %57 | +0.090 | 215 | %51 | -0.041 | 0.92 |
| PB, güç≥4.5, ADX≥25, R:R≥1.8, günlük uyumlu | 404 | %57 | +0.090 | 215 | %51 | -0.041 | 0.92 |
| PB, güç≥4.5, ADX≥25, R:R≥2.2, günlük uyumlu | 404 | %57 | +0.090 | 215 | %51 | -0.041 | 0.92 |
| PB+BO, güç≥4.5, ADX≥25, R:R≥1.8 | 418 | %56 | +0.066 | 219 | %50 | -0.060 | 0.88 |
| PB+BO, güç≥4.5, ADX≥25, R:R≥2.2 | 418 | %56 | +0.066 | 219 | %50 | -0.060 | 0.88 |
| PB, güç≥4.5, ADX≥25, R:R≥1.8 | 418 | %56 | +0.066 | 219 | %50 | -0.060 | 0.88 |
| PB, güç≥4.5, ADX≥25, R:R≥2.2 | 418 | %56 | +0.066 | 219 | %50 | -0.060 | 0.88 |
| PB+BO, güç≥4.5, ADX≥0, R:R≥1.8, günlük uyumlu | 533 | %56 | +0.064 | 255 | %52 | -0.011 | 0.98 |
| PB+BO, güç≥4.5, ADX≥0, R:R≥2.2, günlük uyumlu | 533 | %56 | +0.064 | 255 | %52 | -0.011 | 0.98 |

## Yorum
1061 işlemde sıfıra yakın beklenti: işlem başına -0.027R, PF 0.95, maks. düşüş 56.4R. Segment tablolarında beklentisi pozitif ve örnek sayısı yeterli olan filtreleri canlıya alın.
