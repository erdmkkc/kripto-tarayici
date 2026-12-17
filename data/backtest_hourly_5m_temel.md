# Backtest (hourly_5m, ayar: temel) — 10 coin, ~245 gün, komisyon+kayma sonrası net R

Üretim: 2026-12-17 18:48 UTC. Kurulum: aynı `engine.py`.
Veri: OKX geçmiş mumları. Türev/haber, geçmiş emir defteri/spread ve point-in-time coin evreni yok; coin listesi bugünkü hacim sıralamasından seçildi (hayatta kalma yanlılığı). Geçmiş sonuç geleceği garanti etmez.
5dk modu: 1H kurulum + aynı yönde 5dk teyit; tarihsel fill 5dk kapanışı, çıkışlar 5dk mumlarıyla simüle edilir. Aday puanı için 1H teknik güç≥4.5 proxy kullanılır; birleşik canlı tarayıcı puanı birebir üretilemez. 24s hacim OKX mumlarından yaklaşık hesaplanır; geçmiş spread, haber/OI ve diğer borsalar dahil değildir.
Masraf varsayımı: gidiş-dönüş %0.200.

## Genel
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Hepsi | 32 | %41 | %16 | -10.2 | -0.318 | 0.51 |

## Hacim kırılımı (OKX geçmiş mumları; spread ve emir defteri yok)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 24s hacim ≥ 8M USDT | 32 | %41 | %16 | -10.2 | -0.318 | 0.51 |
| 24s hacim 3M–8M USDT (yalnız araştırma/izleme) | 0 | - | - | - | - | - |
| Coin'e göre göreli hacim eşiği geçti | 7 | %29 | %0 | -4.5 | -0.637 | 0.13 |
| 8M hacim + göreli hacim eşiği | 7 | %29 | %0 | -4.5 | -0.637 | 0.13 |

## Yön
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| LONG | 11 | %45 | %18 | -2.7 | -0.244 | 0.60 |
| SHORT | 21 | %38 | %14 | -7.5 | -0.356 | 0.47 |

## Kurulum tipi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Geri çekilme (PB) | 27 | %44 | %19 | -6.6 | -0.243 | 0.61 |
| Kırılım (BO) | 5 | %20 | %0 | -3.6 | -0.722 | 0.09 |
| Yatay piyasada aralık kırılımı (istisna) | 0 | - | - | - | - | - |

## Puan eşiği (güç ≥ X)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| güç ≥ 3.5 | 32 | %41 | %16 | -10.2 | -0.318 | 0.51 |
| güç ≥ 4.5 | 32 | %41 | %16 | -10.2 | -0.318 | 0.51 |
| güç ≥ 5.0 | 25 | %36 | %8 | -11.6 | -0.466 | 0.33 |
| güç ≥ 5.5 | 12 | %42 | %0 | -5.6 | -0.466 | 0.23 |
| güç ≥ 6.0 | 9 | %44 | %0 | -3.5 | -0.391 | 0.28 |
| güç ≥ 6.5 | 3 | %67 | %0 | -0.4 | -0.134 | 0.62 |
| güç ≥ 7.0 | 2 | %100 | %0 | +0.7 | +0.329 | - |

## R:R (TP2) aralığı
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 1.8-2.2R | 2 | %50 | %50 | +0.1 | +0.068 | 1.12 |
| 2.2-2.8R | 16 | %50 | %25 | -0.5 | -0.031 | 0.94 |
| 2.8-3.6R | 14 | %29 | %0 | -9.8 | -0.701 | 0.13 |

## 4s ADX
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| ADX 0-18 | 1 | %0 | %0 | -1.1 | -1.060 | 0.00 |
| ADX 18-25 | 8 | %38 | %25 | -2.1 | -0.266 | 0.63 |
| ADX 25-35 | 7 | %43 | %29 | -1.2 | -0.169 | 0.74 |
| ADX 35-200 | 16 | %44 | %6 | -5.8 | -0.363 | 0.39 |

## Günlük/üst trend uyumu
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Aynı yönde | 27 | %44 | %15 | -6.8 | -0.253 | 0.58 |
| Yatay | 5 | %20 | %20 | -3.3 | -0.669 | 0.28 |


## BTC 4s rejimi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| BTC up | 9 | %44 | %11 | -2.8 | -0.309 | 0.50 |
| BTC down | 18 | %44 | %17 | -4.6 | -0.255 | 0.59 |
| BTC range | 2 | %50 | %50 | +0.1 | +0.036 | 1.06 |
| BTC - | 3 | %0 | %0 | -2.9 | -0.959 | 0.00 |
## Stop mesafesi (ATR)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 0-1.0 ATR | 7 | %29 | %14 | -4.2 | -0.596 | 0.27 |
| 1.0-1.5 ATR | 14 | %43 | %14 | -4.5 | -0.321 | 0.50 |
| 1.5-2.0 ATR | 10 | %40 | %20 | -1.9 | -0.189 | 0.69 |
| 2.0-9 ATR | 1 | %100 | %0 | +0.4 | +0.370 | - |

## Çıkış nedeni
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| başa baş (TP1 sonrası) | 8 | %100 | %0 | +2.8 | +0.348 | - |
| hedef | 5 | %100 | %100 | +7.9 | +1.586 | - |
| stop | 18 | %0 | %0 | -20.4 | -1.132 | 0.00 |
| süre doldu | 1 | %0 | %0 | -0.5 | -0.505 | 0.00 |

## En kötü 5 / en iyi 5 coin (net R)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| BTC | 3 | %0 | %0 | -2.9 | -0.959 | 0.00 |
| STRK | 4 | %25 | %0 | -2.8 | -0.697 | 0.13 |
| ETH | 2 | %0 | %0 | -2.3 | -1.133 | 0.00 |
| HYPE | 7 | %43 | %29 | -1.1 | -0.161 | 0.77 |
| PEPE | 1 | %0 | %0 | -1.1 | -1.079 | 0.00 |
| WLD | 1 | %0 | %0 | -1.1 | -1.066 | 0.00 |
| ZEC | 2 | %50 | %0 | -0.6 | -0.322 | 0.39 |
| DOGE | 4 | %75 | %0 | -0.3 | -0.065 | 0.76 |
| XRP | 3 | %67 | %33 | +0.9 | +0.286 | 1.75 |
| SOL | 5 | %60 | %40 | +1.1 | +0.214 | 1.48 |

## Komisyon etkisi
Ortalama brüt beklenti -0.201R, ortalama komisyon+kayma payı 0.117R → net -0.318R.

## Holdout: son 95 aktif gün (ayar seçimi dışında)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Eğitim dönemi — holdout öncesi | 19 | %47 | %16 | -4.1 | -0.217 | 0.62 |
| Holdout — son aktif dönem | 13 | %31 | %15 | -6.1 | -0.465 | 0.39 |
| Eğitim — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 1 | %100 | %0 | +0.3 | +0.272 | - |
| Holdout — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 5 | %40 | %0 | -2.8 | -0.555 | 0.18 |

## Walk-forward: geliştirme dönemi ve bağımsız son holdout
Geliştirme döneminde yeterli işlem yok (19; en az ~80 gerekir).
Bağımsız holdout işlemi: 13. Bu sayı filtre seçmek için kullanılmaz.

## Yorum
Yalnızca 32 işlem var: sonuçlar istatistiksel olarak zayıf. Coin sayısını/gün sayısını artırın.
