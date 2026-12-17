# Backtest (h4, ayar: temel) — 60 coin, ~650 gün, komisyon+kayma sonrası net R

Üretim: 2026-12-17 12:33 UTC. Kurulum: aynı `engine.py`.
Not: türev/haber ajanları yok; yalnızca teknik motor. Geçmiş sonuç geleceği garanti etmez; evren bugünün en hacimli coinleri (hayatta kalma yanlılığı var).

## Genel
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Hepsi | 2394 | %52 | %18 | -22.5 | -0.009 | 0.98 |

## Yön
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| LONG | 762 | %48 | %18 | -58.8 | -0.077 | 0.86 |
| SHORT | 1632 | %53 | %17 | +36.2 | +0.022 | 1.05 |

## Kurulum tipi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Geri çekilme (PB) | 1886 | %51 | %18 | -46.5 | -0.025 | 0.95 |
| Kırılım (BO) | 508 | %54 | %15 | +24.0 | +0.047 | 1.10 |
| Yatay piyasada aralık kırılımı (istisna) | 15 | %60 | %27 | +2.7 | +0.180 | 1.44 |

## Puan eşiği (güç ≥ X)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| güç ≥ 3.5 | 2394 | %52 | %18 | -22.5 | -0.009 | 0.98 |
| güç ≥ 4.5 | 1905 | %53 | %18 | +54.6 | +0.029 | 1.06 |
| güç ≥ 5.0 | 1463 | %53 | %18 | +47.2 | +0.032 | 1.07 |
| güç ≥ 5.5 | 1023 | %52 | %17 | +27.0 | +0.026 | 1.05 |
| güç ≥ 6.0 | 660 | %53 | %16 | +29.5 | +0.045 | 1.09 |
| güç ≥ 6.5 | 224 | %59 | %19 | +47.4 | +0.212 | 1.51 |
| güç ≥ 7.0 | 153 | %63 | %17 | +36.8 | +0.241 | 1.65 |

## R:R (TP2) aralığı
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 1.8-2.2R | 545 | %50 | %26 | -26.9 | -0.049 | 0.91 |
| 2.2-2.8R | 383 | %51 | %18 | -20.6 | -0.054 | 0.90 |
| 2.8-3.6R | 1466 | %53 | %15 | +25.0 | +0.017 | 1.04 |

## 4s ADX
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| ADX 0-18 | 210 | %54 | %19 | +2.6 | +0.013 | 1.03 |
| ADX 18-25 | 474 | %52 | %20 | +8.7 | +0.018 | 1.04 |
| ADX 25-35 | 725 | %51 | %17 | -18.3 | -0.025 | 0.95 |
| ADX 35-200 | 985 | %51 | %17 | -15.6 | -0.016 | 0.97 |

## Günlük/üst trend uyumu
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Aynı yönde | 2241 | %52 | %18 | -4.5 | -0.002 | 1.00 |
| Yatay | 150 | %49 | %17 | -16.5 | -0.110 | 0.79 |

## Stop mesafesi (ATR)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 0-1.0 ATR | 747 | %50 | %19 | -46.1 | -0.062 | 0.88 |
| 1.0-1.5 ATR | 974 | %51 | %17 | -23.2 | -0.024 | 0.95 |
| 1.5-2.0 ATR | 535 | %54 | %17 | +30.1 | +0.056 | 1.12 |
| 2.0-9 ATR | 138 | %55 | %14 | +16.7 | +0.121 | 1.27 |

## Çıkış nedeni
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| başa baş (TP1 sonrası) | 718 | %100 | %0 | +329.5 | +0.459 | - |
| hedef | 422 | %100 | %100 | +747.0 | +1.770 | - |
| stop | 1150 | %0 | %0 | -1195.9 | -1.040 | 0.00 |
| süre doldu | 104 | %92 | %0 | +97.0 | +0.932 | 31.97 |

## En kötü 5 / en iyi 5 coin (net R)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| BTC | 58 | %43 | %12 | -13.3 | -0.230 | 0.63 |
| EDEN | 23 | %35 | %9 | -9.4 | -0.409 | 0.39 |
| TRX | 57 | %49 | %14 | -8.9 | -0.155 | 0.72 |
| XLM | 57 | %51 | %11 | -8.2 | -0.144 | 0.72 |
| SUI | 61 | %48 | %13 | -7.3 | -0.119 | 0.78 |
| XRP | 52 | %54 | %29 | +7.4 | +0.142 | 1.29 |
| BNB | 54 | %59 | %24 | +7.7 | +0.142 | 1.32 |
| NEAR | 45 | %62 | %20 | +8.1 | +0.179 | 1.46 |
| GRAM | 13 | %77 | %38 | +9.0 | +0.690 | 3.90 |
| ONDO | 55 | %58 | %24 | +9.6 | +0.175 | 1.40 |

## Komisyon etkisi
Ortalama brüt beklenti +0.031R, ortalama komisyon+kayma payı 0.040R → net -0.009R.

## Yeni dönem (ayarları belirlerken görmediğimiz, son 95 günden ESKİ) ve eski dönem
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Yeni dönem — hepsi | 1824 | %50 | %17 | -97.4 | -0.053 | 0.90 |
| Eski dönem — hepsi | 570 | %58 | %20 | +74.9 | +0.131 | 1.30 |
| Yeni dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 293 | %52 | %15 | -1.8 | -0.006 | 0.99 |
| Eski dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 112 | %53 | %21 | +11.3 | +0.101 | 1.21 |

## Zaman bölünmesi (walk-forward): eğitimde seç, testte doğrula
Eğitim: 1603 işlem, test: 791 işlem.
| Tüm işlemler | İşlem | Kazanma | Beklenti | PF |
|---|---|---|---|---|
| Eğitim | 1603 | %50 | -0.051 | 0.9 |
| Test | 791 | %55 | +0.076 | 1.16 |

En iyi eğitim filtreleri ve TEST sonuçları:
| Filtre | Eğitim işlem | Eğitim kazanma | Eğitim beklenti | TEST işlem | TEST kazanma | TEST beklenti | TEST PF |
|---|---|---|---|---|---|---|---|
| BO, güç≥6.0, ADX≥25, R:R≥1.8 | 219 | %57 | +0.118 | 134 | %57 | +0.096 | 1.22 |
| BO, güç≥6.0, ADX≥25, R:R≥1.8, günlük uyumlu | 219 | %57 | +0.118 | 134 | %57 | +0.096 | 1.22 |
| BO, güç≥6.0, ADX≥25, R:R≥2.2 | 215 | %57 | +0.116 | 133 | %57 | +0.104 | 1.24 |
| BO, güç≥6.0, ADX≥25, R:R≥2.2, günlük uyumlu | 215 | %57 | +0.116 | 133 | %57 | +0.104 | 1.24 |
| BO, güç≥6.0, ADX≥0, R:R≥1.8 | 242 | %57 | +0.103 | 147 | %57 | +0.119 | 1.27 |
| BO, güç≥6.0, ADX≥0, R:R≥1.8, günlük uyumlu | 242 | %57 | +0.103 | 147 | %57 | +0.119 | 1.27 |
| BO, güç≥6.0, ADX≥18, R:R≥1.8 | 242 | %57 | +0.103 | 147 | %57 | +0.119 | 1.27 |
| BO, güç≥6.0, ADX≥18, R:R≥1.8, günlük uyumlu | 242 | %57 | +0.103 | 147 | %57 | +0.119 | 1.27 |
| BO, güç≥6.0, ADX≥0, R:R≥2.2 | 238 | %57 | +0.101 | 146 | %58 | +0.127 | 1.29 |
| BO, güç≥6.0, ADX≥0, R:R≥2.2, günlük uyumlu | 238 | %57 | +0.101 | 146 | %58 | +0.127 | 1.29 |

## Yorum
2394 işlemde sıfıra yakın beklenti: işlem başına -0.009R, PF 0.98, maks. düşüş 113.5R. Segment tablolarında beklentisi pozitif ve örnek sayısı yeterli olan filtreleri canlıya alın.
