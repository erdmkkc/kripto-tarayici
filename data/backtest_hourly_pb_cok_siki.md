# Backtest (hourly, ayar: pb_cok_siki) — 10 coin, ~245 gün, komisyon+kayma sonrası net R

Üretim: 2026-12-17 18:07 UTC. Kurulum: aynı `engine.py`.
Veri: OKX geçmiş mumları. Türev/haber, geçmiş emir defteri/spread ve point-in-time coin evreni yok; coin listesi bugünkü hacim sıralamasından seçildi (hayatta kalma yanlılığı). Geçmiş sonuç geleceği garanti etmez.

Masraf varsayımı: gidiş-dönüş %0.200.

## Genel
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Hepsi | 264 | %48 | %14 | -57.2 | -0.217 | 0.64 |

## Yön
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| LONG | 78 | %36 | %12 | -33.0 | -0.423 | 0.42 |
| SHORT | 186 | %53 | %15 | -24.2 | -0.130 | 0.76 |

## Kurulum tipi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Geri çekilme (PB) | 264 | %48 | %14 | -57.2 | -0.217 | 0.64 |
| Kırılım (BO) | 0 | - | - | - | - | - |
| Yatay piyasada aralık kırılımı (istisna) | 0 | - | - | - | - | - |

## Puan eşiği (güç ≥ X)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| güç ≥ 3.5 | 264 | %48 | %14 | -57.2 | -0.217 | 0.64 |
| güç ≥ 4.5 | 199 | %47 | %13 | -47.5 | -0.239 | 0.61 |
| güç ≥ 5.0 | 141 | %50 | %13 | -25.5 | -0.181 | 0.69 |
| güç ≥ 5.5 | 90 | %58 | %16 | -4.2 | -0.046 | 0.91 |
| güç ≥ 6.0 | 29 | %66 | %21 | +5.9 | +0.204 | 1.51 |
| güç ≥ 6.5 | 9 | %44 | %11 | -3.1 | -0.342 | 0.49 |
| güç ≥ 7.0 | 1 | %100 | %0 | +0.4 | +0.402 | - |

## R:R (TP2) aralığı
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 1.8-2.2R | 0 | - | - | - | - | - |
| 2.2-2.8R | 33 | %42 | %15 | -12.0 | -0.363 | 0.48 |
| 2.8-3.6R | 231 | %49 | %14 | -45.2 | -0.196 | 0.67 |

## 4s ADX
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| ADX 0-18 | 12 | %50 | %17 | -2.1 | -0.177 | 0.69 |
| ADX 18-25 | 43 | %53 | %14 | -6.5 | -0.151 | 0.73 |
| ADX 25-35 | 71 | %48 | %15 | -13.2 | -0.186 | 0.70 |
| ADX 35-200 | 138 | %46 | %13 | -35.4 | -0.256 | 0.58 |

## Günlük/üst trend uyumu
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Aynı yönde | 228 | %48 | %15 | -47.8 | -0.210 | 0.65 |
| Yatay | 36 | %50 | %8 | -9.4 | -0.262 | 0.55 |


## BTC 4s rejimi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| BTC up | 60 | %43 | %15 | -14.3 | -0.238 | 0.62 |
| BTC down | 154 | %53 | %14 | -21.5 | -0.139 | 0.75 |
| BTC range | 14 | %43 | %29 | -2.0 | -0.141 | 0.80 |
| BTC - | 36 | %39 | %8 | -19.5 | -0.541 | 0.27 |
## Stop mesafesi (ATR)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 0-1.0 ATR | 161 | %49 | %11 | -39.6 | -0.246 | 0.58 |
| 1.0-1.5 ATR | 103 | %47 | %18 | -17.6 | -0.171 | 0.72 |
| 1.5-2.0 ATR | 0 | - | - | - | - | - |
| 2.0-9 ATR | 0 | - | - | - | - | - |

## Çıkış nedeni
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| başa baş (TP1 sonrası) | 93 | %92 | %0 | +24.3 | +0.261 | 7.62 |
| hedef | 37 | %100 | %100 | +68.3 | +1.845 | - |
| stop | 128 | %0 | %0 | -154.9 | -1.210 | 0.00 |
| süre doldu | 6 | %67 | %0 | +5.1 | +0.857 | 78.06 |

## En kötü 5 / en iyi 5 coin (net R)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| BTC | 36 | %39 | %8 | -19.5 | -0.541 | 0.27 |
| DOGE | 23 | %39 | %9 | -10.7 | -0.466 | 0.37 |
| SOL | 37 | %46 | %16 | -9.2 | -0.250 | 0.62 |
| STRK | 23 | %48 | %4 | -7.9 | -0.342 | 0.42 |
| PEPE | 13 | %31 | %8 | -6.7 | -0.514 | 0.33 |
| HYPE | 22 | %50 | %14 | -4.6 | -0.210 | 0.65 |
| ZEC | 20 | %55 | %5 | -2.7 | -0.135 | 0.73 |
| ETH | 31 | %52 | %23 | -1.3 | -0.043 | 0.92 |
| XRP | 38 | %58 | %18 | +0.8 | +0.020 | 1.05 |
| WLD | 21 | %57 | %29 | +4.7 | +0.222 | 1.47 |

## Komisyon etkisi
Ortalama brüt beklenti +0.003R, ortalama komisyon+kayma payı 0.219R → net -0.217R.

## Holdout: son 95 aktif gün (ayar seçimi dışında)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Eğitim dönemi — holdout öncesi | 125 | %50 | %16 | -22.4 | -0.179 | 0.69 |
| Holdout — son aktif dönem | 139 | %46 | %12 | -34.8 | -0.251 | 0.60 |
| Eğitim — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 37 | %51 | %16 | -6.6 | -0.179 | 0.71 |
| Holdout — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 41 | %59 | %12 | -2.2 | -0.054 | 0.89 |

## Walk-forward: geliştirme dönemi ve bağımsız son holdout
Filtre seçimi yalnızca holdout öncesi geliştirme döneminde yapılır. Eğitim: 84, iç test: 39 işlem; sınır çevresindeki embargo dönemi çıkarıldı (2 işlem). Son bağımsız holdout: 139 işlem.
| Tüm işlemler | İşlem | Kazanma | Beklenti | PF |
|---|---|---|---|---|
| Eğitim | 84 | %46 | -0.338 | 0.47 |
| Test | 39 | %59 | +0.147 | 1.3 |

Eğitimde seçilen filtreler; iç test ve son holdout sonuçları:
| Filtre | Eğitim n | Eğitim R/işlem | İç test n | İç test R/işlem | İç test PF | Son holdout n | Holdout R/işlem | Holdout PF |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
Eğitim döneminde pozitif beklentili filtre bulunamadı.

## Yorum
264 işlemde negatif beklenti: işlem başına -0.217R, PF 0.64, maks. düşüş 57.2R. Bir filtreyi seçmek için holdout beklentisi ve PF de pozitif olmalı; tek başına bu rapor gerçek işlem onayı değildir. Önce gölge/kâğıt izleme gerekir.
