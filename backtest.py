"""Geçmiş veri testi: canlı botla AYNI strateji motorunu (engine.py) OKX geçmişi üzerinde çalıştırır.

Kullanım (GitHub Actions > Backtest > Run workflow) ya da yerelde:
    BT_MODE=hourly BT_COINS=25 BT_DAYS=150 python backtest.py
    BT_MODE=h4     BT_COINS=60 BT_DAYS=700 python backtest.py   # 4 saatlik: ayni ayarlar, sadece zaman dilimi

Çıktı: data/backtest_<mod>.md (okunur özet) ve data/backtest_<mod>.json (ham işlemler).
Not: türev/haber ajanları geçmişte yok; burada yalnızca teknik motor (trend + seviye + stop/hedef) ölçülür.
Sonuçlar KOMİSYON+KAYMA sonrası net R'dir. Tüm işlemler kayıt edilir; eşikler işlem sonrası süzülerek
(güç, R:R, ADX, yön, kurulum tipi) hangi filtrenin işe yaradığı görülür.
"""
import json
import os
import random
import sys
import time
from bisect import bisect_right
from concurrent.futures import ThreadPoolExecutor

import engine
import scan

MODE = os.environ.get("BT_MODE", "hourly")
N_COINS = int(os.environ.get("BT_COINS", "25" if MODE == "hourly" else "60"))
DAYS = int(os.environ.get("BT_DAYS", "150" if MODE == "hourly" else "700"))
RANDOM_TEST = os.environ.get("BT_RANDOM", "1") == "1"   # rastgele giris kontrol testi
HOUR = 3600_000

if MODE == "hourly":
    BAR, BASE, TF_T, TF_H = "1H", HOUR, 4 * HOUR, 24 * HOUR
    CFG, FEE, HOLD, COOL, MIN_WARM = dict(scan.CFG_H), scan.FEE_ROUNDTRIP_PCT, 36, 6, 56 * 24
elif MODE == "h4":
    # Ayni oranlar (giris : trend : ust = 1 : 4 : 24 yerine 4s : 16s : 1g), ayni ayarlar, ayni mum sayilari.
    # MIN_WARM = 56 gun (mum sayisi olarak), boylece ust TF (gunluk) icin >=55 mum olur.
    BAR, BASE, TF_T, TF_H = "4H", 4 * HOUR, 16 * HOUR, 24 * HOUR
    CFG, FEE, HOLD, COOL, MIN_WARM = dict(scan.CFG_H), scan.FEE_ROUNDTRIP_PCT, 36, 6, 56 * 6
else:
    raise ValueError("BT_MODE yalnızca 'hourly' veya 'h4' olabilir")
CFG["min_strength"] = min(CFG["min_strength"], 3.5)      # hepsini kaydet, sonra süz
# Ayni veri uzerinde birden fazla ayar karsilastirilir (indirme en pahali kisim)
VARIANTS = {"temel": {},
             "pb_siki": {"enable_bo": False, "min_rr2": 2.2, "max_stop_atr": 1.5},
             "pb_cok_siki": {"enable_bo": False, "min_rr2": 2.5, "max_stop_atr": 1.2}}
SEEN_DAYS = 95      # ilk backtest'te (ayarlari belirlerken) gorulen son gun sayisi: bundan eskisi "yeni donem"


def history(inst, bars):
    """OKX geçmiş mumları (eskiden yeniye, kapanmış)."""
    out, after = [], None
    while len(out) < bars:
        params = {"instId": inst, "bar": BAR, "limit": "100"}
        if after:
            params["after"] = str(after)
        rows = scan.okx("/api/v5/market/history-candles", params)
        if not rows:
            break
        for r in rows:
            if r[8] != "1":
                continue
            close = float(r[4])
            qv = float(r[7]) if len(r) > 7 and r[7] else float(r[6]) * close
            out.append({"ts": int(r[0]), "o": float(r[1]), "h": float(r[2]), "l": float(r[3]), "c": close, "qv": qv})
        after = int(rows[-1][0])
        time.sleep(0.12)
    out.sort(key=lambda c: c["ts"])
    return out[-bars:]


class Frames:
    """Bir serinin üst zaman dilimi görünümleri; her an için yalnızca KAPANMIŞ üst mumları verir."""
    def __init__(self, series):
        self.S = series
        self.Rt = engine.resample(series, TF_T, BASE)
        self.Rh = engine.resample(series, TF_H, BASE)
        self.at = [r["ts"] + TF_T - BASE for r in self.Rt]
        self.ah = [r["ts"] + TF_H - BASE for r in self.Rh]

    def at_ts(self, t):
        jt, jh = bisect_right(self.at, t), bisect_right(self.ah, t)
        return jt, jh


def run_coin(name, series, btc_frames, start_ts, cfg):
    fr = Frames(series)
    trades = []
    btc_cache = {}
    busy_until = -1
    i = 0
    n = len(series)
    while i < n - 2:
        c = series[i]
        t = c["ts"]
        if t < start_ts or i <= busy_until:
            i += 1
            continue
        jt, jh = fr.at_ts(t)
        ce = series[max(0, i - 299):i + 1]
        ct = fr.Rt[max(0, jt - 100):jt]
        ch = fr.Rh[max(0, jh - 100):jh]
        bctx = None
        if btc_frames is not None and name != "BTC":
            bj = btc_frames.at_ts(t)
            if bj not in btc_cache:
                bct = btc_frames.Rt[max(0, bj[0] - 100):bj[0]]
                bch = btc_frames.Rh[max(0, bj[1] - 100):bj[1]]
                btc_cache[bj] = {"t": engine.trend_state(bct)["dir"],
                                 "h": engine.trend_state(bch)["dir"] if len(bch) >= 55 else "range"}
            bctx = btc_cache[bj]
        setup, why = engine.find_setup(name, ce, ct, ch, bctx, cfg)
        if not setup:
            i += 1
            continue
        tr = {"dir": setup["dir"], "entry": setup["price"], "stop": setup["stop"], "tp1": setup["tp1"],
              "target": setup["tp2"], "tp1_r": 1.0, "fee_pct": FEE}
        fut = series[i + 1:i + 1 + HOLD]
        closed = engine.advance_trade(tr, fut, FEE)
        if not closed and fut:
            engine.mark_expired(tr, fut[-1]["c"], fut[-1]["ts"], FEE, "süre doldu")
        elif not closed:
            break
        held = max(1, int((tr["closed_ts"] - t) // BASE))
        trades.append({
            "coin": name, "ts": t, "dir": setup["dir"], "setup": setup["setup"], "strength": setup["strength"],
            "rr2": round(setup["rr2"], 2), "stop_atr": round(setup["stop_d"] / setup["atr"], 2),
            "adx": round(setup["adx"] or 0, 1), "t_dir": setup["t_dir"], "h_dir": setup["h_dir"],
            "exception": bool(setup["exception"]), "vr": round(setup["vr"], 2),
            "rsi": round(setup["rsi"] or 0, 1), "btc_t": (bctx or {}).get("t", "-"),
            "reason": tr["reason"], "tp1_hit": bool(tr.get("tp1_hit")), "bars": held,
            "r_gross": tr["r_gross"], "r_net": tr["r_net"], "fee_r": tr["fee_r"]})
        busy_until = i + held + COOL
        i += 1
    return trades


def run_coin_random(name, series, start_ts, cfg, kind, p, rr_pool, rng):
    """KONTROL TESTI: giris sinyali yok. Ayni cikis mantigi (stop, TP1, TP2, bekleme, komisyon) ile
    rastgele zamanda islem acar. Stop mesafesi (ATR) ve TP2 (R) gercek islemlerin dagilimindan cekilir.
    kind='yon': yon yazi-tura. kind='trend': yon = 16s trend yonu (yatayda islem yok), zaman rastgele.
    Gercek strateji bunun belirgin ustunde degilse giris sinyalinin katkisi yok demektir."""
    fr = Frames(series)
    trades, busy_until, n = [], -1, len(series)
    i = 0
    while i < n - 2:
        t = series[i]["ts"]
        if t < start_ts or i <= busy_until or rng.random() > p:
            i += 1
            continue
        ce = series[max(0, i - 299):i + 1]
        a = engine.atr_abs(ce)
        if not a:
            i += 1
            continue
        if kind == "trend":
            jt, _ = fr.at_ts(t)
            td = engine.trend_state(fr.Rt[max(0, jt - 100):jt])["dir"]
            if td == "range":
                i += 1
                continue
            d = "LONG" if td == "up" else "SHORT"
        else:
            d = rng.choice(("LONG", "SHORT"))
        s_ = 1 if d == "LONG" else -1
        stop_atr, rr2 = rng.choice(rr_pool)
        price, stop_d = series[i]["c"], stop_atr * a
        tr = {"dir": d, "entry": price, "stop": price - s_ * stop_d, "tp1": price + s_ * stop_d,
              "target": price + s_ * rr2 * stop_d, "tp1_r": 1.0, "fee_pct": FEE}
        fut = series[i + 1:i + 1 + HOLD]
        if not fut:
            break
        if not engine.advance_trade(tr, fut, FEE):
            engine.mark_expired(tr, fut[-1]["c"], fut[-1]["ts"], FEE, "süre doldu")
        held = max(1, int((tr["closed_ts"] - t) // BASE))
        trades.append({"coin": name, "ts": t, "dir": d, "reason": tr["reason"], "tp1_hit": bool(tr.get("tp1_hit")),
                       "r_gross": tr["r_gross"], "r_net": tr["r_net"], "fee_r": tr["fee_r"]})
        busy_until = i + held + COOL
        i += 1
    return trades


# ------------------------------------------------------------------ raporlama
def stat(L):
    n = len(L)
    if not n:
        return None
    w = [t["r_net"] for t in L if t["r_net"] > 0]
    l = [t["r_net"] for t in L if t["r_net"] < 0]
    net = sum(t["r_net"] for t in L)
    eq = pk = dd = 0.0
    for t in sorted(L, key=lambda x: x["ts"]):
        eq += t["r_net"]
        pk = max(pk, eq)
        dd = max(dd, pk - eq)
    return {"n": n, "win": 100 * len(w) / n, "net": net, "exp": net / n,
            "pf": (sum(w) / abs(sum(l))) if l else None, "dd": dd,
            "tp1": 100 * sum(1 for t in L if t["tp1_hit"]) / n,
            "full": 100 * sum(1 for t in L if t["reason"] == "hedef") / n}


def row(label, L):
    s = stat(L)
    if not s:
        return f"| {label} | 0 | - | - | - | - | - |"
    pf = "-" if s["pf"] is None else f"{s['pf']:.2f}"
    return (f"| {label} | {s['n']} | %{s['win']:.0f} | %{s['full']:.0f} | {s['net']:+.1f} | "
            f"{s['exp']:+.3f} | {pf} |")


def walk_forward(trades):
    """Filtreleri erken dönemde seç, zamanla ayrılmış ve embargo uygulanmış testte doğrula."""
    out = ["", "## Zaman bölünmesi (walk-forward): eğitim, embargo, test"]
    if len(trades) < 80:
        return out + ["Yeterli işlem yok (en az ~80 gerekir)."]
    timeline = sorted({t["ts"] for t in trades})
    cut = timeline[int(len(timeline) * 0.67)]
    embargo_ms = HOLD * BASE
    tr = [t for t in trades if t["ts"] < cut - embargo_ms]
    te = [t for t in trades if t["ts"] >= cut + embargo_ms]
    omitted = sum(1 for t in trades if cut - embargo_ms <= t["ts"] < cut + embargo_ms)
    out.append(f"Eğitim: {len(tr)} işlem, test: {len(te)} işlem, sınır çevresindeki embargo dönemi çıkarıldı ({omitted} işlem).")
    out += ["| Tüm işlemler | İşlem | Kazanma | Beklenti | PF |", "|---|---|---|---|---|"]
    for lab, L in (("Eğitim", tr), ("Test", te)):
        s = stat(L)
        if s:
            out.append(f"| {lab} | {s['n']} | %{s['win']:.0f} | {s['exp']:+.3f} | {'-' if s['pf'] is None else round(s['pf'], 2)} |")
    combos = []
    for st in (None, "PB", "BO"):
        for sth in (3.5, 4.5, 5.5, 6.0):
            for adx_min in (0, 18, 25):
                for al in (False, True):
                    for rr in (1.8, 2.2):
                        def f(t, st=st, sth=sth, adx_min=adx_min, al=al, rr=rr):
                            return ((st is None or t["setup"] == st) and t["strength"] >= sth and t["adx"] >= adx_min
                                    and t["rr2"] >= rr
                                    and (not al or t["h_dir"] == ("up" if t["dir"] == "LONG" else "down")))
                        a = [t for t in tr if f(t)]
                        if len(a) < 25:
                            continue
                        s = stat(a)
                        if s["exp"] <= 0:
                            continue
                        lab = (f"{st or 'PB+BO'}, güç≥{sth}, ADX≥{adx_min}, R:R≥{rr}" + (", günlük uyumlu" if al else ""))
                        combos.append((s["exp"], lab, f))
    combos.sort(key=lambda x: -x[0])
    out += ["", "En iyi eğitim filtreleri ve TEST sonuçları:",
            "| Filtre | Eğitim işlem | Eğitim kazanma | Eğitim beklenti | TEST işlem | TEST kazanma | TEST beklenti | TEST PF |",
            "|---|---|---|---|---|---|---|---|"]
    for exp, lab, f in combos[:10]:
        a, b = stat([t for t in tr if f(t)]), stat([t for t in te if f(t)])
        if b:
            out.append(f"| {lab} | {a['n']} | %{a['win']:.0f} | {a['exp']:+.3f} | {b['n']} | %{b['win']:.0f} | "
                       f"{b['exp']:+.3f} | {'-' if b['pf'] is None else round(b['pf'], 2)} |")
        else:
            out.append(f"| {lab} | {a['n']} | %{a['win']:.0f} | {a['exp']:+.3f} | 0 | - | - | - |")
    if not combos:
        out.append("Eğitim döneminde pozitif beklentili filtre bulunamadı.")
    return out


def report(trades, coins, days, vname="temel", cut=None):
    H = "| Segment | İşlem | Kazanma | Tam hedef | Net R | Beklenti (R/işlem) | PF |\n|---|---|---|---|---|---|---|"
    out = [f"# Backtest ({MODE}, ayar: {vname}) — {len(coins)} coin, ~{days} gün, komisyon+kayma sonrası net R",
           "", f"Üretim: {time.strftime('%Y-%m-%d %H:%M', time.gmtime())} UTC. Kurulum: aynı `engine.py`.",
           "Not: türev/haber ajanları yok; yalnızca teknik motor. Geçmiş sonuç geleceği garanti etmez; "
           "evren bugünün en hacimli coinleri (hayatta kalma yanlılığı var).", "", "## Genel", H, row("Hepsi", trades), ""]
    out += ["## Yön", H, row("LONG", [t for t in trades if t["dir"] == "LONG"]),
            row("SHORT", [t for t in trades if t["dir"] == "SHORT"]), ""]
    out += ["## Kurulum tipi", H]
    for k, lab in (("PB", "Geri çekilme (PB)"), ("BO", "Kırılım (BO)")):
        out.append(row(lab, [t for t in trades if t["setup"] == k]))
    out.append(row("Yatay piyasada aralık kırılımı (istisna)", [t for t in trades if t["exception"]]))
    out += ["", "## Puan eşiği (güç ≥ X)", H]
    for th in (3.5, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0):
        out.append(row(f"güç ≥ {th}", [t for t in trades if t["strength"] >= th]))
    out += ["", "## R:R (TP2) aralığı", H]
    for lo, hi in ((1.8, 2.2), (2.2, 2.8), (2.8, 3.6)):
        out.append(row(f"{lo}-{hi}R", [t for t in trades if lo <= t["rr2"] < hi]))
    out += ["", "## 4s ADX", H]
    for lo, hi in ((0, 18), (18, 25), (25, 35), (35, 200)):
        out.append(row(f"ADX {lo}-{hi}", [t for t in trades if lo <= t["adx"] < hi]))
    out += ["", "## Günlük/üst trend uyumu", H,
            row("Aynı yönde", [t for t in trades if t["h_dir"] == ("up" if t["dir"] == "LONG" else "down")]),
            row("Yatay", [t for t in trades if t["h_dir"] == "range"]), ""]
    out += ["", "## BTC 4s rejimi", H]
    for regime in ("up", "down", "range", "-"):
        out.append(row(f"BTC {regime}", [t for t in trades if t.get("btc_t", "-") == regime]))
    out += ["## Stop mesafesi (ATR)", H]
    for lo, hi in ((0, 1.0), (1.0, 1.5), (1.5, 2.0), (2.0, 9)):
        out.append(row(f"{lo}-{hi} ATR", [t for t in trades if lo <= t["stop_atr"] < hi]))
    out += ["", "## Çıkış nedeni", H]
    for k in sorted({t["reason"] for t in trades}):
        out.append(row(k, [t for t in trades if t["reason"] == k]))
    by = {}
    for t in trades:
        by.setdefault(t["coin"], []).append(t)
    ranked = sorted(by.items(), key=lambda kv: sum(x["r_net"] for x in kv[1]))
    out += ["", "## En kötü 5 / en iyi 5 coin (net R)", H]
    for name, L in ranked[:5] + ranked[-5:]:
        out.append(row(name, L))
    if trades:
        fee = sum(t["fee_r"] for t in trades) / len(trades)
        gross = sum(t["r_gross"] for t in trades) / len(trades)
        out += ["", "## Komisyon etkisi", f"Ortalama brüt beklenti {gross:+.3f}R, ortalama komisyon+kayma payı {fee:.3f}R → net {gross - fee:+.3f}R."]
    if cut:
        out += ["", f"## Yeni dönem (ayarları belirlerken görmediğimiz, son {SEEN_DAYS} günden ESKİ) ve eski dönem", H]
        out += [row("Yeni dönem — hepsi", [t for t in trades if t["ts"] < cut]),
                row("Eski dönem — hepsi", [t for t in trades if t["ts"] >= cut])]
        pbf = lambda t: t["setup"] == "PB" and t["strength"] >= 5.5 and t["adx"] >= 25 and t["rr2"] >= 2.2
        out += [row("Yeni dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2", [t for t in trades if t["ts"] < cut and pbf(t)]),
                row("Eski dönem — PB, güç≥5.5, ADX≥25, R:R≥2.2", [t for t in trades if t["ts"] >= cut and pbf(t)])]
    out += walk_forward(trades)
    s = stat(trades)
    out += ["", "## Yorum"]
    if not s:
        out.append("Hiç işlem üretilmedi.")
    elif s["n"] < 100:
        out.append(f"Yalnızca {s['n']} işlem var: sonuçlar istatistiksel olarak zayıf. Coin sayısını/gün sayısını artırın.")
    else:
        verdict = ("pozitif beklenti" if s["exp"] > 0.05 else "sıfıra yakın beklenti" if s["exp"] > -0.05 else "negatif beklenti")
        out.append(f"{s['n']} işlemde {verdict}: işlem başına {s['exp']:+.3f}R, PF {('-' if s['pf'] is None else round(s['pf'], 2))}, "
                   f"maks. düşüş {s['dd']:.1f}R. Segment tablolarında beklentisi pozitif ve örnek sayısı yeterli olan filtreleri canlıya alın.")
    return "\n".join(out) + "\n"


def main():
    t0 = time.time()
    tick = scan.fetch_okx_tickers()
    cats = scan.safe(scan.fetch_okx_categories, default={}) or {}
    names = [n for n in tick if n not in scan.EXCLUDE and not scan.is_non_crypto(n, cats)]
    names.sort(key=lambda n: tick[n]["vol"], reverse=True)
    names = [n for n in names][:N_COINS]
    if "BTC" not in names:
        names.insert(0, "BTC")
    bars = DAYS * 24 * HOUR // BASE + 40
    print(f"{MODE}: {len(names)} coin, {bars} mum/coin indiriliyor...", flush=True)

    def dl(n):
        try:
            return n, history(tick[n]["inst"], bars)
        except Exception as e:
            print(f"{n} indirilemedi: {e}")
            return n, []
    with ThreadPoolExecutor(4) as ex:
        data = dict(ex.map(dl, names))
    print(f"indirme {time.time() - t0:.0f}s", flush=True)
    btc = data.get("BTC") or []
    btc_frames = Frames(btc) if len(btc) > 500 else None
    latest = max((s[-1]["ts"] for s in data.values() if s), default=0)
    first = min((s[0]["ts"] for s in data.values() if s), default=0)
    days = (latest - first) / 86400_000 - MIN_WARM * BASE / 86400_000
    cut = latest - SEEN_DAYS * 86400_000
    os.makedirs("data", exist_ok=True)
    summary = [f"# Backtest özeti ({MODE}) — {len(names)} coin, ~{int(days)} gün",
               "", "Net R = komisyon+kayma sonrası. 'Yeni dönem' = ayarları seçerken görmediğimiz, daha eski veri.", "",
               "| Ayar | Dönem | İşlem | Kazanma | Net R | Beklenti | PF |", "|---|---|---|---|---|---|---|"]
    real_by_variant = {}
    for vname, over in VARIANTS.items():
        cfg = dict(CFG)
        cfg.update(over)
        trades = []
        for n, series in data.items():
            if len(series) < MIN_WARM + 200:
                print(f"{n}: yetersiz veri ({len(series)})")
                continue
            trades += run_coin(n, series, btc_frames, series[0]["ts"] + MIN_WARM * BASE, cfg)
        real_by_variant[vname] = trades
        print(f"[{vname}] toplam {len(trades)} işlem, {time.time() - t0:.0f}s", flush=True)
        with open(f"data/backtest_{MODE}_{vname}.json", "w", encoding="utf-8") as f:
            json.dump({"mode": MODE, "variant": vname, "overrides": over, "coins": names, "trades": trades}, f,
                      ensure_ascii=False)
        with open(f"data/backtest_{MODE}_{vname}.md", "w", encoding="utf-8") as f:
            f.write(report(trades, names, int(days), vname, cut))
        periods = [("tümü", trades)]
        if cut:
            periods += [("yeni dönem", [t for t in trades if t["ts"] < cut]),
                        ("eski dönem", [t for t in trades if t["ts"] >= cut])]
        for plab, L in periods:
            s_ = stat(L)
            if s_:
                pf = "-" if s_["pf"] is None else f"{s_['pf']:.2f}"
                summary.append(f"| {vname} | {plab} | {s_['n']} | %{s_['win']:.0f} | {s_['net']:+.1f} | "
                               f"{s_['exp']:+.3f} | {pf} |")
            else:
                summary.append(f"| {vname} | {plab} | 0 | - | - | - | - |")
    if RANDOM_TEST and real_by_variant.get("temel"):
        # Gercek 'temel' islemlerin (stop ATR, TP2 R) dagilimi; zaman/yon rastgele
        pool = [(t["stop_atr"], t["rr2"]) for t in real_by_variant["temel"]]
        elig = sum(max(0, len(sr) - MIN_WARM) for sr in data.values() if len(sr) >= MIN_WARM + 200)
        p = len(pool) / max(1, elig) * 1.6      # bekleme sureleri yuzunden kaybolan islemleri kabaca telafi eder
        summary += ["", "## Kontrol testi: rastgele giriş (aynı çıkış mantığı, aynı komisyon)",
                    "Giriş sinyali yok; zaman rastgele. 'yön' = yazı-tura yön, 'trend' = 16s trend yönünde. "
                    "Gerçek strateji bunların belirgin üstünde değilse giriş sinyalinin katkısı yoktur.", "",
                    "| Test | Dönem | İşlem | Kazanma | Net R | Beklenti | PF |", "|---|---|---|---|---|---|---|"]
        for kind in ("yon", "trend"):
            for seed in (1, 2, 3):
                rng = random.Random(seed)
                rt = []
                for n, series in data.items():
                    if len(series) < MIN_WARM + 200:
                        continue
                    rt += run_coin_random(n, series, series[0]["ts"] + MIN_WARM * BASE, CFG, kind, p, pool, rng)
                s_ = stat(rt)
                if s_:
                    pf = "-" if s_["pf"] is None else f"{s_['pf']:.2f}"
                    summary.append(f"| rastgele-{kind} (seed {seed}) | tümü | {s_['n']} | %{s_['win']:.0f} | "
                                   f"{s_['net']:+.1f} | {s_['exp']:+.3f} | {pf} |")
        print(f"rastgele test {time.time() - t0:.0f}s", flush=True)
    with open(f"data/backtest_{MODE}_ozet.md", "w", encoding="utf-8") as f:
        f.write("\n".join(summary) + "\n")
    print("\n".join(summary))
    print(f"bitti {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
