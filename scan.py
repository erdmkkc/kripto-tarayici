#!/usr/bin/env python3
"""
Kripto Tarayici v2 - SADECE BILDIRIM + KAGIT UZERINDE (paper) TAKIP.
Borsa hesabina baglanmaz, islem ACMAZ. Bagimsiz calisir (GitHub Actions, ucretsiz).

Ajanlar:  teknik | turev (funding/OI) | rejim (BTC) | seytani kusku | risk yoneticisi
Olcum:    her sinyal data/state.json'a yazilir, sonuclari (stop/hedef) otomatik islenir.
Veri:     OKX (mum + OI), Bitget ve Hyperliquid (funding, hacim, capraz teyit).
"""
import csv
import email.utils
import json
import os
import re
import statistics
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

# ================================ AYARLAR ====================================
BALANCE = float(os.environ.get("BALANCE_USDT", "1000"))  # sanal/gercek bakiye (boyut hesabi icin)
LEVERAGE = 10                  # TAVAN kaldirac
MAX_MARGIN_PCT = 10.0          # tek islemde marjin tavani (bakiyenin %'si)
RISK_PCT = 1.0                 # tek islemde stop olursa kaybedilecek bakiye %'si
MAX_OPEN = 3                   # ayni anda en fazla acik (canli) sinyal
MAX_NEW_PER_RUN = 2
DAILY_LOSS_LIMIT_R = -3.0      # bugun toplam <= bu ise yeni sinyal yok

TOP_N = 60                     # taranacak coin sayisi
MIN_VOL_USDT = 30_000_000      # borsalar toplami 24s hacim alt siniri
MAX_ATR_PCT_1H = 3.0           # asiri oynak filtresi
VOL_SPIKE_MIN = 1.8            # son saat hacmi / onceki 24s ortalamasi
MIN_SCORE = 4.5                # canli sinyal esigi
SHADOW_MIN_SCORE = 3.0         # "golge" (sadece olcum) sinyal esigi
MAX_SHADOW_PER_RUN = 3
COOLDOWN_H = 6                 # ayni coin icin yeni sinyal bekleme suresi

STOP_ATR = 1.5                 # stop mesafesi = 1.5 x ATR(1s)
TARGET_R = 2.0                 # hedef = 2R
EXPIRY_H = 24                  # sinyal bu surede sonuclanmazsa kapatilir
FEE_ROUNDTRIP_PCT = 0.12       # komisyon + kayma tahmini (giris+cikis), notional %'si

DAILY_REPORT_HOUR_TR = 9
EXCLUDE = {"USDC", "DAI", "TUSD", "FDUSD", "USDE", "USDG"}
BULLETIN = os.environ.get("BULLETIN", "1") == "1"   # 1: her saat detayli bulten
GEMINI_KEY = os.environ.get("GEMINI_API_KEY") or None   # opsiyonel, ucretsiz: bas analist yorumu
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
NEWS_FEEDS = [("CoinDesk", "https://www.coindesk.com/arc/outboundfeeds/rss/"),
              ("Cointelegraph", "https://cointelegraph.com/rss"),
              ("Decrypt", "https://decrypt.co/feed"),
              ("Bitcoin Magazine", "https://bitcoinmagazine.com/.rss/full/")]
NEWS_MAX_AGE_H = 12
EVENT_BLOCK_BEFORE_MIN = 90    # yuksek etkili ABD verisinden once/sonra yeni CANLI sinyal yok
EVENT_BLOCK_AFTER_MIN = 30
MAX_FEE_R = 0.25               # komisyon, 1R'nin %25'inden fazlaysa stop cok dar: veto
STATE_PATH = os.environ.get("STATE_PATH", "data/state.json")
# =============================================================================

TR_TZ = timezone(timedelta(hours=3))
UA = {"User-Agent": "Mozilla/5.0"}


# ------------------------------- HTTP ----------------------------------------
def _fetch(url, data=None, headers=None, retries=3):
    for i in range(retries):
        try:
            h = dict(UA)
            if headers:
                h.update(headers)
            req = urllib.request.Request(url, data=data, headers=h)
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode())
        except Exception:
            if i == retries - 1:
                raise
            time.sleep(2 * (i + 1))


def okx(path, params=None):
    url = "https://www.okx.com" + path + ("?" + urllib.parse.urlencode(params) if params else "")
    d = _fetch(url)
    if d.get("code") != "0":
        raise RuntimeError(f"OKX {d.get('code')}: {d.get('msg')}")
    return d["data"]


def fetch_okx_tickers():
    out = {}
    for t in okx("/api/v5/market/tickers", {"instType": "SWAP"}):
        inst = t["instId"]
        if not inst.endswith("-USDT-SWAP"):
            continue
        name = inst.split("-")[0]
        last = float(t["last"])
        op = float(t["open24h"]) if t["open24h"] else 0
        out[name] = {"inst": inst, "last": last, "vol": float(t["volCcy24h"]) * last,
                     "chg24": (last / op - 1) * 100 if op else 0}
    return out


def fetch_okx_oi():
    out = {}
    for r in okx("/api/v5/public/open-interest", {"instType": "SWAP"}):
        if r["instId"].endswith("-USDT-SWAP") and r.get("oiUsd"):
            out[r["instId"].split("-")[0]] = float(r["oiUsd"])
    return out


def fetch_bitget():
    d = _fetch("https://api.bitget.com/api/v2/mix/market/tickers?productType=USDT-FUTURES")
    out = {}
    for t in d.get("data", []):
        sym = t["symbol"]
        if not sym.endswith("USDT"):
            continue
        try:
            out[sym[:-4]] = {"vol": float(t["usdtVolume"]), "chg24": float(t["change24h"]) * 100,
                             "funding": float(t["fundingRate"]) * 100 if t.get("fundingRate") else None}
        except (KeyError, ValueError):
            continue
    return out


def fetch_hyperliquid():
    d = _fetch("https://api.hyperliquid.xyz/info", data=json.dumps({"type": "metaAndAssetCtxs"}).encode(),
               headers={"Content-Type": "application/json"})
    out = {}
    for u, c in zip(d[0]["universe"], d[1]):
        try:
            mark, prev = float(c["markPx"]), float(c["prevDayPx"])
            out[u["name"]] = {"vol": float(c["dayNtlVlm"]), "chg24": (mark / prev - 1) * 100 if prev else 0,
                              "funding": float(c["funding"]) * 8 * 100}   # saatlik -> 8s esdegeri, %
        except (KeyError, ValueError):
            continue
    return out


def get_candles(inst, bar="1H", limit=100):
    rows = okx("/api/v5/market/candles", {"instId": inst, "bar": bar, "limit": str(limit)})
    out = []
    for r in reversed(rows):
        if r[8] != "1":
            continue
        close = float(r[4])
        qv = float(r[7]) if len(r) > 7 and r[7] else float(r[6]) * close
        out.append({"ts": int(r[0]), "o": float(r[1]), "h": float(r[2]), "l": float(r[3]), "c": close, "qv": qv})
    return out


# ----------------------------- GOSTERGELER -----------------------------------
def ema(vals, n):
    k, e, out = 2 / (n + 1), vals[0], [vals[0]]
    for v in vals[1:]:
        e = v * k + e * (1 - k)
        out.append(e)
    return out


def rsi(closes, n=14):
    if len(closes) < n + 1:
        return None
    g = [max(closes[i] - closes[i - 1], 0) for i in range(1, len(closes))]
    l = [max(closes[i - 1] - closes[i], 0) for i in range(1, len(closes))]
    ag, al = sum(g[:n]) / n, sum(l[:n]) / n
    for i in range(n, len(g)):
        ag, al = (ag * (n - 1) + g[i]) / n, (al * (n - 1) + l[i]) / n
    return 100.0 if al == 0 else 100 - 100 / (1 + ag / al)


def atr_abs(cs, n=14):
    trs = [max(cs[i]["h"] - cs[i]["l"], abs(cs[i]["h"] - cs[i - 1]["c"]), abs(cs[i]["l"] - cs[i - 1]["c"]))
           for i in range(1, len(cs))]
    return sum(trs[-n:]) / n if len(trs) >= n else None


def fmt_price(p):
    return f"{p:,.0f}" if p >= 1000 else f"{p:,.2f}" if p >= 1 else f"{p:.5f}" if p >= 0.01 else f"{p:.7f}"


# ------------------------- HABER / TAKVIM / DUYGU ----------------------------
def fetch_text(url, retries=2):
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read()
        except Exception:
            if i == retries - 1:
                raise
            time.sleep(2)


BULL = ["surge", "soar", "rally", "jump", "gain", "record high", "all-time high", "ath ", "approv", "inflow",
        "adopt", "partnership", "bullish", "breakout", "rebound", "recover", "accumulat", "upgrade",
        "launch", "listing", "rate cut", "dovish", "boost", "rise", "climb", "buy"]
BEAR = ["plunge", "crash", "drop", "fall", "slump", "sell-off", "selloff", "dump", "hack", "exploit", "stolen",
        "breach", "lawsuit", "sues", "ban ", "crackdown", "reject", "delist", "outflow", "bearish",
        "liquidat", "rate hike", "hawkish", "tariff", "fraud", "investigat", "bankrupt", "insolven",
        "warn", "fear", "decline", "tumble", "sink", "loses", "lose "]
TAGS = {"güvenlik": ["hack", "exploit", "stolen", "breach", "drain"],
        "regülasyon": [" sec ", "lawsuit", "sues", "ban ", "crackdown", "regulat", "court", "cftc"],
        "ETF": ["etf"],
        "makro": ["fed ", "fomc", "rate cut", "rate hike", "cpi", "inflation", "tariff", "powell", "treasury", "jobs"],
        "listeleme": ["listing", "delist", "lists "],
        "token kilidi": ["unlock"]}
ALIASES = {"BTC": ["bitcoin"], "ETH": ["ethereum"], "SOL": ["solana"], "XRP": ["ripple"],
           "BNB": ["bnb chain", "binance coin"], "DOGE": ["dogecoin"], "ADA": ["cardano"],
           "AVAX": ["avalanche"], "LINK": ["chainlink"], "DOT": ["polkadot"], "LTC": ["litecoin"],
           "TRX": ["tron "], "TON": ["toncoin"], "NEAR": ["near protocol"], "SUI": ["sui network"],
           "HYPE": ["hyperliquid"], "PEPE": ["pepe coin"]}
TR_DAYS = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]


def score_headline(title):
    t = " " + title.lower() + " "
    s = sum(1 for w in BULL if w in t) - sum(1 for w in BEAR if w in t)
    tags = [k for k, ws in TAGS.items() if any(w in t for w in ws)]
    return max(-2, min(2, s)), tags


def coins_in(title, names):
    low, out = title.lower(), set()
    for n in names:
        if n in ALIASES and any(a in low for a in ALIASES[n]):
            out.add(n)
        elif len(n) >= 3 and re.search(r"(?<![A-Za-z0-9])" + re.escape(n) + r"(?![A-Za-z0-9])", title):
            out.add(n)
    return out


def fetch_news(now_ms, names):
    items, seen, ok = [], set(), []
    for src, url in NEWS_FEEDS:
        try:
            root = ET.fromstring(fetch_text(url))
        except Exception as e:
            print(f"haber kaynagi alinamadi ({src}): {e}")
            continue
        ok.append(src)
        for it in root.iter("item"):
            title = (it.findtext("title") or "").strip()
            try:
                ts = int(email.utils.parsedate_to_datetime(it.findtext("pubDate")).timestamp() * 1000)
            except Exception:
                continue
            if not title or now_ms - ts > NEWS_MAX_AGE_H * 3600_000 or ts > now_ms + 3600_000:
                continue
            key = re.sub(r"\W+", "", title.lower())[:60]
            if key in seen:
                continue
            seen.add(key)
            sent, tags = score_headline(title)
            items.append({"src": src, "title": title, "ts": ts, "sent": sent, "tags": tags,
                          "coins": sorted(coins_in(title, names))})
    items.sort(key=lambda x: x["ts"], reverse=True)
    return items, ok


def fetch_events(now_ms):
    out = []
    for name in ("thisweek", "nextweek"):
        try:
            d = _fetch(f"https://nfs.faireconomy.media/ff_calendar_{name}.json", retries=2)
        except Exception as e:
            print(f"takvim ({name}) alinamadi: {e}")
            continue
        for e in d:
            if e.get("country") != "USD" or e.get("impact") != "High":
                continue
            try:
                ts = int(datetime.fromisoformat(e["date"]).timestamp() * 1000)
            except Exception:
                continue
            if -6 * 3600_000 <= ts - now_ms <= 72 * 3600_000:
                out.append({"title": e.get("title", "?"), "ts": ts, "forecast": e.get("forecast") or "-",
                            "previous": e.get("previous") or "-"})
    out.sort(key=lambda x: x["ts"])
    return out


def fetch_fng():
    d = _fetch("https://api.alternative.me/fng/?limit=1", retries=2)["data"][0]
    return int(d["value"]), d["value_classification"]


def safe(fn, *a, default=None):
    try:
        return fn(*a)
    except Exception as e:
        print(f"{fn.__name__} basarisiz: {e}")
        return default


def ago(ms, now_ms):
    m = max(0, (now_ms - ms) // 60000)
    return f"{m} dk önce" if m < 60 else f"{m // 60} sa önce"


def tr_time(ms, fmt="%d.%m %H:%M"):
    return datetime.fromtimestamp(ms / 1000, TR_TZ).strftime(fmt)


def llm_note(prompt):
    if not GEMINI_KEY:
        return None
    try:
        url = (f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}"
               f":generateContent?key={GEMINI_KEY}")
        d = _fetch(url, data=json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode(),
                   headers={"Content-Type": "application/json"}, retries=2)
        return d["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception as e:
        print(f"Gemini basarisiz: {e}")
        return None


# ------------------------------- AJANLAR -------------------------------------
def agent_technical(c1, c4):
    """Yon + guc. Hacim patlamasi/kirilim kapisi yoksa None."""
    if len(c1) < 55 or len(c4) < 55:
        return None
    cl = [c["c"] for c in c1]
    cl4 = [c["c"] for c in c4]
    last, prev = c1[-1], c1[-25:-1]
    avg_qv = sum(c["qv"] for c in prev) / len(prev)
    vr = last["qv"] / avg_qv if avg_qv > 0 else 0
    hi, lo = max(c["h"] for c in prev), min(c["l"] for c in prev)
    brk = "up" if last["c"] > hi else "down" if last["c"] < lo else None
    if vr < VOL_SPIKE_MIN and not brk:
        return None
    e20, e50 = ema(cl, 20)[-1], ema(cl, 50)[-1]
    f20, f50 = ema(cl4, 20)[-1], ema(cl4, 50)[-1]
    chg1 = (cl[-1] / cl[-2] - 1) * 100
    chg4 = (cl[-1] / cl[-5] - 1) * 100
    L = S = 0.0
    notes = []
    if e20 > e50 and cl[-1] > e20:
        L += 1; notes.append("1s trend yukarı")
    elif e20 < e50 and cl[-1] < e20:
        S += 1; notes.append("1s trend aşağı")
    if f20 > f50:
        L += 1.5; notes.append("4s trend yukarı")
    else:
        S += 1.5; notes.append("4s trend aşağı")
    if brk == "up" and vr >= 1.5:
        L += 2; notes.append(f"24s zirve kırılımı (hacim {vr:.1f}x)")
    elif brk == "down" and vr >= 1.5:
        S += 2; notes.append(f"24s dip kırılımı (hacim {vr:.1f}x)")
    elif vr >= VOL_SPIKE_MIN:
        notes.append(f"hacim {vr:.1f}x ortalama")
    if chg1 > 0:
        L += min(abs(chg1), 3) * 0.5
    else:
        S += min(abs(chg1), 3) * 0.5
    direction = "LONG" if L > S else "SHORT"
    a = atr_abs(c1)
    if not a:
        return None
    return {"dir": direction, "strength": abs(L - S), "vr": vr, "chg1": chg1, "chg4": chg4,
            "rsi": rsi(cl), "atr": a, "atr_pct": a / cl[-1] * 100, "price": cl[-1],
            "brk": brk, "notes": notes, "ts": last["ts"]}


def agent_derivatives(tech, funding, oi_chg):
    s, notes = 0.0, []
    d = tech["dir"]
    if oi_chg is not None and oi_chg > 2:
        if (d == "LONG" and tech["chg4"] > 0) or (d == "SHORT" and tech["chg4"] < 0):
            s += 1.0; notes.append(f"açık pozisyon (OI) +{oi_chg:.1f}%: harekete yeni para giriyor")
    if funding is not None:
        if (d == "LONG" and funding <= 0.01) or (d == "SHORT" and funding >= 0.0):
            s += 0.5; notes.append(f"funding {funding:+.3f}%: işlem kalabalık değil")
        else:
            notes.append(f"funding {funding:+.3f}%")
    if not notes:
        notes.append("türev verisi nötr/yetersiz")
    return s, notes


def agent_regime(tech, btc):
    if not btc:
        return 0.0, 1.0, ["BTC verisi yok"]
    s, mult, notes = 0.0, 1.0, []
    if (tech["dir"] == "LONG") == btc["up"]:
        s += 0.5; notes.append("BTC 4s trendiyle uyumlu")
    else:
        s -= 1.0; notes.append("BTC 4s trendine TERS")
    if btc["atr_pct"] > 1.5:
        mult = 0.5; notes.append(f"BTC oynak (ATR %{btc['atr_pct']:.1f}): boyut yarıya indi")
    return s, mult, notes


def agent_news(direction, name, items):
    """(puan -1.5..1.5, notlar, ilgili haberler, ters_guvenlik_bayragi)"""
    sign = 1 if direction == "LONG" else -1
    rel = [n for n in items if name in n["coins"]]
    mkt = sum(n["sent"] for n in items) / len(items) if items else 0.0
    raw = max(-3, min(3, sum(n["sent"] for n in rel)))
    score = max(-1.5, min(1.5, 0.5 * sign * raw + 0.25 * sign * mkt))
    notes = []
    if rel:
        notes.append(f"{len(rel)} haber, net duygu {raw:+d} → {'destekliyor' if sign * raw > 0 else 'ters' if sign * raw < 0 else 'nötr'}")
    else:
        notes.append("bu coine özel haber yok")
    if abs(mkt) >= 0.3:
        notes.append(f"genel haber akışı {'olumlu' if mkt > 0 else 'olumsuz'} ({mkt:+.1f})")
    flag = direction == "LONG" and any("güvenlik" in n["tags"] and n["sent"] < 0 for n in rel)
    if flag:
        notes.append("⚠️ güvenlik olayı haberi var")
    return score, notes, rel, flag


def agent_devil(tech, funding, oi_chg, n_listed, n_confirm, vol_total, news_flag):
    p, obj = 0.0, []
    d, r = tech["dir"], tech["rsi"]
    if r is not None and ((d == "LONG" and r > 75) or (d == "SHORT" and r < 25)):
        p += 1.5; obj.append(f"RSI {r:.0f}: hareket aşırı uzamış olabilir")
    move_atr = abs(tech["chg4"]) / tech["atr_pct"] if tech["atr_pct"] else 0
    if move_atr > 3.5:
        p += 1.5; obj.append(f"4s hareket {move_atr:.1f} ATR: geç kalınmış olabilir")
    if funding is not None and ((d == "LONG" and funding > 0.05) or (d == "SHORT" and funding < -0.05)):
        p += 1.5; obj.append(f"funding {funding:+.3f}%: kalabalık taraf, ani ters hareket (squeeze) riski")
    if oi_chg is not None and oi_chg < -3 and tech["brk"]:
        p += 1.0; obj.append(f"OI {oi_chg:.1f}%: kırılım yeni pozisyonla desteklenmiyor")
    if n_listed >= 2 and n_confirm == 0:
        p += 1.5; obj.append("diğer borsalar aynı yönde değil")
    elif n_listed < 2:
        p += 0.5; obj.append("tek borsada doğrulanabildi")
    if vol_total < 60_000_000:
        p += 0.5; obj.append("likidite düşük")
    if news_flag:
        p += 3.0; obj.append("güvenlik olayı haberi: LONG için veto")
    return p, obj


def agent_risk(tech, risk_mult, devil_pen):
    """Veto + boyutlandirma. Donus: (plan | None, veto_sebebi)."""
    if devil_pen >= 3.0:
        return None, "şeytani kuşku vetosu"
    price, a = tech["price"], tech["atr"]
    stop_d = STOP_ATR * a
    stop = price - stop_d if tech["dir"] == "LONG" else price + stop_d
    target = price + TARGET_R * stop_d if tech["dir"] == "LONG" else price - TARGET_R * stop_d
    stop_pct = stop_d / price
    if stop_pct > 0.5 / LEVERAGE:
        return None, "stop mesafesi kaldıraçla uyumsuz (tasfiyeye yakın)"
    fee_r = FEE_ROUNDTRIP_PCT / (stop_pct * 100)
    if fee_r > MAX_FEE_R:
        return None, f"stop çok dar: komisyon payı R'nin %{fee_r * 100:.0f}'i"
    risk = BALANCE * RISK_PCT / 100 * risk_mult
    notional = risk / stop_pct
    margin = notional / LEVERAGE
    cap = BALANCE * MAX_MARGIN_PCT / 100
    if margin > cap:
        margin, notional = cap, cap * LEVERAGE
        risk = notional * stop_pct
    return {"entry": price, "stop": stop, "target": target, "stop_pct": stop_pct * 100, "atr": a,
            "notional": notional, "margin": margin, "risk": risk, "fee_r": fee_r}, None


# --------------------------- TAKIP / OLCUM -----------------------------------
def r_result(sig, exit_price, reason, now_ms):
    d = 1 if sig["dir"] == "LONG" else -1
    gross = d * (exit_price - sig["entry"]) / abs(sig["entry"] - sig["stop"])
    fee_r = FEE_ROUNDTRIP_PCT / sig["stop_pct"]
    sig.update(status="closed", reason=reason, exit=exit_price, closed_ts=now_ms,
               r_gross=round(gross, 2), r_net=round(gross - fee_r, 2))


def update_open(state, now_ms):
    closed = []
    for sig in state["signals"]:
        if sig["status"] != "open":
            continue
        try:
            cs = get_candles(sig["inst"], "1H", 100)
        except Exception as e:
            print(f"{sig['name']} takip atlandi: {e}")
            continue
        time.sleep(0.12)
        later = [c for c in cs if c["ts"] > sig["bar_ts"]]
        for c in later:
            long = sig["dir"] == "LONG"
            hit_stop = c["l"] <= sig["stop"] if long else c["h"] >= sig["stop"]
            hit_tp = c["h"] >= sig["target"] if long else c["l"] <= sig["target"]
            if hit_stop:      # ayni mumda ikisi de olduysa muhafazakar: stop
                r_result(sig, sig["stop"], "stop", now_ms); break
            if hit_tp:
                r_result(sig, sig["target"], "hedef", now_ms); break
        if sig["status"] == "open" and now_ms - sig["ts"] > EXPIRY_H * 3600_000:
            px = later[-1]["c"] if later else sig["entry"]
            r_result(sig, px, "süre doldu", now_ms)
        if sig["status"] == "closed":
            closed.append(sig)
    return closed


def stats(sigs):
    done = [s for s in sigs if s["status"] == "closed"]
    if not done:
        return None
    wins = [s for s in done if s["r_net"] > 0]
    return {"n": len(done), "win": len(wins) / len(done) * 100,
            "avg_r": sum(s["r_net"] for s in done) / len(done),
            "tot_r": sum(s["r_net"] for s in done)}


def stat_line(label, st):
    if not st:
        return f"{label}: henüz sonuçlanan yok"
    return (f"{label}: {st['n']} işlem, kazanma %{st['win']:.0f}, "
            f"ort. {st['avg_r']:+.2f}R, toplam {st['tot_r']:+.1f}R (komisyon sonrası)")


# ------------------------------- DURUM ---------------------------------------
def load_state():
    try:
        with open(STATE_PATH) as f:
            s = json.load(f)
    except Exception:
        s = {}
    s.setdefault("signals", [])
    s.setdefault("oi", {})
    s.setdefault("last_report", "")
    s.setdefault("last_error_ts", 0)
    s.setdefault("runlog", [])
    return s


def save_state(s):
    os.makedirs(os.path.dirname(STATE_PATH) or ".", exist_ok=True)
    s["signals"] = s["signals"][-600:]
    with open(STATE_PATH, "w") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)
    # insan okunur kayit: GitHub'da tablo olarak acilir
    with open(os.path.join(os.path.dirname(STATE_PATH) or ".", "islemler.csv"), "w",
              newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tarih_TSI", "coin", "yon", "tur", "guven_10", "giris", "stop", "hedef", "marjin_usd",
                    "pozisyon_usd", "durum", "sonuc", "cikis", "R_net"])
        for x in s["signals"]:
            w.writerow([tr_time(x["ts"], "%Y-%m-%d %H:%M"), x["name"], x["dir"],
                        "CANLI" if x["live"] else "golge", x.get("conf", ""),
                        fmt_price(x["entry"]), fmt_price(x["stop"]), fmt_price(x["target"]),
                        round(x["margin"]), round(x["notional"]), x["status"], x.get("reason", ""),
                        fmt_price(x["exit"]) if "exit" in x else "", x.get("r_net", "")])


# ------------------------------- TELEGRAM ------------------------------------
def send_telegram(text):
    token, chat = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        print("[TELEGRAM YOK - ekrana yaziliyor]\n" + text + "\n")
        return
    chunks, cur = [], ""
    for block in text.split("\n\n"):          # 4096 sinirini asmamak icin bloklardan boler
        if len(cur) + len(block) + 2 > 3800 and cur:
            chunks.append(cur); cur = ""
        cur += ("\n\n" if cur else "") + block
    chunks.append(cur)
    for ch in chunks:
        body = urllib.parse.urlencode({"chat_id": chat, "text": ch[:4000]}).encode()
        with urllib.request.urlopen(urllib.request.Request(
                f"https://api.telegram.org/bot{token}/sendMessage", data=body), timeout=20) as r:
            r.read()


def conf_label(c10):
    return "Yüksek" if c10 >= 7 else "Orta" if c10 >= 5.5 else "Düşük-Orta"


def signal_message(sig, c, ctx):
    long = sig["dir"] == "LONG"
    emoji = "🟢" if long else "🔴"
    gain = sig["risk"] * TARGET_R
    chase = sig["entry"] + (0.25 if long else -0.25) * sig["atr"]
    expiry = tr_time(sig["ts"] + EXPIRY_H * 3600_000, "%d.%m %H:%M")
    t = ["━━━━━━━━━━━━━━━",
         f"{emoji} {sig['dir']} — {sig['name']}/USDT",
         f"Güven: {conf_label(sig['conf'])} ({sig['conf']:.1f}/10) • bu bir olasılık değil, modelin iç puanıdır",
         "━━━━━━━━━━━━━━━",
         "📍 İŞLEM PLANI",
         f"Giriş: {fmt_price(sig['entry'])}  (fiyat {fmt_price(chase)} {'üstüne' if long else 'altına'} geçtiyse GİRME)",
         f"Stop-loss: {fmt_price(sig['stop'])}  (%{sig['stop_pct']:.2f} uzakta)",
         f"Take-profit: {fmt_price(sig['target'])}  ({TARGET_R:.0f}R)",
         f"Kaldıraç {LEVERAGE}x • Marjin {sig['margin']:.0f}$ (bakiyenin %{sig['margin'] / BALANCE * 100:.1f}'i) • Pozisyon {sig['notional']:.0f}$",
         f"Stop olursa ≈ -{sig['risk']:.1f}$ • Hedefe giderse ≈ +{gain:.1f}$ (komisyon öncesi)",
         f"Komisyon payı ≈ {sig['fee_r']:.2f}R → net risk/getiri ≈ 1 : {(TARGET_R - sig['fee_r']) / (1 + sig['fee_r']):.1f}",
         "",
         "👥 AJAN GÖRÜŞLERİ",
         "• Teknik: " + "; ".join(c["n_tech"]),
         "• Türev: " + "; ".join(c["n_der"]),
         "• Rejim: " + "; ".join(c["n_reg"]),
         "• Haber: " + "; ".join(c["n_news"]),
         "• Şeytani kuşku: " + ("; ".join(c["n_dev"]) if c["n_dev"] else "ciddi itiraz bulamadı"),
         f"• Risk yöneticisi: onayladı (skor {sig['score']:.1f}, risk bakiyenin %{sig['risk'] / BALANCE * 100:.2f}'i)"]
    if c["rel_news"]:
        t += ["", f"📰 {sig['name']} HABERLERİ"]
        for n in c["rel_news"][:3]:
            em = "🟢" if n["sent"] > 0 else "🔴" if n["sent"] < 0 else "⚪"
            t.append(f"{em} {n['title']} ({n['src']}, {ago(n['ts'], ctx['now_ms'])})")
        sup = sum(n["sent"] for n in c["rel_news"]) * (1 if long else -1)
        t.append("Etki: " + ("işlem yönünü destekliyor" if sup > 0 else
                             "işlem yönüne ters, dikkat" if sup < 0 else "belirgin yön etkisi yok"))
    clean = sig["conf"] >= 7 and c["pen"] < 1.5
    t += ["", "🧑‍💼 BAŞ ANALİST BU İŞLEMDE NE YAPARDI?",
          ("Plan temiz. Kartın boyutuyla, stop'u koyarak girerdim; fazlasını eklemezdim." if clean else
           "Girerdim ama ihtiyatlı: itirazlar var. Boyutu kartın üstüne çıkarmaz, "
           "girişi limit emirle (fiyat geri çekilirse) denerdim; kaçırırsam kovalamazdım.")]
    t += ["", "✅ YAPMAN GEREKENLER (sırayla)",
          f"1) Borsada {sig['name']}USDT sürekli (perpetual) vadeli kontratını aç.",
          f"2) Margin modu: İzole (Isolated). Kaldıraç: {LEVERAGE}x.",
          f"3) Pozisyon değeri: {sig['notional']:.0f}$ (kullanılacak marjin ≈ {sig['margin']:.0f}$).",
          f"4) {sig['dir']} yönünde giriş yap: {fmt_price(sig['entry'])} civarı (limit ya da piyasa).",
          f"5) HEMEN stop-loss emri koy: {fmt_price(sig['stop'])} (mark price ile tetik).",
          f"6) Take-profit emri koy: {fmt_price(sig['target'])} (yalnızca pozisyon azaltma/reduce-only).",
          f"7) Hedef/stop olmazsa {expiry} (TSİ) civarında elle kapat.",
          "8) Stop'u uzaklaştırma, pozisyona ekleme yapma. Sonuç otomatik takip edilir, kapanınca haber veririm.",
          "", "Yatırım tavsiyesi değildir; kâğıt üzerinde test aşamasındadır."]
    return "\n".join(t)


# --------------------------------- BULTEN ------------------------------------
def posture_and_text(X):
    reasons, posture = [], "NORMAL"
    if X["blocked"]:
        posture = "BEKLE"; reasons.append("yüksek etkili ABD verisi çok yakın")
    if X["paused"]:
        posture = "BEKLE"; reasons.append("günlük zarar limiti doldu")
    if posture != "BEKLE":
        if X["btc"] and X["btc"]["atr_pct"] > 1.5:
            posture = "TEMKİNLİ"; reasons.append("BTC oynaklığı yüksek")
        if X["fng"] and (X["fng"][0] <= 20 or X["fng"][0] >= 80):
            posture = "TEMKİNLİ"; reasons.append(f"duygu aşırı uçta ({X['fng'][1]})")
        if X["mkt_sent"] <= -0.7:
            posture = "TEMKİNLİ"; reasons.append("haber akışı belirgin olumsuz")
    b = X["btc"]
    trend = ("BTC 4s grafikte yukarı yönlü" if b and b["up"] else "BTC 4s grafikte aşağı yönlü") if b else "BTC durumu belirsiz"
    txt = f"{trend}. Duruş: {posture}" + (f" ({', '.join(reasons)})." if reasons else ".")
    if X["new_live"]:
        txt += (f" Bu saat {len(X['new_live'])} sinyal tüm filtreleri geçti; kartlardaki adımları aynen uygula. "
                f"Aynı anda en fazla {MAX_OPEN} açık işlem tut.")
    elif posture == "BEKLE":
        txt += " Yeni canlı sinyal üretmiyorum; olay geçene kadar kenarda dur."
    else:
        txt += " Yeni canlı sinyal yok. Acele işlem açma; izleme listesindekiler şartı sağlarsa haber veririm."
    return posture, txt


def build_bulletin(X):
    now_ms, okx_t, others, btc = X["now_ms"], X["okx_t"], X["others"], X["btc"]
    L = [f"📡 SAATLİK BÜLTEN — {X['now_tr'].strftime('%d.%m.%Y %H:%M')} (TSİ)"]

    # --- piyasa
    ov = [f"{k} ${fmt_price(okx_t[k]['last'])} (24s {okx_t[k]['chg24']:+.1f}%)" for k in ("BTC", "ETH") if k in okx_t]
    L += ["", "🌍 PİYASA DURUMU", " · ".join(ov)]
    if btc:
        L.append(f"BTC trend: 4s {'yukarı' if btc['up'] else 'aşağı'}, 1s {'yukarı' if btc['up1'] else 'aşağı'} • "
                 f"RSI {btc['rsi']:.0f} • saatlik oynaklık %{btc['atr_pct']:.2f}")
    uni = X["universe"]
    if uni:
        up = sum(1 for n in uni if okx_t[n]["chg24"] > 0)
        mv = sorted(uni, key=lambda n: okx_t[n]["chg24"])
        L.append(f"Genişlik: taranan {len(uni)} coinin %{up / len(uni) * 100:.0f}'i 24s yükselişte")
        L.append("En çok yükselen: " + ", ".join(f"{n} {okx_t[n]['chg24']:+.1f}%" for n in mv[-3:][::-1]) +
                 " | En çok düşen: " + ", ".join(f"{n} {okx_t[n]['chg24']:+.1f}%" for n in mv[:3]))
    if X["fng"]:
        L.append(f"Korku/Açgözlülük endeksi: {X['fng'][0]} ({X['fng'][1]})")
    L.append(f"Kaynaklar: OKX + {', '.join(others) or 'yok'} • haber: {len(X['news_ok'])}/{len(NEWS_FEEDS)} kaynak")

    # --- takvim
    L += ["", "📅 YAKLAŞAN OLAYLAR (ABD, yüksek etkili)"]
    if X["events"] is None:
        L.append("Takvim alınamadı; bu saat için olay uyarısı yok.")
    elif not X["events"]:
        L.append("Önümüzdeki 72 saatte yüksek etkili ABD verisi görünmüyor.")
    else:
        for e in X["events"][:5]:
            dt = datetime.fromtimestamp(e["ts"] / 1000, TR_TZ)
            L.append(f"• {TR_DAYS[dt.weekday()]} {dt.strftime('%H:%M')} — {e['title']} "
                     f"(beklenti {e['forecast']}, önceki {e['previous']})")
    if X["blocked"]:
        L.append("⏸ Veri çok yakın: bu saat yeni CANLI sinyal verilmez, adaylar sadece ölçüm için kaydedilir.")

    # --- haber
    items = X["news"]
    L += ["", f"📰 HABERLER (son {NEWS_MAX_AGE_H} saat)"]
    if not items:
        L.append("Haber alınamadı ya da kayda değer haber yok.")
    else:
        ms = X["mkt_sent"]
        L.append(f"Genel duygu: {'olumlu' if ms > 0.3 else 'olumsuz' if ms < -0.3 else 'nötr'} ({ms:+.1f}) • {len(items)} başlık "
                 "(duygu anahtar kelimeyle kaba hesaplanır)")
        top = sorted(items, key=lambda n: (bool(n["tags"]), abs(n["sent"]), n["ts"]), reverse=True)[:6]
        for n in top:
            em = "🟢" if n["sent"] > 0 else "🔴" if n["sent"] < 0 else "⚪"
            extra = []
            if n["coins"]:
                extra.append("coin: " + ",".join(n["coins"][:4]))
            if n["tags"]:
                extra.append("tür: " + ",".join(n["tags"]))
            L.append(f"{em} {n['title']} — {n['src']}, {ago(n['ts'], now_ms)}" + (f" [{' | '.join(extra)}]" if extra else ""))

    # --- analist panosu
    L += ["", "👥 ANALİST PANOSU"]
    cands = X["cands"]
    if btc:
        L.append(f"• Teknik: BTC 4s {'yukarı' if btc['up'] else 'aşağı'}, 1s {'yukarı' if btc['up1'] else 'aşağı'}, RSI {btc['rsi']:.0f}. "
                 f"Hacim patlaması/kırılım yaşayan {len(cands)} coin radarda.")
    f = X["btc_fund"]
    fd = "veri yok" if f is None else ("long taraf kalabalık" if f > 0.03 else "short taraf kalabalık" if f < -0.01 else "dengeli")
    oi = X["btc_oi_chg"]
    L.append(f"• Türev: BTC funding {'-' if f is None else format(f, '+.3f') + '%'} ({fd})" +
             (f", açık pozisyon son saatlerde {oi:+.1f}%." if oi is not None else "."))
    ms = X["mkt_sent"]
    L.append(f"• Haber: genel akış {'olumlu' if ms > 0.3 else 'olumsuz' if ms < -0.3 else 'nötr'}; " +
             (f"öne çıkan başlık türleri: {', '.join(sorted({t for n in items for t in n['tags']}) or ['yok'])}." if items else "haber yok."))
    L.append("• Rejim: " + (f"BTC {'yukarı' if btc['up'] else 'aşağı'} trendde, oynaklık {'yüksek' if btc['atr_pct'] > 1.5 else 'normal'}" if btc else "belirsiz") +
             (f"; duygu {X['fng'][1]}." if X["fng"] else "."))
    risks = []
    if X["blocked"]:
        risks.append("yakın veri")
    if f is not None and abs(f) > 0.05:
        risks.append("aşırı funding")
    if X["fng"] and (X["fng"][0] <= 20 or X["fng"][0] >= 80):
        risks.append("aşırı duygu")
    if any("güvenlik" in n["tags"] for n in items):
        risks.append("güvenlik haberi")
    if btc and btc["atr_pct"] > 1.5:
        risks.append("yüksek oynaklık")
    L.append("• Şeytani kuşku: " + (("ana riskler: " + ", ".join(risks) + ".") if risks else "şu an belirgin bir sistem riski görmüyor; yine de stop'suz işlem yok."))
    L.append(f"• Risk yöneticisi: açık canlı sinyal {X['n_open']}/{MAX_OPEN}, bugünkü sonuç {X['day_r']:+.1f}R "
             f"(limit {DAILY_LOSS_LIMIT_R}R). Risk/işlem %{RISK_PCT} (güvene ve piyasaya göre küçülür), marjin tavanı %{MAX_MARGIN_PCT}.")
    posture, ctext = posture_and_text(X)
    L += ["", f"🧑‍💼 BAŞ ANALİST — Duruş: {posture}", ctext]
    if X["llm"]:
        L += ["", "🧠 YAPAY ZEKÂ YORUMU (Gemini)", X["llm"]]

    # --- acik sinyaller
    opens = [s for s in X["state"]["signals"] if s["status"] == "open" and s["live"]]
    if opens:
        L += ["", "📈 AÇIK SİNYALLERİN DURUMU"]
        for s in opens:
            cur = okx_t.get(s["name"], {}).get("last")
            if cur:
                d = 1 if s["dir"] == "LONG" else -1
                r = d * (cur - s["entry"]) / abs(s["entry"] - s["stop"])
                L.append(f"• {s['name']} {s['dir']}: şu an {fmt_price(cur)} ({r:+.2f}R) • stop {fmt_price(s['stop'])} • "
                         f"hedef {fmt_price(s['target'])} • {ago(s['ts'], now_ms)} açıldı")

    # --- sinyaller / izleme
    L += ["", f"🎯 BU SAATİN SİNYALLERİ: {len(X['new_live'])}" +
          (" (her coin için ayrı kart aşağıda)" if X["new_live"] else " — yok")]
    watch = [c for c in cands if c["status"] != "canlı"][:3]
    if watch:
        L += ["", "👀 İZLEME LİSTESİ (yaklaşanlar)"]
        for c in watch:
            L.append(f"• {c['name']} {c['tech']['dir']}: skor {c['total']:.1f}/{MIN_SCORE:.1f} — {c['status']}")
    L += ["", f"Saatlik tarama: {len(uni)} coin, {len(cands)} aday."]
    return "\n".join(L)


# --------------------------------- ANA AKIS ----------------------------------
def run():
    now_ms = int(time.time() * 1000)
    now_tr = datetime.now(TR_TZ)
    state = load_state()

    okx_t = fetch_okx_tickers()
    others = {}
    for name, fn in (("bitget", fetch_bitget), ("hyperliquid", fetch_hyperliquid)):
        try:
            others[name] = fn()
        except Exception as e:
            print(f"{name} alinamadi: {e}")
    oi_now = safe(fetch_okx_oi, default={})

    # 1) acik sinyalleri guncelle
    for s in update_open(state, now_ms):
        if s["live"]:
            ok = "✅" if s["r_net"] > 0 else "❌"
            send_telegram(f"{ok} {s['name']} {s['dir']} kapandı ({s['reason']}): {s['r_net']:+.2f}R "
                          f"(komisyon sonrası). Ayrıntı: repo > data > islemler.csv")

    # 2) evren
    def total_vol(n):
        return okx_t[n]["vol"] + sum(o[n]["vol"] for o in others.values() if n in o)
    names = [n for n in okx_t if n not in EXCLUDE and total_vol(n) >= MIN_VOL_USDT]
    names.sort(key=total_vol, reverse=True)
    universe = names[:TOP_N]

    # 3) BTC rejimi
    btc = None
    try:
        b4 = get_candles("BTC-USDT-SWAP", "4H", 100)
        b1 = get_candles("BTC-USDT-SWAP", "1H", 100)
        c1, c4 = [c["c"] for c in b1], [c["c"] for c in b4]
        btc = {"up": ema(c4, 20)[-1] > ema(c4, 50)[-1], "up1": ema(c1, 20)[-1] > ema(c1, 50)[-1],
               "atr_pct": atr_abs(b1) / c1[-1] * 100, "rsi": rsi(c1) or 50, "price": c1[-1]}
    except Exception as e:
        print(f"BTC rejimi alinamadi: {e}")
    bt_f = [o["BTC"]["funding"] for o in others.values() if "BTC" in o and o["BTC"].get("funding") is not None]
    btc_fund = statistics.median(bt_f) if bt_f else None
    prev_btc_oi = state["oi"].get("BTC")
    btc_oi_chg = ((oi_now["BTC"] / prev_btc_oi["v"] - 1) * 100
                  if "BTC" in oi_now and prev_btc_oi and now_ms - prev_btc_oi["ts"] < 3 * 3600_000 else None)

    # 4) haber, takvim, duygu
    news, news_ok = safe(fetch_news, now_ms, set(universe) | {"BTC", "ETH"}, default=([], []))
    events = safe(fetch_events, now_ms)
    fng = safe(fetch_fng)
    mkt_sent = sum(n["sent"] for n in news) / len(news) if news else 0.0
    blocked = None
    for e in events or []:
        dt_min = (e["ts"] - now_ms) / 60000
        if -EVENT_BLOCK_AFTER_MIN <= dt_min <= EVENT_BLOCK_BEFORE_MIN:
            blocked = e
            break

    # 5) adaylar
    open_names = {s["name"] for s in state["signals"] if s["status"] == "open"}
    recent = {s["name"] for s in state["signals"] if now_ms - s["ts"] < COOLDOWN_H * 3600_000}
    cands = []
    for n in universe:
        if n in recent or n in open_names:
            continue
        try:
            c1 = get_candles(okx_t[n]["inst"], "1H", 100)
            if len(c1) < 55:
                continue
            c4 = get_candles(okx_t[n]["inst"], "4H", 100)
        except Exception as e:
            print(f"{n} atlandi: {e}")
            continue
        time.sleep(0.12)
        tech = agent_technical(c1, c4)
        if not tech or tech["atr_pct"] > MAX_ATR_PCT_1H:
            continue
        fundings = [o[n]["funding"] for o in others.values() if n in o and o[n].get("funding") is not None]
        funding = statistics.median(fundings) if fundings else None
        prev_oi = state["oi"].get(n)
        oi_chg = ((oi_now[n] / prev_oi["v"] - 1) * 100
                  if n in oi_now and prev_oi and now_ms - prev_oi["ts"] < 3 * 3600_000 else None)
        listed = [okx_t[n]["chg24"]] + [o[n]["chg24"] for o in others.values() if n in o]
        sign = 1 if tech["dir"] == "LONG" else -1
        n_confirm = sum(1 for c in listed[1:] if c * sign > 0)
        d_score, d_notes = agent_derivatives(tech, funding, oi_chg)
        r_score, mult, r_notes = agent_regime(tech, btc)
        nw_score, nw_notes, rel_news, nflag = agent_news(tech["dir"], n, news)
        pen, objections = agent_devil(tech, funding, oi_chg, len(listed), n_confirm, total_vol(n), nflag)
        total = tech["strength"] + d_score + r_score + nw_score - pen
        cands.append({"name": n, "inst": okx_t[n]["inst"], "tech": tech, "total": total, "pen": pen,
                      "mult": mult, "src": 1 + len(listed[1:]), "confirm": n_confirm, "status": "",
                      "n_tech": tech["notes"], "n_der": d_notes, "n_reg": r_notes, "n_news": nw_notes,
                      "n_dev": objections, "rel_news": rel_news})
    cands.sort(key=lambda c: c["total"], reverse=True)

    # 6) risk yoneticisi + kayit
    live_open = sum(1 for s in state["signals"] if s["status"] == "open" and s["live"])
    today0 = now_tr.replace(hour=0, minute=0, second=0, microsecond=0).timestamp() * 1000
    day_r = sum(s["r_net"] for s in state["signals"]
                if s["status"] == "closed" and s["live"] and s.get("closed_ts", 0) >= today0)
    paused = day_r <= DAILY_LOSS_LIMIT_R
    dd_mult = 0.5 if day_r <= DAILY_LOSS_LIMIT_R / 2 else 1.0   # kayiptaysa risk kucult
    new_live, new_shadow = [], 0
    for c in cands:
        if c["total"] < SHADOW_MIN_SCORE:
            c["status"] = "skor düşük"
            continue
        conf10 = max(0.0, min(10.0, c["total"] / 8 * 10))
        conf_mult = 0.6 if c["total"] < 5.5 else 0.8 if c["total"] < 7 else 1.0
        plan, veto = agent_risk(c["tech"], c["mult"] * conf_mult * dd_mult, c["pen"])
        if plan is None:
            c["status"] = f"veto: {veto}"
            continue
        why = None
        if c["total"] < MIN_SCORE:
            why = "skor eşiğin altında"
        elif blocked:
            why = "veri takvimi nedeniyle bekletiliyor"
        elif paused:
            why = "günlük zarar limiti"
        elif live_open + len(new_live) >= MAX_OPEN or len(new_live) >= MAX_NEW_PER_RUN:
            why = "açık sinyal limiti dolu"
        want_live = why is None
        if not want_live and new_shadow >= MAX_SHADOW_PER_RUN:
            c["status"] = why
            continue
        sig = {"name": c["name"], "inst": c["inst"], "dir": c["tech"]["dir"], "ts": now_ms,
               "bar_ts": c["tech"]["ts"], "score": round(c["total"], 2), "conf": round(conf10, 1),
               "live": want_live, "status": "open", "src": c["src"], "confirm": c["confirm"], **plan}
        state["signals"].append(sig)
        if want_live:
            c["status"] = "canlı"
            new_live.append((sig, c))
        else:
            c["status"] = f"gölge (ölçüm): {why}"
            new_shadow += 1

    # 7) OI hafizasi + tarama kaydi
    for n, v in oi_now.items():
        state["oi"][n] = {"v": v, "ts": now_ms}
    log = state["runlog"]
    log.append({"ts": now_ms, "u": len(universe), "c": len(cands), "l": len(new_live), "s": new_shadow})
    state["runlog"] = [r for r in log if now_ms - r["ts"] < 24 * 3600_000]

    # 8) bulten
    X = {"now_ms": now_ms, "now_tr": now_tr, "okx_t": okx_t, "others": others, "universe": universe,
         "btc": btc, "btc_fund": btc_fund, "btc_oi_chg": btc_oi_chg, "fng": fng, "events": events,
         "blocked": blocked, "news": news, "news_ok": news_ok, "mkt_sent": mkt_sent, "cands": cands,
         "new_live": new_live, "state": state, "day_r": day_r, "paused": paused, "llm": None,
         "n_open": live_open + len(new_live)}
    if GEMINI_KEY:
        heads = "\n".join(f"- {n['title']} ({n['src']})" for n in news[:12]) or "- haber yok"
        facts = (f"BTC 4s trend {'yukari' if btc and btc['up'] else 'asagi'}; BTC funding {btc_fund}; "
                 f"korku/acgozluluk {fng}; yaklasan ABD olaylari: {[e['title'] for e in (events or [])][:4]}; "
                 f"aday coinler: {[(c['name'], c['tech']['dir']) for c in cands[:5]]}.")
        X["llm"] = llm_note("Sen bir kripto piyasası baş analistisin. Aşağıdaki GERÇEK verilere dayanarak Türkçe, "
                            "en fazla 150 kelimelik bir yorum yaz: hangi haberler hangi coinleri nasıl etkileyebilir, "
                            "bugün dikkat edilmesi gerekenler. Kesin fiyat tahmini yapma, verilmeyen bilgiyi uydurma, "
                            "kâr garantisi verme.\n\nBaşlıklar:\n" + heads + "\n\nVeriler: " + facts)
    if BULLETIN:
        send_telegram(build_bulletin(X))
    for sig, c in new_live:
        send_telegram(signal_message(sig, c, X))

    # 9) gunluk rapor
    today = now_tr.strftime("%Y-%m-%d")
    if now_tr.hour >= DAILY_REPORT_HOUR_TR and state["last_report"] != today:
        live = [s for s in state["signals"] if s["live"]]
        shadow = [s for s in state["signals"] if not s["live"]]
        opens = [s for s in state["signals"] if s["status"] == "open" and s["live"]]
        lines = [f"📊 Günlük rapor – {now_tr.strftime('%d.%m.%Y')}",
                 f"Bot çalışıyor. Kaynaklar: OKX + {', '.join(others) or 'yok'}",
                 stat_line("Canlı sinyaller (kağıt)", stats(live)),
                 stat_line("Filtreden elenenler (kıyas)", stats(shadow)),
                 f"Açık canlı sinyal: {len(opens)}"]
        rl = state["runlog"]
        if rl:
            lines.append(f"Son 24s: {len(rl)} tarama, ort. {sum(r['u'] for r in rl) / len(rl):.0f} coin, "
                         f"{sum(r['c'] for r in rl)} aday, {sum(r['l'] for r in rl)} canlı, "
                         f"{sum(r['s'] for r in rl)} gölge sinyal")
        st = stats(live)
        if not st or st["n"] < 30:
            lines.append("⚠️ 30 işlemden az: sonuçlar henüz istatistiksel olarak anlamsız.")
        send_telegram("\n".join(lines))
        state["last_report"] = today

    save_state(state)
    print(f"Bitti. evren={len(universe)} aday={len(cands)} canli={len(new_live)} golge={new_shadow} "
          f"haber={len(news)} btc={'yukari' if btc and btc['up'] else 'asagi' if btc else '?'}")


def main():
    try:
        run()
    except Exception as e:
        print(f"HATA: {type(e).__name__}: {e}")
        st = load_state()
        if time.time() - st.get("last_error_ts", 0) > 6 * 3600:   # hata spami olmasin
            try:
                send_telegram(f"⚠️ Tarama hatası: {type(e).__name__}: {e}")
                st["last_error_ts"] = time.time()
                save_state(st)
            except Exception:
                pass
        sys.exit(1)


if __name__ == "__main__":
    main()
