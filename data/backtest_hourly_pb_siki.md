# Backtest (hourly, ayar: pb_siki) — 10 coin, ~245 gün, komisyon+kayma sonrası net R

Üretim: 2026-12-17 18:05 UTC. Kurulum: aynı `engine.py`.
Veri: OKX geçmiş mumları. Türev/haber, geçmiş emir defteri/spread ve point-in-time coin evreni yok; coin listesi bugünkü hacim sıralamasından seçildi (hayatta kalma yanlılığı). Geçmiş sonuç geleceği garanti etmez.

Masraf varsayımı: gidiş-dönüş %0.200.

## Genel
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Hepsi | 357 | %50 | %16 | -58.3 | -0.163 | 0.72 |

## Yön
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| LONG | 117 | %44 | %15 | -29.0 | -0.247 | 0.61 |
| SHORT | 240 | %53 | %17 | -29.4 | -0.122 | 0.78 |

## Kurulum tipi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Geri çekilme (PB) | 357 | %50 | %16 | -58.3 | -0.163 | 0.72 |
| Kırılım (BO) | 0 | - | - | - | - | - |
| Yatay piyasada aralık kırılımı (istisna) | 0 | - | - | - | - | - |

## Puan eşiği (güç ≥ X)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| güç ≥ 3.5 | 357 | %50 | %16 | -58.3 | -0.163 | 0.72 |
| güç ≥ 4.5 | 272 | %50 | %15 | -44.7 | -0.164 | 0.71 |
| güç ≥ 5.0 | 179 | %54 | %16 | -18.6 | -0.104 | 0.81 |
| güç ≥ 5.5 | 113 | %60 | %18 | -0.0 | -0.000 | 1.00 |
| güç ≥ 6.0 | 35 | %69 | %23 | +9.5 | +0.273 | 1.74 |
| güç ≥ 6.5 | 11 | %55 | %9 | -2.2 | -0.204 | 0.63 |
| güç ≥ 7.0 | 3 | %100 | %0 | +1.2 | +0.410 | - |

## R:R (TP2) aralığı
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 1.8-2.2R | 0 | - | - | - | - | - |
| 2.2-2.8R | 95 | %48 | %22 | -19.3 | -0.203 | 0.67 |
| 2.8-3.6R | 262 | %50 | %14 | -39.0 | -0.149 | 0.73 |

## 4s ADX
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| ADX 0-18 | 15 | %53 | %13 | -2.2 | -0.150 | 0.71 |
| ADX 18-25 | 58 | %55 | %14 | -7.4 | -0.128 | 0.75 |
| ADX 25-35 | 97 | %49 | %19 | -15.4 | -0.158 | 0.74 |
| ADX 35-200 | 187 | %48 | %16 | -33.3 | -0.178 | 0.70 |

## Günlük/üst trend uyumu
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Aynı yönde | 304 | %49 | %17 | -51.3 | -0.169 | 0.71 |
| Yatay | 53 | %57 | %13 | -7.0 | -0.133 | 0.74 |


## BTC 4s rejimi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| BTC up | 87 | %53 | %20 | -0.3 | -0.004 | 0.99 |
| BTC down | 200 | %52 | %16 | -26.7 | -0.134 | 0.76 |
| BTC range | 26 | %27 | %15 | -14.3 | -0.550 | 0.36 |
| BTC - | 44 | %48 | %11 | -17.0 | -0.386 | 0.42 |
## Stop mesafesi (ATR)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 0-1.0 ATR | 159 | %48 | %13 | -42.4 | -0.266 | 0.56 |
| 1.0-1.5 ATR | 195 | %51 | %19 | -14.9 | -0.076 | 0.86 |
| 1.5-2.0 ATR | 3 | %67 | %0 | -1.1 | -0.368 | 0.30 |
| 2.0-9 ATR | 0 | - | - | - | - | - |

## Çıkış nedeni
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| başa baş (TP1 sonrası) | 119 | %94 | %0 | +33.5 | +0.282 | 10.45 |
| hedef | 58 | %100 | %100 | +102.3 | +1.764 | - |
| stop | 169 | %0 | %0 | -201.3 | -1.191 | 0.00 |
| süre doldu | 11 | %73 | %0 | +7.1 | +0.648 | 40.02 |

## En kötü 5 / en iyi 5 coin (net R)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| BTC | 44 | %48 | %11 | -17.0 | -0.386 | 0.42 |
| STRK | 30 | %47 | %3 | -10.4 | -0.345 | 0.43 |
| HYPE | 31 | %45 | %10 | -10.2 | -0.328 | 0.48 |
| DOGE | 33 | %42 | %18 | -9.2 | -0.278 | 0.60 |
| SOL | 45 | %51 | %13 | -8.2 | -0.182 | 0.68 |
| PEPE | 18 | %39 | %17 | -5.0 | -0.278 | 0.59 |
| ETH | 41 | %51 | %22 | -2.7 | -0.066 | 0.88 |
| ZEC | 32 | %59 | %16 | +1.0 | +0.031 | 1.07 |
| WLD | 34 | %53 | %26 | +1.1 | +0.033 | 1.06 |
| XRP | 49 | %55 | %22 | +2.2 | +0.044 | 1.09 |

## Komisyon etkisi
Ortalama brüt beklenti +0.033R, ortalama komisyon+kayma payı 0.196R → net -0.163R.

## Holdout: son 95 aktif gün (ayar seçimi dışında)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Eğitim dönemi — holdout öncesi | 172 | %51 | %17 | -24.9 | -0.145 | 0.74 |
| Holdout — son aktif dönem | 185 | %49 | %16 | -33.4 | -0.181 | 0.69 |
| Eğitim — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 49 | %53 | %16 | -7.9 | -0.161 | 0.73 |
| Holdout — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 48 | %62 | %19 | +3.9 | +0.082 | 1.19 |

## Walk-forward: geliştirme dönemi ve bağımsız son holdout
Filtre seçimi yalnızca holdout öncesi geliştirme döneminde yapılır. Eğitim: 114, iç test: 54 işlem; sınır çevresindeki embargo dönemi çıkarıldı (4 işlem). Son bağımsız holdout: 185 işlem.
| Tüm işlemler | İşlem | Kazanma | Beklenti | PF |
|---|---|---|---|---|
| Eğitim | 114 | %50 | -0.228 | 0.6 |
| Test | 54 | %56 | +0.051 | 1.1 |

Eğitimde seçilen filtreler; iç test ve son holdout sonuçları:
| Filtre | Eğitim n | Eğitim R/işlem | İç test n | İç test R/işlem | İç test PF | Son holdout n | Holdout R/işlem | Holdout PF |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
Eğitim döneminde pozitif beklentili filtre bulunamadı.

## Yorum
357 işlemde negatif beklenti: işlem başına -0.163R, PF 0.72, maks. düşüş 58.6R. Bir filtreyi seçmek için holdout beklentisi ve PF de pozitif olmalı; tek başına bu rapor gerçek işlem onayı değildir. Önce gölge/kâğıt izleme gerekir.
