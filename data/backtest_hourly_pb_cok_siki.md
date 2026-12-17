# Backtest (hourly, ayar: pb_cok_siki) — 25 coin, ~95 gün, komisyon+kayma sonrası net R

Üretim: 2026-12-17 17:12 UTC. Kurulum: aynı `engine.py`.
Not: türev/haber ajanları yok; yalnızca teknik motor. Geçmiş sonuç geleceği garanti etmez; evren bugünün en hacimli coinleri (hayatta kalma yanlılığı var).

## Genel
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Hepsi | 289 | %52 | %16 | -12.8 | -0.044 | 0.91 |

## Yön
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| LONG | 64 | %41 | %12 | -17.3 | -0.271 | 0.57 |
| SHORT | 225 | %56 | %16 | +4.5 | +0.020 | 1.04 |

## Kurulum tipi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Geri çekilme (PB) | 289 | %52 | %16 | -12.8 | -0.044 | 0.91 |
| Kırılım (BO) | 0 | - | - | - | - | - |
| Yatay piyasada aralık kırılımı (istisna) | 0 | - | - | - | - | - |

## Puan eşiği (güç ≥ X)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| güç ≥ 3.5 | 289 | %52 | %16 | -12.8 | -0.044 | 0.91 |
| güç ≥ 4.5 | 213 | %54 | %15 | -5.3 | -0.025 | 0.95 |
| güç ≥ 5.0 | 158 | %57 | %17 | +10.7 | +0.068 | 1.15 |
| güç ≥ 5.5 | 104 | %61 | %15 | +10.1 | +0.097 | 1.23 |
| güç ≥ 6.0 | 41 | %54 | %10 | -3.0 | -0.074 | 0.85 |
| güç ≥ 6.5 | 9 | %44 | %22 | -0.5 | -0.061 | 0.90 |
| güç ≥ 7.0 | 1 | %100 | %0 | +0.4 | +0.441 | - |

## R:R (TP2) aralığı
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 1.8-2.2R | 0 | - | - | - | - | - |
| 2.2-2.8R | 40 | %52 | %22 | -1.1 | -0.027 | 0.95 |
| 2.8-3.6R | 249 | %52 | %14 | -11.8 | -0.047 | 0.91 |

## 4s ADX
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| ADX 0-18 | 15 | %80 | %33 | +9.6 | +0.637 | 3.96 |
| ADX 18-25 | 44 | %66 | %14 | +5.5 | +0.126 | 1.33 |
| ADX 25-35 | 75 | %52 | %16 | -0.5 | -0.006 | 0.99 |
| ADX 35-200 | 155 | %46 | %14 | -27.5 | -0.177 | 0.70 |

## Günlük/üst trend uyumu
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Aynı yönde | 249 | %50 | %16 | -17.7 | -0.071 | 0.87 |
| Yatay | 40 | %65 | %12 | +4.9 | +0.122 | 1.31 |


## BTC 4s rejimi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| BTC up | 50 | %44 | %16 | -8.8 | -0.176 | 0.71 |
| BTC down | 211 | %55 | %16 | +3.2 | +0.015 | 1.03 |
| BTC range | 12 | %42 | %8 | -3.5 | -0.295 | 0.52 |
| BTC - | 16 | %44 | %12 | -3.7 | -0.233 | 0.61 |
## Stop mesafesi (ATR)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 0-1.0 ATR | 172 | %56 | %14 | -0.7 | -0.004 | 0.99 |
| 1.0-1.5 ATR | 117 | %46 | %18 | -12.2 | -0.104 | 0.82 |
| 1.5-2.0 ATR | 0 | - | - | - | - | - |
| 2.0-9 ATR | 0 | - | - | - | - | - |

## Çıkış nedeni
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| başa baş (TP1 sonrası) | 100 | %99 | %0 | +40.5 | +0.405 | 155.96 |
| hedef | 45 | %100 | %100 | +88.4 | +1.964 | - |
| stop | 137 | %0 | %0 | -149.0 | -1.087 | 0.00 |
| süre doldu | 7 | %100 | %0 | +7.2 | +1.035 | - |

## En kötü 5 / en iyi 5 coin (net R)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| SOL | 18 | %39 | %11 | -6.1 | -0.340 | 0.50 |
| ETH | 17 | %41 | %18 | -4.0 | -0.235 | 0.65 |
| WLD | 15 | %33 | %13 | -4.0 | -0.264 | 0.63 |
| STRK | 12 | %50 | %0 | -3.8 | -0.315 | 0.40 |
| BTC | 16 | %44 | %12 | -3.7 | -0.233 | 0.61 |
| EDEN | 10 | %60 | %30 | +2.6 | +0.260 | 1.62 |
| LTC | 12 | %67 | %25 | +3.2 | +0.264 | 1.71 |
| RIVER | 5 | %80 | %40 | +3.8 | +0.755 | 4.55 |
| ENA | 13 | %62 | %31 | +4.4 | +0.340 | 1.83 |
| SUI | 11 | %73 | %36 | +6.4 | +0.584 | 3.04 |

## Komisyon etkisi
Ortalama brüt beklenti +0.047R, ortalama komisyon+kayma payı 0.091R → net -0.044R.

## Yeni dönem (ayarları belirlerken görmediğimiz, son 95 günden ESKİ) ve eski dönem
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Yeni dönem — hepsi | 0 | - | - | - | - | - |
| Eski dönem — hepsi | 289 | %52 | %16 | -12.8 | -0.044 | 0.91 |
| Yeni dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 0 | - | - | - | - | - |
| Eski dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 89 | %58 | %16 | +5.7 | +0.064 | 1.14 |

## Zaman bölünmesi (walk-forward): eğitim, embargo, test
Eğitim: 167 işlem, test: 91 işlem, sınır çevresindeki embargo dönemi çıkarıldı (31 işlem).
| Tüm işlemler | İşlem | Kazanma | Beklenti | PF |
|---|---|---|---|---|
| Eğitim | 167 | %53 | -0.019 | 0.96 |
| Test | 91 | %46 | -0.192 | 0.67 |

En iyi eğitim filtreleri ve TEST sonuçları:
| Filtre | Eğitim işlem | Eğitim kazanma | Eğitim beklenti | TEST işlem | TEST kazanma | TEST beklenti | TEST PF |
|---|---|---|---|---|---|---|---|
| PB+BO, güç≥4.5, ADX≥0, R:R≥1.8, günlük uyumlu | 97 | %55 | +0.068 | 68 | %46 | -0.228 | 0.61 |
| PB+BO, güç≥4.5, ADX≥0, R:R≥2.2, günlük uyumlu | 97 | %55 | +0.068 | 68 | %46 | -0.228 | 0.61 |
| PB, güç≥4.5, ADX≥0, R:R≥1.8, günlük uyumlu | 97 | %55 | +0.068 | 68 | %46 | -0.228 | 0.61 |
| PB, güç≥4.5, ADX≥0, R:R≥2.2, günlük uyumlu | 97 | %55 | +0.068 | 68 | %46 | -0.228 | 0.61 |
| PB+BO, güç≥4.5, ADX≥18, R:R≥1.8, günlük uyumlu | 93 | %54 | +0.053 | 68 | %46 | -0.228 | 0.61 |
| PB+BO, güç≥4.5, ADX≥18, R:R≥2.2, günlük uyumlu | 93 | %54 | +0.053 | 68 | %46 | -0.228 | 0.61 |
| PB, güç≥4.5, ADX≥18, R:R≥1.8, günlük uyumlu | 93 | %54 | +0.053 | 68 | %46 | -0.228 | 0.61 |
| PB, güç≥4.5, ADX≥18, R:R≥2.2, günlük uyumlu | 93 | %54 | +0.053 | 68 | %46 | -0.228 | 0.61 |
| PB+BO, güç≥4.5, ADX≥0, R:R≥1.8 | 122 | %56 | +0.050 | 68 | %46 | -0.228 | 0.61 |
| PB+BO, güç≥4.5, ADX≥0, R:R≥2.2 | 122 | %56 | +0.050 | 68 | %46 | -0.228 | 0.61 |

## Yorum
289 işlemde sıfıra yakın beklenti: işlem başına -0.044R, PF 0.91, maks. düşüş 28.6R. Segment tablolarında beklentisi pozitif ve örnek sayısı yeterli olan filtreleri canlıya alın.
