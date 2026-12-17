# Backtest (h4, ayar: pb_siki) — 60 coin, ~650 gün, komisyon+kayma sonrası net R

Üretim: 2026-12-17 12:36 UTC. Kurulum: aynı `engine.py`.
Not: türev/haber ajanları yok; yalnızca teknik motor. Geçmiş sonuç geleceği garanti etmez; evren bugünün en hacimli coinleri (hayatta kalma yanlılığı var).

## Genel
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Hepsi | 1515 | %51 | %15 | -49.6 | -0.033 | 0.94 |

## Yön
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| LONG | 450 | %46 | %14 | -64.0 | -0.142 | 0.75 |
| SHORT | 1065 | %53 | %16 | +14.5 | +0.014 | 1.03 |

## Kurulum tipi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Geri çekilme (PB) | 1515 | %51 | %15 | -49.6 | -0.033 | 0.94 |
| Kırılım (BO) | 0 | - | - | - | - | - |
| Yatay piyasada aralık kırılımı (istisna) | 0 | - | - | - | - | - |

## Puan eşiği (güç ≥ X)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| güç ≥ 3.5 | 1515 | %51 | %15 | -49.6 | -0.033 | 0.94 |
| güç ≥ 4.5 | 1183 | %53 | %17 | +26.6 | +0.022 | 1.05 |
| güç ≥ 5.0 | 839 | %53 | %17 | +28.7 | +0.034 | 1.07 |
| güç ≥ 5.5 | 557 | %52 | %17 | +13.3 | +0.024 | 1.05 |
| güç ≥ 6.0 | 258 | %52 | %17 | +10.0 | +0.039 | 1.08 |
| güç ≥ 6.5 | 60 | %53 | %23 | +9.9 | +0.164 | 1.34 |
| güç ≥ 7.0 | 6 | %83 | %33 | +4.3 | +0.709 | 5.09 |

## R:R (TP2) aralığı
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 1.8-2.2R | 0 | - | - | - | - | - |
| 2.2-2.8R | 382 | %52 | %17 | -24.2 | -0.063 | 0.87 |
| 2.8-3.6R | 1133 | %51 | %15 | -25.4 | -0.022 | 0.96 |

## 4s ADX
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| ADX 0-18 | 144 | %55 | %17 | +4.1 | +0.029 | 1.06 |
| ADX 18-25 | 242 | %50 | %18 | -1.3 | -0.005 | 0.99 |
| ADX 25-35 | 458 | %51 | %14 | -21.9 | -0.048 | 0.91 |
| ADX 35-200 | 671 | %51 | %14 | -30.6 | -0.046 | 0.91 |

## Günlük/üst trend uyumu
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Aynı yönde | 1439 | %51 | %15 | -32.2 | -0.022 | 0.96 |
| Yatay | 76 | %42 | %13 | -17.3 | -0.228 | 0.63 |

## Stop mesafesi (ATR)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 0-1.0 ATR | 653 | %48 | %15 | -63.1 | -0.097 | 0.82 |
| 1.0-1.5 ATR | 856 | %53 | %15 | +15.2 | +0.018 | 1.04 |
| 1.5-2.0 ATR | 6 | %50 | %0 | -1.7 | -0.284 | 0.45 |
| 2.0-9 ATR | 0 | - | - | - | - | - |

## Çıkış nedeni
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| başa baş (TP1 sonrası) | 491 | %100 | %0 | +222.7 | +0.454 | - |
| hedef | 230 | %100 | %100 | +443.2 | +1.927 | - |
| stop | 738 | %0 | %0 | -770.4 | -1.044 | 0.00 |
| süre doldu | 56 | %93 | %0 | +54.8 | +0.979 | 48.09 |

## En kötü 5 / en iyi 5 coin (net R)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| XLM | 40 | %40 | %5 | -12.5 | -0.313 | 0.50 |
| AAVE | 41 | %41 | %10 | -11.2 | -0.274 | 0.55 |
| BTC | 37 | %43 | %11 | -10.3 | -0.278 | 0.55 |
| ENA | 27 | %33 | %11 | -8.6 | -0.318 | 0.54 |
| ARB | 44 | %48 | %9 | -7.9 | -0.179 | 0.67 |
| NEAR | 31 | %65 | %16 | +6.3 | +0.205 | 1.56 |
| SENT | 17 | %65 | %29 | +6.4 | +0.375 | 2.03 |
| XPL | 15 | %60 | %33 | +7.1 | +0.475 | 2.15 |
| ADA | 35 | %69 | %17 | +9.0 | +0.256 | 1.78 |
| MON | 16 | %69 | %38 | +11.0 | +0.687 | 3.11 |

## Komisyon etkisi
Ortalama brüt beklenti +0.011R, ortalama komisyon+kayma payı 0.044R → net -0.033R.

## Yeni dönem (ayarları belirlerken görmediğimiz, son 95 günden ESKİ) ve eski dönem
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Yeni dönem — hepsi | 1131 | %50 | %14 | -71.5 | -0.063 | 0.88 |
| Eski dönem — hepsi | 384 | %54 | %18 | +21.9 | +0.057 | 1.12 |
| Yeni dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 323 | %52 | %14 | -10.2 | -0.032 | 0.94 |
| Eski dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 136 | %54 | %21 | +15.6 | +0.115 | 1.24 |

## Zaman bölünmesi (walk-forward): eğitimde seç, testte doğrula
Eğitim: 1015 işlem, test: 500 işlem.
| Tüm işlemler | İşlem | Kazanma | Beklenti | PF |
|---|---|---|---|---|
| Eğitim | 1015 | %51 | -0.045 | 0.91 |
| Test | 500 | %52 | -0.008 | 0.98 |

En iyi eğitim filtreleri ve TEST sonuçları:
| Filtre | Eğitim işlem | Eğitim kazanma | Eğitim beklenti | TEST işlem | TEST kazanma | TEST beklenti | TEST PF |
|---|---|---|---|---|---|---|---|
| PB+BO, güç≥4.5, ADX≥25, R:R≥1.8, günlük uyumlu | 542 | %55 | +0.038 | 313 | %53 | +0.027 | 1.05 |
| PB+BO, güç≥4.5, ADX≥25, R:R≥2.2, günlük uyumlu | 542 | %55 | +0.038 | 313 | %53 | +0.027 | 1.05 |
| PB, güç≥4.5, ADX≥25, R:R≥1.8, günlük uyumlu | 542 | %55 | +0.038 | 313 | %53 | +0.027 | 1.05 |
| PB, güç≥4.5, ADX≥25, R:R≥2.2, günlük uyumlu | 542 | %55 | +0.038 | 313 | %53 | +0.027 | 1.05 |
| PB+BO, güç≥4.5, ADX≥0, R:R≥1.8, günlük uyumlu | 763 | %54 | +0.032 | 374 | %54 | +0.042 | 1.09 |
| PB+BO, güç≥4.5, ADX≥0, R:R≥2.2, günlük uyumlu | 763 | %54 | +0.032 | 374 | %54 | +0.042 | 1.09 |
| PB, güç≥4.5, ADX≥0, R:R≥1.8, günlük uyumlu | 763 | %54 | +0.032 | 374 | %54 | +0.042 | 1.09 |
| PB, güç≥4.5, ADX≥0, R:R≥2.2, günlük uyumlu | 763 | %54 | +0.032 | 374 | %54 | +0.042 | 1.09 |
| PB+BO, güç≥6.0, ADX≥25, R:R≥1.8 | 158 | %52 | +0.028 | 75 | %53 | +0.105 | 1.22 |
| PB+BO, güç≥6.0, ADX≥25, R:R≥2.2 | 158 | %52 | +0.028 | 75 | %53 | +0.105 | 1.22 |

## Yorum
1515 işlemde sıfıra yakın beklenti: işlem başına -0.033R, PF 0.94, maks. düşüş 97.1R. Segment tablolarında beklentisi pozitif ve örnek sayısı yeterli olan filtreleri canlıya alın.
