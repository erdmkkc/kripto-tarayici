# Backtest (hourly_5m, ayar: pb_siki) — 10 coin, ~245 gün, komisyon+kayma sonrası net R

Üretim: 2026-12-17 18:49 UTC. Kurulum: aynı `engine.py`.
Veri: OKX geçmiş mumları. Türev/haber, geçmiş emir defteri/spread ve point-in-time coin evreni yok; coin listesi bugünkü hacim sıralamasından seçildi (hayatta kalma yanlılığı). Geçmiş sonuç geleceği garanti etmez.
5dk modu: 1H kurulum + aynı yönde 5dk teyit; tarihsel fill 5dk kapanışı, çıkışlar 5dk mumlarıyla simüle edilir. Aday puanı için 1H teknik güç≥4.5 proxy kullanılır; birleşik canlı tarayıcı puanı birebir üretilemez. 24s hacim OKX mumlarından yaklaşık hesaplanır; geçmiş spread, haber/OI ve diğer borsalar dahil değildir.
Masraf varsayımı: gidiş-dönüş %0.200.

## Genel
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Hepsi | 21 | %43 | %14 | -6.7 | -0.320 | 0.51 |

## Hacim kırılımı (OKX geçmiş mumları; spread ve emir defteri yok)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 24s hacim ≥ 8M USDT | 21 | %43 | %14 | -6.7 | -0.320 | 0.51 |
| 24s hacim 3M–8M USDT (yalnız araştırma/izleme) | 0 | - | - | - | - | - |
| Coin'e göre göreli hacim eşiği geçti | 2 | %50 | %0 | -0.8 | -0.425 | 0.25 |
| 8M hacim + göreli hacim eşiği | 2 | %50 | %0 | -0.8 | -0.425 | 0.25 |

## Yön
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| LONG | 5 | %40 | %0 | -2.6 | -0.524 | 0.21 |
| SHORT | 16 | %44 | %19 | -4.1 | -0.256 | 0.60 |

## Kurulum tipi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Geri çekilme (PB) | 21 | %43 | %14 | -6.7 | -0.320 | 0.51 |
| Kırılım (BO) | 0 | - | - | - | - | - |
| Yatay piyasada aralık kırılımı (istisna) | 0 | - | - | - | - | - |

## Puan eşiği (güç ≥ X)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| güç ≥ 3.5 | 21 | %43 | %14 | -6.7 | -0.320 | 0.51 |
| güç ≥ 4.5 | 21 | %43 | %14 | -6.7 | -0.320 | 0.51 |
| güç ≥ 5.0 | 18 | %44 | %11 | -5.9 | -0.326 | 0.47 |
| güç ≥ 5.5 | 7 | %57 | %0 | -2.1 | -0.303 | 0.38 |
| güç ≥ 6.0 | 5 | %60 | %0 | -1.2 | -0.242 | 0.46 |
| güç ≥ 6.5 | 1 | %100 | %0 | +0.3 | +0.288 | - |
| güç ≥ 7.0 | 1 | %100 | %0 | +0.3 | +0.288 | - |

## R:R (TP2) aralığı
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 1.8-2.2R | 0 | - | - | - | - | - |
| 2.2-2.8R | 10 | %60 | %30 | +1.4 | +0.137 | 1.31 |
| 2.8-3.6R | 11 | %27 | %0 | -8.1 | -0.735 | 0.11 |

## 4s ADX
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| ADX 0-18 | 1 | %0 | %0 | -1.1 | -1.060 | 0.00 |
| ADX 18-25 | 6 | %50 | %33 | +0.2 | +0.030 | 1.05 |
| ADX 25-35 | 4 | %25 | %25 | -1.7 | -0.419 | 0.51 |
| ADX 35-200 | 10 | %50 | %0 | -4.2 | -0.416 | 0.27 |

## Günlük/üst trend uyumu
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Aynı yönde | 17 | %53 | %18 | -2.1 | -0.123 | 0.77 |
| Yatay | 4 | %0 | %0 | -4.6 | -1.158 | 0.00 |


## BTC 4s rejimi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| BTC up | 5 | %40 | %0 | -2.6 | -0.524 | 0.21 |
| BTC down | 14 | %50 | %21 | -1.7 | -0.121 | 0.78 |
| BTC range | 1 | %0 | %0 | -1.2 | -1.216 | 0.00 |
| BTC - | 1 | %0 | %0 | -1.2 | -1.177 | 0.00 |
## Stop mesafesi (ATR)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 0-1.0 ATR | 5 | %20 | %0 | -4.3 | -0.861 | 0.06 |
| 1.0-1.5 ATR | 13 | %46 | %15 | -3.3 | -0.256 | 0.58 |
| 1.5-2.0 ATR | 3 | %67 | %33 | +0.9 | +0.304 | 1.80 |
| 2.0-9 ATR | 0 | - | - | - | - | - |

## Çıkış nedeni
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| başa baş (TP1 sonrası) | 6 | %100 | %0 | +2.0 | +0.329 | - |
| hedef | 3 | %100 | %100 | +4.9 | +1.630 | - |
| stop | 12 | %0 | %0 | -13.6 | -1.132 | 0.00 |

## En kötü 5 / en iyi 5 coin (net R)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| STRK | 4 | %25 | %0 | -2.8 | -0.697 | 0.13 |
| BTC | 1 | %0 | %0 | -1.2 | -1.177 | 0.00 |
| PEPE | 1 | %0 | %0 | -1.1 | -1.079 | 0.00 |
| WLD | 1 | %0 | %0 | -1.1 | -1.066 | 0.00 |
| SOL | 2 | %50 | %0 | -0.8 | -0.425 | 0.25 |
| SOL | 2 | %50 | %0 | -0.8 | -0.425 | 0.25 |
| HYPE | 5 | %40 | %40 | -0.3 | -0.067 | 0.91 |
| DOGE | 4 | %75 | %0 | -0.3 | -0.065 | 0.76 |
| ZEC | 1 | %100 | %0 | +0.4 | +0.416 | - |
| XRP | 2 | %50 | %50 | +0.4 | +0.210 | 1.37 |

## Komisyon etkisi
Ortalama brüt beklenti -0.199R, ortalama komisyon+kayma payı 0.121R → net -0.320R.

## Holdout: son 95 aktif gün (ayar seçimi dışında)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Eğitim dönemi — holdout öncesi | 10 | %50 | %10 | -2.8 | -0.284 | 0.51 |
| Holdout — son aktif dönem | 11 | %36 | %18 | -3.9 | -0.352 | 0.50 |
| Eğitim — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 1 | %100 | %0 | +0.3 | +0.272 | - |
| Holdout — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 4 | %50 | %0 | -1.7 | -0.429 | 0.26 |

## Walk-forward: geliştirme dönemi ve bağımsız son holdout
Geliştirme döneminde yeterli işlem yok (10; en az ~80 gerekir).
Bağımsız holdout işlemi: 11. Bu sayı filtre seçmek için kullanılmaz.

## Yorum
Yalnızca 21 işlem var: sonuçlar istatistiksel olarak zayıf. Coin sayısını/gün sayısını artırın.
