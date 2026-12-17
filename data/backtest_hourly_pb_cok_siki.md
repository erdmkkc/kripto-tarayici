# Backtest (hourly, ayar: pb_cok_siki) — 60 coin, ~275 gün, komisyon+kayma sonrası net R

Üretim: 2026-12-17 12:15 UTC. Kurulum: aynı `engine.py`.
Not: türev/haber ajanları yok; yalnızca teknik motor. Geçmiş sonuç geleceği garanti etmez; evren bugünün en hacimli coinleri (hayatta kalma yanlılığı var).

## Genel
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Hepsi | 1434 | %53 | %17 | -47.5 | -0.033 | 0.94 |

## Yön
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| LONG | 427 | %47 | %14 | -66.4 | -0.155 | 0.73 |
| SHORT | 1007 | %56 | %18 | +18.9 | +0.019 | 1.04 |

## Kurulum tipi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Geri çekilme (PB) | 1434 | %53 | %17 | -47.5 | -0.033 | 0.94 |
| Kırılım (BO) | 0 | - | - | - | - | - |
| Yatay piyasada aralık kırılımı (istisna) | 0 | - | - | - | - | - |

## Puan eşiği (güç ≥ X)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| güç ≥ 3.5 | 1434 | %53 | %17 | -47.5 | -0.033 | 0.94 |
| güç ≥ 4.5 | 1070 | %53 | %16 | -32.0 | -0.030 | 0.94 |
| güç ≥ 5.0 | 768 | %54 | %17 | -8.6 | -0.011 | 0.98 |
| güç ≥ 5.5 | 479 | %54 | %18 | +3.1 | +0.007 | 1.01 |
| güç ≥ 6.0 | 223 | %54 | %17 | +0.2 | +0.001 | 1.00 |
| güç ≥ 6.5 | 54 | %52 | %24 | +3.6 | +0.067 | 1.13 |
| güç ≥ 7.0 | 4 | %50 | %25 | -0.0 | -0.010 | 0.98 |

## R:R (TP2) aralığı
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 1.8-2.2R | 0 | - | - | - | - | - |
| 2.2-2.8R | 184 | %53 | %21 | -8.7 | -0.047 | 0.91 |
| 2.8-3.6R | 1250 | %53 | %16 | -38.8 | -0.031 | 0.94 |

## 4s ADX
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| ADX 0-18 | 90 | %57 | %21 | +5.8 | +0.064 | 1.13 |
| ADX 18-25 | 227 | %52 | %19 | -1.5 | -0.007 | 0.99 |
| ADX 25-35 | 429 | %55 | %20 | +17.3 | +0.040 | 1.08 |
| ADX 35-200 | 688 | %52 | %13 | -69.0 | -0.100 | 0.81 |

## Günlük/üst trend uyumu
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Aynı yönde | 1168 | %53 | %17 | -36.1 | -0.031 | 0.94 |
| Yatay | 266 | %55 | %15 | -11.4 | -0.043 | 0.91 |

## Stop mesafesi (ATR)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 0-1.0 ATR | 852 | %53 | %17 | -23.0 | -0.027 | 0.95 |
| 1.0-1.5 ATR | 582 | %53 | %16 | -24.5 | -0.042 | 0.92 |
| 1.5-2.0 ATR | 0 | - | - | - | - | - |
| 2.0-9 ATR | 0 | - | - | - | - | - |

## Çıkış nedeni
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| başa baş (TP1 sonrası) | 517 | %99 | %0 | +203.4 | +0.393 | 89.65 |
| hedef | 239 | %100 | %100 | +464.0 | +1.941 | - |
| stop | 661 | %0 | %0 | -728.2 | -1.102 | 0.00 |
| süre doldu | 17 | %82 | %0 | +13.4 | +0.785 | 19.85 |

## En kötü 5 / en iyi 5 coin (net R)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| BTC | 34 | %41 | %9 | -12.6 | -0.371 | 0.41 |
| LINK | 28 | %32 | %14 | -11.2 | -0.400 | 0.46 |
| NEAR | 26 | %46 | %0 | -9.9 | -0.382 | 0.34 |
| BCH | 24 | %46 | %4 | -8.4 | -0.352 | 0.41 |
| BASED | 16 | %31 | %6 | -7.9 | -0.495 | 0.33 |
| RIVER | 15 | %67 | %27 | +5.2 | +0.348 | 1.97 |
| WLD | 28 | %57 | %25 | +6.5 | +0.232 | 1.51 |
| INJ | 30 | %63 | %23 | +8.7 | +0.290 | 1.74 |
| OP | 38 | %63 | %29 | +11.2 | +0.295 | 1.73 |
| MON | 31 | %77 | %16 | +11.4 | +0.367 | 2.55 |

## Komisyon etkisi
Ortalama brüt beklenti +0.072R, ortalama komisyon+kayma payı 0.106R → net -0.033R.

## Yeni dönem (ayarları belirlerken görmediğimiz, son 95 günden ESKİ) ve eski dönem
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Yeni dönem — hepsi | 742 | %53 | %17 | -29.1 | -0.039 | 0.92 |
| Eski dönem — hepsi | 692 | %53 | %16 | -18.4 | -0.027 | 0.95 |
| Yeni dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 204 | %48 | %15 | -28.3 | -0.139 | 0.76 |
| Eski dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 190 | %57 | %19 | +17.6 | +0.093 | 1.21 |

## Zaman bölünmesi (walk-forward): eğitimde seç, testte doğrula
Eğitim: 960 işlem, test: 474 işlem.
| Tüm işlemler | İşlem | Kazanma | Beklenti | PF |
|---|---|---|---|---|
| Eğitim | 960 | %53 | -0.034 | 0.93 |
| Test | 474 | %54 | -0.032 | 0.94 |

En iyi eğitim filtreleri ve TEST sonuçları:
| Filtre | Eğitim işlem | Eğitim kazanma | Eğitim beklenti | TEST işlem | TEST kazanma | TEST beklenti | TEST PF |
|---|---|---|---|---|---|---|---|
Eğitim döneminde pozitif beklentili filtre bulunamadı.

## Yorum
1434 işlemde sıfıra yakın beklenti: işlem başına -0.033R, PF 0.94, maks. düşüş 68.6R. Segment tablolarında beklentisi pozitif ve örnek sayısı yeterli olan filtreleri canlıya alın.
