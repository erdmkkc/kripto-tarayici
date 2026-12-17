"""Trend takibi testi (vadeli, long-only) - TEK KURAL, varyant yok.

Kural (test oncesi sabitlendi, sonuca bakip degistirilmeyecek):
  GIRIS : bir mumun kapanisi, onceki 50 mumun en yuksek kapanisini gecerse -> sonraki mum acilisinda LONG
  CIKIS : bir mumun kapanisi, onceki 20 mumun en dusuk dibinin altina inerse -> sonraki mum acilisinda kapat
  Ayni anda en fazla MAX_POS pozisyon; her biri hesap buyuklugunun (L / MAX_POS) kadari (L = toplam kaldirac)
Maliyetler: islem basina komisyon+kayma (BT_FEE, % / taraf), long icin funding (BT_FUND, % / gun).
Likidasyon: mum dibinde hesap, bakim marjinin altina inerse hesap sifirlanir (muhafazakar).
Kontrol: ayni cikis kurali ve ayni boyutla, giris gunleri RASTGELE; ve BTC al-tut.

Kullanim (Actions > Trend Backtest > Run workflow) ya da yerelde:
    BT_COINS=20 BT_DAYS=1500 python trend_backtest.py
Cikti: data/trend_backtest.md ve data/trend_backtest.json
"""
import json
import os
import random
import time
from concurrent.futures import ThreadPoolExecutor

import scan

N_COINS = int(os.environ.get("BT_COINS", "20"))
DAYS = int(os.environ.get("BT_DAYS", "1500"))
BAR = os.environ.get("BT_BAR", "1D")                 # "1D" ya da "6H"
BARS_PER_DAY = {"1D": 1, "6H": 4}[BAR]
CAPITAL = float(os.environ.get("BT_CAPITAL", "400"))
MAX_POS = int(os.environ.get("BT_MAXPOS", "4"))
FEE = float(os.environ.get("BT_FEE", "0.08")) / 100          # taraf basina (komisyon+kayma)
FUND_DAY = float(os.environ.get("BT_FUND", "0.03")) / 100    # long icin gunluk funding maliyeti (varsayim)
ENTRY_N = 50 * BARS_PER_DAY
EXIT_N = 20 * BARS_PER_DAY
MAINT = 0.005                                                # bakim marji (notional orani, kaba)
LEVERAGES = (1, 2, 3, 5)
SEEDS = (1, 2, 3, 4, 5)


# ------------------------------------------------------------------ veri
def history(inst, bars):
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
            out.append({"ts": int(r[0]), "o": float(r[1]), "h": float(r[2]), "l": float(r[3]), "c": float(r[4])})
        after = int(rows[-1][0])
        time.sleep(0.12)
    out.sort(key=lambda c: c["ts"])
    return out[-bars:]


# ------------------------------------------------------------------ sinyaller
def signals(cs):
    """Her mum icin (giris_sinyali, cikis_sinyali); mum kapanisinda bilinir."""
    n = len(cs)
    ent, ext = [False] * n, [False] * n
    for i in range(ENTRY_N, n):
        if cs[i]["c"] > max(c["c"] for c in cs[i - ENTRY_N:i]):
            ent[i] = True
    for i in range(EXIT_N, n):
        if cs[i]["c"] < min(c["l"] for c in cs[i - EXIT_N:i]):
            ext[i] = True
    return ent, ext


# ------------------------------------------------------------------ simulator
def simulate(data, sig, lev, fund_day=FUND_DAY, rand=None):
    """data: {coin: mumlar}; sig: {coin: (ent, ext)}; rand: (rng, p) verilirse giris rastgele olur.
    Dondurur: (egri listesi [(ts, esit_kapanis, esit_dip)], islemler, likidasyon_oldu_mu)"""
    names = list(data)
    idx = {n: {c["ts"]: i for i, c in enumerate(data[n])} for n in names}
    all_ts = sorted({c["ts"] for n in names for c in data[n]})
    fund_bar = fund_day / BARS_PER_DAY
    cash, pos, trades, curve = CAPITAL, {}, [], []
    pend_exit, pend_entry = set(), []
    last_close = {}
    dead = False
    for ts in all_ts:
        if dead:
            curve.append((ts, 0.0, 0.0))
            continue
        # 1) acilista bekleyen emirler
        for n in list(pend_exit):
            i = idx[n].get(ts)
            if n in pos and i is not None:
                p = pos.pop(n)
                px = data[n][i]["o"]
                pnl = p["qty"] * (px - p["entry"])
                cash += pnl - FEE * p["qty"] * px
                trades.append({"coin": n, "in": p["ts"], "out": ts, "ret_pct": (px / p["entry"] - 1) * 100,
                               "pnl": pnl - FEE * p["qty"] * px - p["fee_in"]})
        pend_exit = {n for n in pend_exit if n in pos}
        eq_open = cash + sum(p["qty"] * (data[n][idx[n][ts]]["o"] - p["entry"]) if ts in idx[n] else
                             p["qty"] * (last_close.get(n, p["entry"]) - p["entry"]) for n, p in pos.items())
        for n in pend_entry:
            i = idx[n].get(ts)
            if n in pos or i is None or len(pos) >= MAX_POS or eq_open <= 0:
                continue
            px = data[n][i]["o"]
            notional = eq_open * lev / MAX_POS
            qty = notional / px
            fee_in = FEE * notional
            cash -= fee_in
            pos[n] = {"qty": qty, "entry": px, "ts": ts, "fee_in": fee_in}
        pend_entry = []
        # 2) mum icinde: dip kontrolu (likidasyon) ve funding
        worst = cash
        mark = cash
        for n, p in pos.items():
            i = idx[n].get(ts)
            if i is None:
                c = last_close.get(n, p["entry"])
                lo = c
            else:
                c, lo = data[n][i]["c"], data[n][i]["l"]
                last_close[n] = c
            worst += p["qty"] * (lo - p["entry"])
            mark += p["qty"] * (c - p["entry"])
        notional_now = sum(p["qty"] * last_close.get(n, p["entry"]) for n, p in pos.items())
        if pos and worst <= MAINT * notional_now:
            cash, pos, dead = 0.0, {}, True
            curve.append((ts, 0.0, 0.0))
            continue
        fund = fund_bar * notional_now
        cash -= fund
        mark -= fund
        worst -= fund
        curve.append((ts, mark, worst))
        for n in names:
            i = idx[n].get(ts)
            if i is not None:
                last_close[n] = data[n][i]["c"]
        # 3) kapanista sinyaller -> sonraki acilis
        for n in list(pos):
            i = idx[n].get(ts)
            if i is not None and sig[n][1][i]:
                pend_exit.add(n)
        for n in names:
            i = idx[n].get(ts)
            if i is None or n in pos:
                continue
            if rand is not None:
                if i >= ENTRY_N and rand[0].random() < rand[1]:
                    pend_entry.append(n)
            elif sig[n][0][i]:
                pend_entry.append(n)
    # acik pozisyonlari son kapanista say
    for n, p in pos.items():
        c = last_close.get(n, p["entry"])
        trades.append({"coin": n, "in": p["ts"], "out": all_ts[-1], "ret_pct": (c / p["entry"] - 1) * 100,
                       "pnl": p["qty"] * (c - p["entry"]) - p["fee_in"], "open": True})
    return curve, trades, dead


# ------------------------------------------------------------------ metrikler
def metrics(curve, lo=0, hi=None):
    seg = curve[lo:hi]
    if len(seg) < 2:
        return None
    e0 = seg[0][1] if seg[0][1] > 0 else CAPITAL
    peak, mdd = e0, 0.0
    for _, c, w in seg:
        peak = max(peak, c)
        mdd = max(mdd, (peak - w) / peak if peak > 0 else 0)
    ret = seg[-1][1] / e0 - 1
    yrs = (seg[-1][0] - seg[0][0]) / (365.25 * 86400_000)
    cagr = ((seg[-1][1] / e0) ** (1 / yrs) - 1) if yrs > 0 and seg[-1][1] > 0 else (-1.0 if seg[-1][1] <= 0 else 0)
    return {"ret": ret * 100, "cagr": cagr * 100, "mdd": mdd * 100, "end": seg[-1][1],
            "calmar": (cagr * 100 / (mdd * 100)) if mdd > 0 else None}


def yearly(curve):
    out, byyear = {}, {}
    for ts, c, w in curve:
        y = time.gmtime(ts / 1000).tm_year
        byyear.setdefault(y, []).append(c)
    prev = curve[0][1]
    for y in sorted(byyear):
        end = byyear[y][-1]
        out[y] = (end / prev - 1) * 100 if prev > 0 else 0.0
        prev = end
    return out


def bh_curve(series, start_ts):
    cs = [c for c in series if c["ts"] >= start_ts]
    k = CAPITAL / cs[0]["o"]
    return [(c["ts"], k * c["c"], k * c["l"]) for c in cs]


def f(m, key, fmt="{:+.0f}%"):
    return "-" if not m or m[key] is None else fmt.format(m[key])


# ------------------------------------------------------------------ ana akis
def main():
    t0 = time.time()
    tick = scan.fetch_okx_tickers()
    cats = scan.safe(scan.fetch_okx_categories, default={}) or {}
    stable = {"USDC", "USDT", "DAI", "TUSD", "FDUSD", "USDE", "PYUSD", "USDG"}
    names = [n for n in tick if n not in scan.EXCLUDE and n not in stable and not scan.is_non_crypto(n, cats)]
    names.sort(key=lambda n: tick[n]["vol"], reverse=True)
    names = names[:N_COINS]
    if "BTC" not in names:
        names.insert(0, "BTC")
    bars = DAYS * BARS_PER_DAY + 10

    def dl(n):
        try:
            return n, history(tick[n]["inst"], bars)
        except Exception as e:
            print(f"{n} indirilemedi: {e}")
            return n, []
    with ThreadPoolExecutor(4) as ex:
        data = {n: s for n, s in ex.map(dl, names) if len(s) > ENTRY_N + 30}
    print(f"indirme {time.time() - t0:.0f}s, {len(data)} coin", flush=True)
    run(data, names)
    print(f"bitti {time.time() - t0:.0f}s")


def run(data, names=None):
    sig = {n: signals(s) for n, s in data.items()}
    n_ent = sum(sum(s[0]) for s in sig.values())
    elig = sum(max(0, len(s) - ENTRY_N) for s in data.values())
    p_rand = n_ent / max(1, elig)        # gercek sinyal sikligi; rastgele kontrol ayni sikliktan giris yapar
    warm_ts = data["BTC"][ENTRY_N]["ts"]    # sinyal ısınması bitince; al-tut ile adil kıyas için egriler buradan baslar
    trim = lambda cv: [x for x in cv if x[0] >= warm_ts]
    res, rows = {}, []
    for lev in LEVERAGES:
        curve, trades, dead = simulate(data, sig, lev)
        res[lev] = (trim(curve), trades, dead)
    curve2x_f, _, dead_f = simulate(data, sig, 2, fund_day=FUND_DAY * 2)
    curve2x_f = trim(curve2x_f)
    rnd = {}
    for lev in (1, 2):
        rnd[lev] = []
        for sd in SEEDS:
            c, tr, dead = simulate(data, sig, lev, rand=(random.Random(sd), p_rand))
            rnd[lev].append((metrics(trim(c)), len(tr), dead))
    # BTC al-tut (calisma baslangicindan)
    start_ts = res[1][0][0][0]
    btc = bh_curve(data["BTC"], start_ts)
    mb = metrics(btc)
    mid = len(res[1][0]) // 2
    L = []
    L.append(f"# Trend takibi testi (vadeli, long-only) — {len(data)} coin, ~{int((res[1][0][-1][0] - start_ts) / 86400_000)} gün, mum: {BAR}")
    L += ["", f"Başlangıç sermayesi {CAPITAL:.0f}$, en fazla {MAX_POS} pozisyon. Her pozisyon = hesap × kaldıraç / {MAX_POS}.",
          f"Maliyet: taraf başına %{FEE * 100:.2f} (komisyon+kayma), funding VARSAYIMI günlük %{FUND_DAY * 100:.3f} (long). "
          "Gerçek funding dönemden döneme değişir (boğada yüksek).",
          f"Kural: kapanış önceki {ENTRY_N} mumun en yüksek kapanışını geçerse al; önceki {EXIT_N} mumun dibinin altına inerse sat. Varyant yok.",
          "Not: evren bugünün hacimli coinleri (hayatta kalma yanlılığı var). Bakım marjı kaba (%0.5); likidasyon olursa hesap sıfırlanır.", ""]
    L += ["## Kaldıraç karşılaştırması (tüm dönem)",
          "| Senaryo | Getiri | Yıllık | En kötü düşüş | Sonda ($) | İşlem | Likidasyon |", "|---|---|---|---|---|---|---|"]
    for lev in LEVERAGES:
        curve, tr, dead = res[lev]
        m = metrics(curve)
        L.append(f"| {lev}x | {f(m, 'ret')} | {f(m, 'cagr', '{:+.0f}%')} | -{m['mdd']:.0f}% | {m['end']:.0f} | {len(tr)} | {'EVET' if dead else 'hayır'} |")
    m = metrics(curve2x_f)
    L.append(f"| 2x, funding 2 kat | {f(m, 'ret')} | {f(m, 'cagr')} | -{m['mdd']:.0f}% | {m['end']:.0f} | - | {'EVET' if dead_f else 'hayır'} |")
    L.append(f"| BTC al-tut (1x) | {f(mb, 'ret')} | {f(mb, 'cagr')} | -{mb['mdd']:.0f}% | {mb['end']:.0f} | - | - |")
    L += ["", "## Dönem tutarlılığı (ilk yarı / son yarı)", "| Senaryo | İlk yarı getiri | İlk yarı düşüş | Son yarı getiri | Son yarı düşüş |", "|---|---|---|---|---|"]
    for lev in LEVERAGES:
        curve = res[lev][0]
        a, b = metrics(curve, 0, mid), metrics(curve, mid, None)
        L.append(f"| {lev}x | {f(a, 'ret')} | -{a['mdd']:.0f}% | {f(b, 'ret')} | -{b['mdd']:.0f}% |")
    btcmid = len(btc) // 2
    a, b = metrics(btc, 0, btcmid), metrics(btc, btcmid, None)
    L.append(f"| BTC al-tut | {f(a, 'ret')} | -{a['mdd']:.0f}% | {f(b, 'ret')} | -{b['mdd']:.0f}% |")
    ys = {lev: yearly(res[lev][0]) for lev in LEVERAGES}
    yb = yearly(btc)
    years = sorted(set(yb) | set(ys[1]))
    L += ["", "## Yıllık getiri", "| Yıl | " + " | ".join(f"{lv}x" for lv in LEVERAGES) + " | BTC al-tut |", "|---|" + "---|" * (len(LEVERAGES) + 1)]
    for y in years:
        L.append(f"| {y} | " + " | ".join(f"{ys[lv].get(y, 0):+.0f}%" for lv in LEVERAGES) + f" | {yb.get(y, 0):+.0f}% |")
    L += ["", "## Kontrol: rastgele giriş (aynı çıkış kuralı, aynı boyut, aynı giriş sıklığı)",
          "| Kaldıraç | Seed | Getiri | En kötü düşüş | İşlem | Likidasyon |", "|---|---|---|---|---|---|"]
    for lev in (1, 2):
        for sd, (m_, n_, d_) in zip(SEEDS, rnd[lev]):
            L.append(f"| {lev}x | {sd} | {f(m_, 'ret')} | -{m_['mdd']:.0f}% | {n_} | {'EVET' if d_ else 'hayır'} |")
    trades2 = res[2][1]
    if trades2:
        w = [t for t in trades2 if t["pnl"] > 0]
        L += ["", "## İşlem istatistiği (2x)",
              f"{len(trades2)} işlem, kazanma %{100 * len(w) / len(trades2):.0f}, "
              f"ortalama işlem getirisi (fiyat) %{sum(t['ret_pct'] for t in trades2) / len(trades2):+.1f}. "
              "Trend takibinde düşük kazanma oranı normaldir; kazançlar birkaç büyük harekette toplanır."]
    L += ["", "## Kabul kuralı (test öncesi yazıldı)",
          "2x senaryoda: (1) her iki yarıda pozitif getiri, (2) en kötü düşüş %40'ın altında, (3) likidasyon yok, "
          "(4) rastgele girişin tüm seed'lerinin belirgin üstünde, (5) getiri/düşüş oranı BTC al-tut'tan iyi."]
    os.makedirs("data", exist_ok=True)
    with open("data/trend_backtest.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    with open("data/trend_backtest.json", "w", encoding="utf-8") as fh:
        json.dump({"coins": list(data), "trades_2x": res[2][1]}, fh, ensure_ascii=False)
    print("\n".join(L))


if __name__ == "__main__":
    main()
