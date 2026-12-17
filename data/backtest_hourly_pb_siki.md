# Backtest (hourly, ayar: pb_siki) — 60 coin, ~275 gün, komisyon+kayma sonrası net R

Üretim: 2026-12-17 12:10 UTC. Kurulum: aynı `engine.py`.
Not: türev/haber ajanları yok; yalnızca teknik motor. Geçmiş sonuç geleceği garanti etmez; evren bugünün en hacimli coinleri (hayatta kalma yanlılığı var).

## Genel
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Hepsi | 2082 | %53 | %18 | -51.0 | -0.024 | 0.95 |

## Yön
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| LONG | 645 | %49 | %15 | -78.4 | -0.122 | 0.78 |
| SHORT | 1437 | %55 | %19 | +27.5 | +0.019 | 1.04 |

## Kurulum tipi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Geri çekilme (PB) | 2082 | %53 | %18 | -51.0 | -0.024 | 0.95 |
| Kırılım (BO) | 0 | - | - | - | - | - |
| Yatay piyasada aralık kırılımı (istisna) | 0 | - | - | - | - | - |

## Puan eşiği (güç ≥ X)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| güç ≥ 3.5 | 2082 | %53 | %18 | -51.0 | -0.024 | 0.95 |
| güç ≥ 4.5 | 1560 | %54 | %18 | +6.2 | +0.004 | 1.01 |
| güç ≥ 5.0 | 1096 | %55 | %19 | +36.1 | +0.033 | 1.07 |
| güç ≥ 5.5 | 686 | %55 | %19 | +34.4 | +0.050 | 1.10 |
| güç ≥ 6.0 | 317 | %56 | %19 | +27.7 | +0.088 | 1.19 |
| güç ≥ 6.5 | 76 | %54 | %17 | +2.7 | +0.036 | 1.07 |
| güç ≥ 7.0 | 9 | %67 | %0 | -0.6 | -0.069 | 0.81 |

## R:R (TP2) aralığı
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 1.8-2.2R | 0 | - | - | - | - | - |
| 2.2-2.8R | 566 | %54 | %21 | -21.5 | -0.038 | 0.93 |
| 2.8-3.6R | 1516 | %53 | %16 | -29.5 | -0.019 | 0.96 |

## 4s ADX
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| ADX 0-18 | 145 | %57 | %23 | +12.3 | +0.085 | 1.18 |
| ADX 18-25 | 349 | %53 | %17 | -10.0 | -0.029 | 0.94 |
| ADX 25-35 | 634 | %54 | %21 | +20.7 | +0.033 | 1.06 |
| ADX 35-200 | 954 | %52 | %15 | -74.0 | -0.078 | 0.85 |

## Günlük/üst trend uyumu
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Aynı yönde | 1693 | %53 | %18 | -19.7 | -0.012 | 0.98 |
| Yatay | 389 | %52 | %16 | -31.3 | -0.080 | 0.85 |

## Stop mesafesi (ATR)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 0-1.0 ATR | 884 | %53 | %19 | -26.8 | -0.030 | 0.94 |
| 1.0-1.5 ATR | 1185 | %54 | %16 | -21.9 | -0.018 | 0.96 |
| 1.5-2.0 ATR | 13 | %54 | %8 | -2.3 | -0.175 | 0.66 |
| 2.0-9 ATR | 0 | - | - | - | - | - |

## Çıkış nedeni
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| başa baş (TP1 sonrası) | 713 | %99 | %0 | +285.7 | +0.401 | 124.80 |
| hedef | 367 | %100 | %100 | +685.0 | +1.866 | - |
| stop | 963 | %0 | %0 | -1054.6 | -1.095 | 0.00 |
| süre doldu | 39 | %87 | %0 | +32.9 | +0.844 | 33.00 |

## En kötü 5 / en iyi 5 coin (net R)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| SENT | 33 | %39 | %6 | -12.1 | -0.366 | 0.44 |
| HYPE | 35 | %43 | %11 | -10.4 | -0.298 | 0.52 |
| BTC | 45 | %49 | %13 | -9.6 | -0.214 | 0.62 |
| TRX | 38 | %47 | %21 | -7.6 | -0.201 | 0.68 |
| ARB | 51 | %55 | %6 | -7.4 | -0.145 | 0.69 |
| XLM | 41 | %66 | %20 | +6.6 | +0.161 | 1.42 |
| INJ | 40 | %58 | %22 | +7.3 | +0.183 | 1.40 |
| USELESS | 40 | %60 | %22 | +7.4 | +0.185 | 1.44 |
| XPL | 32 | %62 | %28 | +7.9 | +0.248 | 1.63 |
| TRUMP | 42 | %60 | %24 | +8.8 | +0.210 | 1.48 |

## Komisyon etkisi
Ortalama brüt beklenti +0.074R, ortalama komisyon+kayma payı 0.098R → net -0.024R.

## Yeni dönem (ayarları belirlerken görmediğimiz, son 95 günden ESKİ) ve eski dönem
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Yeni dönem — hepsi | 1088 | %53 | %18 | -39.9 | -0.037 | 0.93 |
| Eski dönem — hepsi | 994 | %53 | %18 | -11.1 | -0.011 | 0.98 |
| Yeni dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 292 | %50 | %17 | -21.4 | -0.073 | 0.87 |
| Eski dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 268 | %59 | %20 | +36.1 | +0.135 | 1.31 |

## Zaman bölünmesi (walk-forward): eğitimde seç, testte doğrula
Eğitim: 1394 işlem, test: 688 işlem.
| Tüm işlemler | İşlem | Kazanma | Beklenti | PF |
|---|---|---|---|---|
| Eğitim | 1394 | %53 | -0.019 | 0.96 |
| Test | 688 | %53 | -0.036 | 0.93 |

En iyi eğitim filtreleri ve TEST sonuçları:
| Filtre | Eğitim işlem | Eğitim kazanma | Eğitim beklenti | TEST işlem | TEST kazanma | TEST beklenti | TEST PF |
|---|---|---|---|---|---|---|---|
| PB+BO, güç≥4.5, ADX≥0, R:R≥1.8, günlük uyumlu | 838 | %54 | +0.006 | 505 | %56 | +0.034 | 1.07 |
| PB+BO, güç≥4.5, ADX≥0, R:R≥2.2, günlük uyumlu | 838 | %54 | +0.006 | 505 | %56 | +0.034 | 1.07 |
| PB, güç≥4.5, ADX≥0, R:R≥1.8, günlük uyumlu | 838 | %54 | +0.006 | 505 | %56 | +0.034 | 1.07 |
| PB, güç≥4.5, ADX≥0, R:R≥2.2, günlük uyumlu | 838 | %54 | +0.006 | 505 | %56 | +0.034 | 1.07 |
| PB+BO, güç≥4.5, ADX≥18, R:R≥1.8, günlük uyumlu | 789 | %54 | +0.001 | 472 | %56 | +0.024 | 1.05 |
| PB+BO, güç≥4.5, ADX≥18, R:R≥2.2, günlük uyumlu | 789 | %54 | +0.001 | 472 | %56 | +0.024 | 1.05 |
| PB, güç≥4.5, ADX≥18, R:R≥1.8, günlük uyumlu | 789 | %54 | +0.001 | 472 | %56 | +0.024 | 1.05 |
| PB, güç≥4.5, ADX≥18, R:R≥2.2, günlük uyumlu | 789 | %54 | +0.001 | 472 | %56 | +0.024 | 1.05 |

## Yorum
2082 işlemde sıfıra yakın beklenti: işlem başına -0.024R, PF 0.95, maks. düşüş 80.3R. Segment tablolarında beklentisi pozitif ve örnek sayısı yeterli olan filtreleri canlıya alın.
