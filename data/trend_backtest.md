# Trend takibi testi (vadeli, long-only) — 19 coin, ~1459 gün, mum: 1D

Başlangıç sermayesi 400$, en fazla 4 pozisyon. Her pozisyon = hesap × kaldıraç / 4.
Maliyet: taraf başına %0.08 (komisyon+kayma), funding VARSAYIMI günlük %0.030 (long). Gerçek funding dönemden döneme değişir (boğada yüksek).
Kural: kapanış önceki 50 mumun en yüksek kapanışını geçerse al; önceki 20 mumun dibinin altına inerse sat. Varyant yok.
Not: evren bugünün hacimli coinleri (hayatta kalma yanlılığı var). Bakım marjı kaba (%0.5); likidasyon olursa hesap sıfırlanır.

## Kaldıraç karşılaştırması (tüm dönem)
| Senaryo | Getiri | Yıllık | En kötü düşüş | Sonda ($) | İşlem | Likidasyon |
|---|---|---|---|---|---|---|
| 1x | -5% | -1% | -78% | 380 | 80 | hayır |
| 2x | -100% | -100% | -100% | 0 | 50 | EVET |
| 3x | -100% | -100% | -100% | 0 | 50 | EVET |
| 5x | -100% | -100% | -100% | 0 | 50 | EVET |
| 2x, funding 2 kat | -100% | -100% | -100% | 0 | - | EVET |
| BTC al-tut (1x) | +156% | +27% | -67% | 1026 | - | - |

## Dönem tutarlılığı (ilk yarı / son yarı)
| Senaryo | İlk yarı getiri | İlk yarı düşüş | Son yarı getiri | Son yarı düşüş |
|---|---|---|---|---|
| 1x | +209% | -50% | -69% | -75% |
| 2x | +364% | -71% | -100% | -100% |
| 3x | +374% | -84% | -100% | -100% |
| 5x | +40% | -97% | -100% | -100% |
| BTC al-tut | +535% | -33% | -60% | -67% |

## Yıllık getiri
| Yıl | 1x | 2x | 3x | 5x | BTC al-tut |
|---|---|---|---|---|---|
| 2022 | +0% | +0% | +0% | +0% | -1% |
| 2023 | +78% | +117% | +113% | -16% | +158% |
| 2024 | +51% | +72% | +70% | +18% | +121% |
| 2025 | -44% | -100% | -100% | -100% | -7% |
| 2026 | -37% | +0% | +0% | +0% | -51% |

## Kontrol: rastgele giriş (aynı çıkış kuralı, aynı boyut, aynı giriş sıklığı)
| Kaldıraç | Seed | Getiri | En kötü düşüş | İşlem | Likidasyon |
|---|---|---|---|---|---|
| 1x | 1 | -63% | -90% | 170 | hayır |
| 1x | 2 | +24% | -92% | 185 | hayır |
| 1x | 3 | -42% | -91% | 191 | hayır |
| 1x | 4 | +26% | -87% | 176 | hayır |
| 1x | 5 | -58% | -92% | 181 | hayır |
| 2x | 1 | -100% | -100% | 107 | EVET |
| 2x | 2 | -100% | -100% | 108 | EVET |
| 2x | 3 | -100% | -100% | 110 | EVET |
| 2x | 4 | -100% | -100% | 108 | EVET |
| 2x | 5 | -100% | -100% | 111 | EVET |

## İşlem istatistiği (2x)
50 işlem, kazanma %48, ortalama işlem getirisi (fiyat) %+13.4. Trend takibinde düşük kazanma oranı normaldir; kazançlar birkaç büyük harekette toplanır.

## Kabul kuralı (test öncesi yazıldı)
2x senaryoda: (1) her iki yarıda pozitif getiri, (2) en kötü düşüş %40'ın altında, (3) likidasyon yok, (4) rastgele girişin tüm seed'lerinin belirgin üstünde, (5) getiri/düşüş oranı BTC al-tut'tan iyi.
