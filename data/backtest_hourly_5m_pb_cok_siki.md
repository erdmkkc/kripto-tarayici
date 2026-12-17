# Backtest (hourly_5m, ayar: pb_cok_siki) — 10 coin, ~245 gün, komisyon+kayma sonrası net R

Üretim: 2026-12-17 18:50 UTC. Kurulum: aynı `engine.py`.
Veri: OKX geçmiş mumları. Türev/haber, geçmiş emir defteri/spread ve point-in-time coin evreni yok; coin listesi bugünkü hacim sıralamasından seçildi (hayatta kalma yanlılığı). Geçmiş sonuç geleceği garanti etmez.
5dk modu: 1H kurulum + aynı yönde 5dk teyit; tarihsel fill 5dk kapanışı, çıkışlar 5dk mumlarıyla simüle edilir. Aday puanı için 1H teknik güç≥4.5 proxy kullanılır; birleşik canlı tarayıcı puanı birebir üretilemez. 24s hacim OKX mumlarından yaklaşık hesaplanır; geçmiş spread, haber/OI ve diğer borsalar dahil değildir.
Masraf varsayımı: gidiş-dönüş %0.200.

## Genel
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Hepsi | 11 | %27 | %9 | -7.1 | -0.642 | 0.23 |

## Hacim kırılımı (OKX geçmiş mumları; spread ve emir defteri yok)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 24s hacim ≥ 8M USDT | 11 | %27 | %9 | -7.1 | -0.642 | 0.23 |
| 24s hacim 3M–8M USDT (yalnız araştırma/izleme) | 0 | - | - | - | - | - |
| Coin'e göre göreli hacim eşiği geçti | 0 | - | - | - | - | - |
| 8M hacim + göreli hacim eşiği | 0 | - | - | - | - | - |

## Yön
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| LONG | 2 | %0 | %0 | -2.2 | -1.105 | 0.00 |
| SHORT | 9 | %33 | %11 | -4.8 | -0.539 | 0.31 |

## Kurulum tipi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Geri çekilme (PB) | 11 | %27 | %9 | -7.1 | -0.642 | 0.23 |
| Kırılım (BO) | 0 | - | - | - | - | - |
| Yatay piyasada aralık kırılımı (istisna) | 0 | - | - | - | - | - |

## Puan eşiği (güç ≥ X)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| güç ≥ 3.5 | 11 | %27 | %9 | -7.1 | -0.642 | 0.23 |
| güç ≥ 4.5 | 11 | %27 | %9 | -7.1 | -0.642 | 0.23 |
| güç ≥ 5.0 | 8 | %25 | %0 | -6.2 | -0.776 | 0.08 |
| güç ≥ 5.5 | 2 | %50 | %0 | -0.9 | -0.433 | 0.26 |
| güç ≥ 6.0 | 1 | %100 | %0 | +0.3 | +0.310 | - |
| güç ≥ 6.5 | 0 | - | - | - | - | - |
| güç ≥ 7.0 | 0 | - | - | - | - | - |

## R:R (TP2) aralığı
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 1.8-2.2R | 0 | - | - | - | - | - |
| 2.2-2.8R | 4 | %50 | %25 | -0.5 | -0.115 | 0.80 |
| 2.8-3.6R | 7 | %14 | %0 | -6.6 | -0.943 | 0.04 |

## 4s ADX
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| ADX 0-18 | 0 | - | - | - | - | - |
| ADX 18-25 | 3 | %33 | %33 | -0.7 | -0.236 | 0.69 |
| ADX 25-35 | 1 | %0 | %0 | -1.2 | -1.216 | 0.00 |
| ADX 35-200 | 7 | %29 | %0 | -5.1 | -0.734 | 0.10 |

## Günlük/üst trend uyumu
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Aynı yönde | 7 | %43 | %14 | -2.4 | -0.347 | 0.47 |
| Yatay | 4 | %0 | %0 | -4.6 | -1.158 | 0.00 |


## BTC 4s rejimi
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| BTC up | 2 | %0 | %0 | -2.2 | -1.105 | 0.00 |
| BTC down | 7 | %43 | %14 | -2.5 | -0.351 | 0.46 |
| BTC range | 1 | %0 | %0 | -1.2 | -1.216 | 0.00 |
| BTC - | 1 | %0 | %0 | -1.2 | -1.177 | 0.00 |
## Stop mesafesi (ATR)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| 0-1.0 ATR | 5 | %20 | %0 | -4.3 | -0.861 | 0.06 |
| 1.0-1.5 ATR | 6 | %33 | %17 | -2.8 | -0.459 | 0.41 |
| 1.5-2.0 ATR | 0 | - | - | - | - | - |
| 2.0-9 ATR | 0 | - | - | - | - | - |

## Çıkış nedeni
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| başa baş (TP1 sonrası) | 2 | %100 | %0 | +0.6 | +0.284 | - |
| hedef | 1 | %100 | %100 | +1.6 | +1.565 | - |
| stop | 8 | %0 | %0 | -9.2 | -1.149 | 0.00 |

## En kötü 5 / en iyi 5 coin (net R)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| HYPE | 3 | %0 | %0 | -3.7 | -1.219 | 0.00 |
| BTC | 1 | %0 | %0 | -1.2 | -1.177 | 0.00 |
| PEPE | 1 | %0 | %0 | -1.1 | -1.079 | 0.00 |
| STRK | 1 | %0 | %0 | -1.1 | -1.068 | 0.00 |
| WLD | 1 | %0 | %0 | -1.1 | -1.066 | 0.00 |
| PEPE | 1 | %0 | %0 | -1.1 | -1.079 | 0.00 |
| STRK | 1 | %0 | %0 | -1.1 | -1.068 | 0.00 |
| WLD | 1 | %0 | %0 | -1.1 | -1.066 | 0.00 |
| XRP | 2 | %50 | %50 | +0.4 | +0.210 | 1.37 |
| DOGE | 2 | %100 | %0 | +0.6 | +0.284 | - |

## Komisyon etkisi
Ortalama brüt beklenti -0.493R, ortalama komisyon+kayma payı 0.149R → net -0.642R.

## Holdout: son 95 aktif gün (ayar seçimi dışında)
| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |
|---|---|---|---|---|---|---|
| Eğitim dönemi — holdout öncesi | 6 | %33 | %17 | -2.9 | -0.476 | 0.39 |
| Holdout — son aktif dönem | 5 | %20 | %0 | -4.2 | -0.841 | 0.07 |
| Eğitim — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 0 | - | - | - | - | - |
| Holdout — PB, güç≥5.5, ADX≥25, R:R≥2.2 | 2 | %50 | %0 | -0.9 | -0.433 | 0.26 |

## Walk-forward: geliştirme dönemi ve bağımsız son holdout
Geliştirme döneminde yeterli işlem yok (6; en az ~80 gerekir).
Bağımsız holdout işlemi: 5. Bu sayı filtre seçmek için kullanılmaz.

## Yorum
Yalnızca 11 işlem var: sonuçlar istatistiksel olarak zayıf. Coin sayısını/gün sayısını artırın.
