# Backtest (hourly, ayar: temel) — 10 coin, ~245 gün, komisyon+kayma sonrası net R

Üretim: 2026-12-17 18:04 UTC. Kurulum: aynı `engine.py`.
Veri: OKX geçmiş mumları. Türev/haber, geçmiş emir defteri/spread ve point-in-time coin evreni yok; coin listesi bugünkü hacim sıralamasından seçildi (hayatta kalma yanlılığı). Geçmiş sonuç geleceği garanti etmez.

Masraf varsayımı: gidiş-dönüş %0.200.

## Genel
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Hepsi | 572 | %48 | %18 | -112.2 | -0.196 | 0.67 |

## Yön
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| LONG | 200 | %46 | %18 | -40.3 | -0.201 | 0.67 |
| SHORT | 372 | %49 | %17 | -71.9 | -0.193 | 0.67 |

## Kurulum tipi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Geri çekilme (PB) | 459 | %51 | %19 | -76.1 | -0.166 | 0.71 |
| Kırılım (BO) | 113 | %37 | %14 | -36.1 | -0.319 | 0.53 |
| Yatay piyasada aralık kırılımı (istisna) | 2 | %50 | %50 | +0.2 | +0.096 | 1.18 |

## Puan eşiği (güç ≥ X)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| güç ≥ 3.5 | 572 | %48 | %18 | -112.2 | -0.196 | 0.67 |
| güç ≥ 4.5 | 445 | %47 | %17 | -90.4 | -0.203 | 0.66 |
| güç ≥ 5.0 | 313 | %50 | %17 | -50.7 | -0.162 | 0.71 |
| güç ≥ 5.5 | 207 | %51 | %17 | -26.2 | -0.127 | 0.77 |
| güç ≥ 6.0 | 114 | %50 | %16 | -10.1 | -0.089 | 0.84 |
| güç ≥ 6.5 | 48 | %44 | %8 | -13.8 | -0.287 | 0.54 |
| güç ≥ 7.0 | 29 | %41 | %10 | -8.7 | -0.301 | 0.52 |

## R:R (TP2) aralığı
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 1.8-2.2R | 151 | %49 | %26 | -32.1 | -0.212 | 0.65 |
| 2.2-2.8R | 103 | %43 | %17 | -32.4 | -0.314 | 0.52 |
| 2.8-3.6R | 318 | %49 | %14 | -47.8 | -0.150 | 0.73 |

## 4s ADX
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| ADX 0-18 | 25 | %56 | %20 | -2.1 | -0.082 | 0.84 |
| ADX 18-25 | 109 | %42 | %14 | -36.2 | -0.333 | 0.48 |
| ADX 25-35 | 160 | %51 | %22 | -21.2 | -0.132 | 0.77 |
| ADX 35-200 | 278 | %48 | %16 | -52.7 | -0.190 | 0.67 |

## Günlük/üst trend uyumu
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Aynı yönde | 488 | %47 | %17 | -101.1 | -0.207 | 0.65 |
| Yatay | 84 | %54 | %20 | -11.1 | -0.132 | 0.76 |


## BTC 4s rejimi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| BTC up | 149 | %52 | %22 | -5.5 | -0.037 | 0.93 |
| BTC down | 307 | %48 | %17 | -64.0 | -0.208 | 0.65 |
| BTC range | 47 | %45 | %21 | -9.2 | -0.197 | 0.69 |
| BTC - | 69 | %41 | %10 | -33.4 | -0.485 | 0.34 |
## Stop mesafesi (ATR)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 0-1.0 ATR | 184 | %53 | %17 | -40.2 | -0.218 | 0.62 |
| 1.0-1.5 ATR | 250 | %46 | %20 | -40.8 | -0.163 | 0.73 |
| 1.5-2.0 ATR | 112 | %46 | %14 | -21.4 | -0.191 | 0.68 |
| 2.0-9 ATR | 26 | %35 | %12 | -9.8 | -0.379 | 0.46 |

## Çıkış nedeni
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| başa baş (TP1 sonrası) | 164 | %95 | %0 | +48.1 | +0.294 | 13.98 |
| hedef | 101 | %100 | %100 | +160.0 | +1.584 | - |
| stop | 284 | %0 | %0 | -332.9 | -1.172 | 0.00 |
| süre doldu | 23 | %74 | %0 | +12.5 | +0.545 | 7.33 |

## En kötü 5 / en iyi 5 coin (net R)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| BTC | 69 | %41 | %10 | -33.4 | -0.485 | 0.34 |
| DOGE | 60 | %40 | %18 | -19.8 | -0.329 | 0.53 |
| HYPE | 51 | %41 | %12 | -19.2 | -0.376 | 0.44 |
| STRK | 52 | %42 | %8 | -18.1 | -0.348 | 0.45 |
| PEPE | 41 | %41 | %24 | -8.2 | -0.199 | 0.69 |
| XRP | 71 | %51 | %21 | -6.5 | -0.091 | 0.83 |
| WLD | 53 | %51 | %17 | -4.8 | -0.090 | 0.83 |
| SOL | 72 | %57 | %22 | -2.5 | -0.035 | 0.93 |
| ETH | 61 | %57 | %26 | -0.0 | -0.001 | 1.00 |
| ZEC | 42 | %55 | %17 | +0.2 | +0.005 | 1.01 |

## Komisyon etkisi
Ortalama brüt beklenti -0.015R, ortalama komisyon+kayma payı 0.182R → net -0.196R.

## Holdout: son 95 aktif gün (ayar seçimi dışında)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Eğitim dönemi — holdout öncesi | 289 | %48 | %19 | -57.5 | -0.199 | 0.67 |
| Holdout — son aktif dönem | 283 | %47 | %17 | -54.7 | -0.193 | 0.67 |
| Eğitim — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 35 | %51 | %9 | -10.2 | -0.290 | 0.54 |
| Holdout — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 43 | %70 | %16 | +7.6 | +0.177 | 1.50 |

## Walk-forward: geliştirme dönemi ve bağımsız son holdout
Filtre seçimi yalnızca holdout öncesi geliştirme döneminde yapılır. Eğitim: 195, iç test: 88 işlem; sınır çevresindeki embargo dönemi çıkarıldı (6 işlem). Son bağımsız holdout: 283 işlem.
| Tüm işlemler | İşlem | Kazanma | Beklenti | PF |
|---|---|---|---|---|
| Eğitim | 195 | %44 | -0.278 | 0.56 |
| Test | 88 | %59 | +0.004 | 1.01 |

Eğitimde seçilen filtreler; iç test ve son holdout sonuçları:
| Filtre | Eğitim n | Eğitim R/işlem | İç test n | İç test R/işlem | İç test PF | Son holdout n | Holdout R/işlem | Holdout PF |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
Eğitim döneminde pozitif beklentili filtre bulunamadı.

## Yorum
572 işlemde negatif beklenti: işlem başına -0.196R, PF 0.67, maks. düşüş 112.2R. Bir filtreyi seçmek için holdout beklentisi ve PF de pozitif olmalı; tek başına bu rapor gerçek işlem onayı değildir. Önce gölge/kâğıt izleme gerekir.
