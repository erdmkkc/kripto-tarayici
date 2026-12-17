#!/usr/bin/env python3
"""
Kripto Tarayici v2 - COIN ODAKLI FIRSAT BILDIRIMI + KAGIT UZERINDE (paper) TAKIP.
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
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import engine
import dashboard
from engine import resample, trend_state, find_setup

# ================================ AYARLAR ====================================
BALANCE = float(os.environ.get("BALANCE_USDT", "1000"))  # sanal/gercek bakiye (boyut hesabi icin)
LEVERAGE = 10                  # TAVAN kaldirac
MAX_MARGIN_PCT = 10.0          # tek islemde marjin tavani (bakiyenin %'si)
RISK_PCT = 1.0                 # tek islemde stop olursa kaybedilecek bakiye %'si
MAX_OPEN = 3                   # ayni anda en fazla acik (canli) sinyal
MAX_NEW_PER_RUN = 2
DAILY_LOSS_LIMIT_R = -1000.0    # TEST SURECI: kapali (eski deger -3.0; en iyi ayar bulununca geri acilacak)

TOP_N = 300                    # taranacak coin sayisi (once ucuz 1s kapisi, sonra derin analiz)
MIN_VOL_USDT = 8_000_000       # eyleme uygunluk için mutlak likidite tabanı
MIN_RESEARCH_VOL_USDT = 3_000_000  # daha geniş araştırma/izleme evreni; düşük hacimde işlem uyarısı
MAX_ATR_PCT_1H = 3.0           # asiri oynak filtresi
MIN_SCORE = 6.0                # canli sinyal esigi (yeni motor olcegi: 0-10)
SHADOW_MIN_SCORE = 4.5         # "golge" (sadece olcum) sinyal esigi
MAX_SHADOW_PER_RUN = 3
COOLDOWN_H = 6                 # ayni coin icin yeni sinyal bekleme suresi

TARGET_R = 2.0                 # hedef = 2R
EXPIRY_H = 36                  # sinyal bu surede sonuclanmazsa kapatilir
FEE_ROUNDTRIP_PCT = 0.12       # komisyon + kayma tahmini (giris+cikis), notional %'si

EXCLUDE = {"USDC", "DAI", "TUSD", "FDUSD", "USDE", "USDG"}
OPPORTUNITY_MAX_PER_RUN = 8
OPPORTUNITY_ENTRY_BAND_ATR = 0.15
OPPORTUNITY_CONFIRM_CANDIDATES = 48
# Sources that were returning 429/403 from GitHub-hosted runners have been
# removed. Keep the two feeds that were reachable in the observed run.
NEWS_FEEDS = [("Cointelegraph", "https://cointelegraph.com/rss"),
              ("Decrypt", "https://decrypt.co/feed")]
NEWS_MAX_AGE_H = 12
EVENT_BLOCK_BEFORE_MIN = 90    # yuksek etkili ABD verisinden once/sonra yeni CANLI sinyal yok
EVENT_BLOCK_AFTER_MIN = 30
MAX_FEE_R = 0.25               # komisyon, 1R'nin %25'inden fazlaysa stop cok dar: veto
STATE_PATH = os.environ.get("STATE_PATH", "data/state.json")

# ---- izleme listesi
WATCH_IN = 4.5                 # listeye giris skoru
WATCH_OUT = 3.5                # listeden cikis skoru (giristen dusuk: titreme olmasin)
WATCH_MAX_H = 24               # bu surede tetiklenmezse zaman asimi

# ---- ek guvenlik
MAX_SAME_DIR = 2               # ayni yonde en fazla acik canli sinyal (altcoinler korele)
LOSS_STREAK_PAUSE = 999        # TEST SURECI: kapali (eski deger 3)
LOSS_STREAK_PAUSE_H = 6
MAX_CHG_DISAGREE = 15.0        # borsalar arasi 24s degisim farki (puan) bunu asarsa veri supheli
MAX_SPREAD_PCT = 0.08          # OKX bid-ask farkı daha genişse fırsat planlama
MAX_HOURLY_CANDLE_AGE_MIN = 90 # eski mumlarla fırsat kartı üretme
CORRELATION_LOOKBACK_DAYS = 30
CORRELATION_MIN_DAYS = 20
CORRELATION_THRESHOLD = 0.75
MAX_CORRELATED_RISK_PCT = 1.5

# ---- strateji motoru (engine.py): trend + destek/direnc + kademeli cikis
CFG_H = {"look": 24, "min_stop_atr": 0.8, "max_stop_atr": 2.5, "min_rr2": 1.8, "max_rr2": 3.5,
         "min_strength": 3.5, "bo_vol": 1.5, "range_bo_vol": 2.2}
CFG_5M_CONFIRM = {"look": 24, "min_stop_atr": 0.6, "max_stop_atr": 3.5, "min_rr2": 1.5,
                  "max_rr2": 3.0, "min_strength": 3.0, "bo_vol": 1.3, "range_bo_vol": 2.0}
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
        try:
            spr = (float(t["askPx"]) - float(t["bidPx"])) / last * 100
        except (KeyError, ValueError, TypeError, ZeroDivisionError):
            spr = None
        out[name] = {"inst": inst, "last": last, "vol": float(t["volCcy24h"]) * last,
                     "chg24": (last / op - 1) * 100 if op else 0, "spread": spr}
    return out


NON_CRYPTO_STATIC = {
    "NVDA", "QQQ", "SPY", "AMD", "TSLA", "AAPL", "MSFT", "GOOGL", "GOOG", "AMZN", "META", "COIN", "HOOD", "PLTR",
    "INTC", "MU", "AVGO", "TSM", "SMCI", "ARKK", "IWM", "DIA", "GLD", "SLV", "USO", "UNG", "TQQQ", "SQQQ", "SOXL",
    "SOXS", "SPXL", "SPXS", "UVXY", "VXX", "KORU", "EWY", "EWJ", "FXI", "MSTR", "CRCL", "SNDK", "SKHY", "SKHYNIX",
    "DRAM", "SPCX", "XAU", "XAG", "XPT", "XPD", "NG", "CL", "BRENT", "WTI", "HG", "COPPER", "NFLX", "BABA", "ORCL",
    "ARM", "SHOP", "UBER", "PYPL", "DIS", "BA", "JPM", "V", "MA", "WMT", "KO", "PEP", "XOM", "CVX", "GME", "AMC"}


def fetch_okx_categories():
    """OKX enstruman kategorisi: 1 = kripto; 3,4,5,6 = hisse/emtia/forex/tahvil (varsa)."""
    out = {}
    for r in okx("/api/v5/public/instruments", {"instType": "SWAP"}):
        inst = r.get("instId", "")
        if inst.endswith("-USDT-SWAP"):
            out[inst.split("-")[0]] = str(r.get("instCategory", ""))
    return out


def is_non_crypto(name, cats):
    if cats.get(name) in ("3", "4", "5", "6"):
        return True
    return name in NON_CRYPTO_STATIC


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


def fetch_many(insts, bar, workers=5, limit=100):
    """Mumlari paralel ceker (calisma suresi = GitHub dakikasi). Hata olursa degeri Exception olur."""
    def one(i):
        try:
            return i, get_candles(i, bar, limit)
        except Exception as e:
            return i, e
    with ThreadPoolExecutor(workers) as ex:
        return dict(ex.map(one, insts))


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


NOISE = ["sports betting", "betting", "casino", "gambling", "lottery", "suicide"]


def score_headline(title):
    t = " " + title.lower() + " "
    if any(w in t for w in NOISE):
        return 0, ["alakasız"]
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
            if "alakasız" in tags:      # piyasayla ilgisiz: ne duygu hesabina ne bulten'e girer
                continue
            items.append({"key": key, "src": src, "title": title, "link": (it.findtext("link") or "").strip(),
                          "ts": ts, "sent": sent, "tags": tags,
                          "coins": sorted(coins_in(title, names))})
    items.sort(key=lambda x: x["ts"], reverse=True)
    return items, ok


def fetch_events(now_ms):
    out = []
    # The provider exposes thisweek; nextweek returns 404 and is not a valid endpoint.
    try:
        data = _fetch("https://nfs.faireconomy.media/ff_calendar_thisweek.json", retries=2)
    except Exception as e:
        print(f"takvim (thisweek) alinamadi: {e}")
        return None
    for item in data:
        if item.get("country") != "USD" or item.get("impact") != "High":
            continue
        try:
            ts = int(datetime.fromisoformat(item["date"]).timestamp() * 1000)
        except Exception:
            continue
        if -6 * 3600_000 <= ts - now_ms <= 72 * 3600_000:
            out.append({"title": item.get("title", "?"), "ts": ts,
                        "forecast": item.get("forecast") or "-", "previous": item.get("previous") or "-"})
    out.sort(key=lambda x: x["ts"])
    return out


def safe(fn, *args, default=None):
    try:
        return fn(*args)
    except Exception as e:
        print(f"{fn.__name__} basarisiz: {e}")
        return default


def ago(ms, now_ms):
    minutes = max(0, (now_ms - ms) // 60_000)
    return f"{minutes} dk önce" if minutes < 60 else f"{minutes // 60} sa önce"


def tr_time(ms, fmt="%d.%m %H:%M"):
    return datetime.fromtimestamp(ms / 1000, TR_TZ).strftime(fmt)


# ------------------------------- AJANLAR -------------------------------------
def prefilter(c1, btc):
    """Ucuz on eleme: 4s trend yatay ve hacimli kirilim yoksa ya da BTC'ye ters ise 1G mumu cekmeye gerek yok."""
    c4 = resample(c1, 4 * 3600_000)
    if len(c4) < 55:
        return "4s mum verisi yetersiz"
    ts_ = trend_state(c4)
    if ts_["dir"] == "range":
        prev = c1[-25:-1]
        avg = sum(x["qv"] for x in prev) / len(prev)
        if not (avg > 0 and c1[-1]["qv"] / avg >= CFG_H["range_bo_vol"]):
            return "4s trend yatay, hacimli kırılım yok"
    elif btc and btc.get("t") == "down" and ts_["dir"] == "up":
        return "BTC 4s düşüşte, coin yükselişte: ters yönlü işlem yok"
    elif btc and btc.get("t") == "up" and ts_["dir"] == "down":
        return "BTC 4s yükselişte, coin düşüşte: ters yönlü işlem yok"
    return None


def levels_to_zones(lv, price):
    z = {}
    names = {"E": "giriş TF", "T": "4s/1s", "G": "günlük/4s"}
    for kind in ("support", "resistance"):
        arr = lv.get(kind) or []
        if arr:
            x = arr[0]
            p = x["price"]
            z[kind] = {"low": p, "high": p, "level": p, "kind": kind, "strength": x["strength"],
                       "tfs": names.get(x["tf"], x["tf"]), "distance_pct": abs(price - p) / price * 100}
    return z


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
    stop, tp1, target = tech["stop"], tech["tp1"], tech["tp2"]
    stop_pct = abs(price - stop) / price
    if stop_pct > 0.5 / LEVERAGE:
        return None, "stop mesafesi kaldıraçla uyumsuz (tasfiyeye yakın)"
    fee_r = FEE_ROUNDTRIP_PCT / (stop_pct * 100)
    if fee_r > MAX_FEE_R:
        return None, f"stop çok dar: komisyon payı R'nin %{fee_r * 100:.0f}'i"
    if tech.get("exception"):
        risk_mult *= 0.5          # yatay piyasada aralik kirilimi: yarim risk
    risk = BALANCE * RISK_PCT / 100 * risk_mult
    notional = risk / stop_pct
    margin = notional / LEVERAGE
    cap = BALANCE * MAX_MARGIN_PCT / 100
    if margin > cap:
        margin, notional = cap, cap * LEVERAGE
        risk = notional * stop_pct
    return {"entry": price, "stop": stop, "tp1": tp1, "target": target, "tp1_r": 1.0,
            "rr2": round(tech["rr2"], 2), "setup": tech["setup"], "stop_pct": stop_pct * 100, "atr": a,
            "notional": notional, "margin": margin, "risk": risk, "fee_r": fee_r}, None


# --------------------------- TAKIP / OLCUM -----------------------------------
def r_result(sig, exit_price, reason, now_ms):
    d = 1 if sig["dir"] == "LONG" else -1
    risk_distance = abs(sig["entry"] - sig["stop"])
    if risk_distance <= 0 or sig.get("stop_pct", 0) <= 0:
        raise ValueError(f"Gecersiz risk/stop degeri: {sig.get('name', '?')}")
    gross = d * (exit_price - sig["entry"]) / risk_distance
    fee_r = sig.get("fee_pct", FEE_ROUNDTRIP_PCT) / sig["stop_pct"]
    net = gross - fee_r
    sig.update(status="closed", reason=reason, exit=exit_price, closed_ts=now_ms,
               r_gross=round(gross, 4), fee_r=round(fee_r, 4), r_net=round(net, 4),
               pnl_net_usd=round(float(sig.get("risk", 0)) * net, 2),
               outcome="win" if net > 0 else "loss" if net < 0 else "breakeven")


def _finalize(sig):
    net = float(sig["r_net"])
    sig.update(pnl_net_usd=round(float(sig.get("risk", 0)) * net, 2),
               outcome="win" if net > 0 else "loss" if net < 0 else "breakeven")


def update_open(state, now_ms, bar="1H", expiry_ms=EXPIRY_H * 3600_000):
    """Acik sinyalleri ilerletir. Kademeli cikis: TP1'de yari kapanir, stop girise cekilir (engine.advance_trade)."""
    closed = []
    for sig in state["signals"]:
        if sig["status"] != "open":
            continue
        try:
            cs = get_candles(sig["inst"], bar, 100)
        except Exception as e:
            print(f"{sig['name']} takip atlandi: {e}")
            continue
        time.sleep(0.12)
        if abs(sig["entry"] - sig["stop"]) <= 0 or sig.get("stop_pct", 0) <= 0:
            raise ValueError(f"Gecersiz risk/stop degeri: {sig.get('name', '?')}")
        start = max(sig["bar_ts"], sig.get("proc_ts", 0))
        later = [c for c in cs if c["ts"] > start]
        fee = sig.get("fee_pct", FEE_ROUNDTRIP_PCT)
        if engine.advance_trade(sig, later, fee):
            _finalize(sig)
        else:
            if later:
                sig["proc_ts"] = later[-1]["ts"]
                sig["last_px"] = later[-1]["c"]
            if now_ms - sig["ts"] > expiry_ms:
                engine.mark_expired(sig, sig.get("last_px", sig["entry"]), now_ms, fee,
                                    "süre doldu" if bar == "1H" else "zaman stopu")
                _finalize(sig)
        if sig["status"] == "closed":
            closed.append(sig)
    return closed


# ------------------------------- DURUM ---------------------------------------
def load_state(path=None):
    try:
        with open(path or STATE_PATH, encoding="utf-8") as f:
            s = json.load(f)
    except FileNotFoundError:
        s = {}
    except (json.JSONDecodeError, OSError) as e:
        raise RuntimeError(f"Durum dosyasi okunamadi ({path or STATE_PATH}); veri kaybini onlemek icin tarama durduruldu: {e}") from e
    if not isinstance(s, dict):
        raise RuntimeError(f"Durum dosyasi JSON nesnesi degil: {path or STATE_PATH}")
    s.setdefault("signals", [])
    s.setdefault("oi", {})
    s.setdefault("last_error_ts", 0)
    s.setdefault("runlog", [])
    s.setdefault("watch", {})
    s.setdefault("watch_exits", [])
    return s


def save_state(s, path=None, csv_name="islemler.csv"):
    path = path or STATE_PATH
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    active = [x for x in s["signals"] if x.get("status") == "open"]
    closed = [x for x in s["signals"] if x.get("status") != "open"][-600:]
    s["signals"] = closed + active
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp_path, path)
    # insan okunur kayit: GitHub'da tablo olarak acilir
    with open(os.path.join(os.path.dirname(path) or ".", csv_name), "w",
              newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tarih_TSI", "coin", "yon", "mod", "sinyal_turu", "guven_10", "giris", "stop", "hedef",
                    "marjin_usd", "pozisyon_usd", "durum", "kapanis_nedeni", "cikis", "R_gross",
                    "fee_R", "R_net", "PnL_net_USD", "rejim", "gerekceler", "indikatorler", "puan_bilesenleri",
                    "destek_direnc_bolgeleri"])
        for x in s["signals"]:
            w.writerow([tr_time(x["ts"], "%Y-%m-%d %H:%M"), x["name"], x["dir"],
                        x.get("mode", "hourly"), "CANLI_KAGIT" if x.get("live") else "GOLGE",
                        x.get("conf", ""),
                        fmt_price(x["entry"]), fmt_price(x["stop"]), fmt_price(x["target"]),
                        round(x["margin"]), round(x["notional"]), x["status"], x.get("reason", ""),
                        fmt_price(x["exit"]) if "exit" in x else "", x.get("r_gross", ""),
                        x.get("fee_r", ""), x.get("r_net", ""), x.get("pnl_net_usd", ""),
                        x.get("journal", {}).get("regime", ""),
                        json.dumps(x.get("journal", {}).get("reasons", {}), ensure_ascii=False),
                        json.dumps(x.get("journal", {}).get("indicators", {}), ensure_ascii=False),
                        json.dumps(x.get("journal", {}).get("score_components", {}), ensure_ascii=False),
                        json.dumps(x.get("journal", {}).get("zones", {}), ensure_ascii=False)])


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


def _trend_alignment(direction, trend):
    if trend not in ("up", "down"):
        return "yatay / net değil"
    wanted = "up" if direction == "LONG" else "down"
    return "destekliyor" if trend == wanted else "ters yönde"


def _indicator_lines(direction, tech, btc, timeframe, cfg):
    sign = 1 if direction == "LONG" else -1
    lines = []
    t_dir, h_dir = tech.get("t_dir"), tech.get("h_dir")
    trend_label, higher_label = ("1s", "4s") if timeframe == "5dk" else ("4s", "günlük")
    lines.append(f"{trend_label} trend: {_trend_alignment(direction, t_dir)} ({TREND_TR.get(t_dir, 'veri yok')})")
    lines.append(f"{higher_label} trend: {_trend_alignment(direction, h_dir)} ({TREND_TR.get(h_dir, 'veri yok')})")
    adx = tech.get("adx")
    lines.append(f"ADX: {adx:.1f} — {'trend güçlü' if adx is not None and adx >= 25 else 'trend zayıf/yatay' if adx is None or adx < 18 else 'orta güçte'}")
    r = tech.get("rsi")
    if r is None:
        r_state = "veri yok"
    elif direction == "LONG":
        r_state = "destekliyor" if 50 <= r <= 70 else "aşırı yükselmiş" if r >= 75 else "ters / zayıf" if r < 45 else "nötr"
    else:
        r_state = "destekliyor" if 30 <= r <= 50 else "aşırı düşmüş" if r <= 25 else "ters / zayıf" if r > 55 else "nötr"
    lines.append(f"RSI({timeframe}): {r:.1f} — {r_state}" if r is not None else f"RSI({timeframe}): veri yok")
    mh, mp = tech.get("macd_hist"), tech.get("macd_prev")
    if mh is None:
        macd_state = "veri yok"
    else:
        macd_state = "destekliyor" if mh * sign > 0 or (mp is not None and (mh - mp) * sign > 0) else "ters yönde"
    lines.append(f"MACD histogramı: {macd_state}")
    vr = tech.get("vr")
    vol_need = cfg["range_bo_vol"] if tech.get("exception") else cfg["bo_vol"]
    lines.append(f"Hacim: {vr:.2f}x — {'güçlü' if vr >= max(1.5, vol_need) else 'zayıf'}" if vr is not None else "Hacim: veri yok")
    if btc:
        lines.append(f"BTC 4s rejimi: {_trend_alignment(direction, btc.get('t'))}")
    else:
        lines.append("BTC 4s rejimi: veri alınamadı")
    return lines


def _format_levels(levels, kind):
    labels = {"E": "giriş TF", "T": "trend TF", "G": "üst TF"}
    found = (levels or {}).get(kind, [])
    if not found:
        return "doğrulanmış seviye bulunamadı"
    return " • ".join(f"{fmt_price(z['price'])} ({labels.get(z.get('tf'), z.get('tf', '?'))}, güç {z.get('strength', 0):.1f})"
                      for z in found[:2])


def _relevant_macro_event(events, now_ms):
    """Yakın geçmişteki veya gelecek 24 saatteki ilk yüksek etkili takvim olayını döndür."""
    if not events:
        return None
    relevant = [e for e in events if -6 * 3600_000 <= e["ts"] - now_ms <= 24 * 3600_000]
    return min(relevant, key=lambda e: abs(e["ts"] - now_ms)) if relevant else None


def confirm_candidate_5m(name, hourly_tech, candles_5m, candles_1h, btc):
    """Teyit et; saatlik fırsat yönünü 5dk motoru aynı yönde de bulmalı."""
    if not candles_5m or isinstance(candles_5m, Exception) or len(candles_5m) < 120:
        return None, "5dk mum verisi yetersiz"
    trend_4h = resample(candles_1h, 4 * 3600_000)
    confirm, why = find_setup(name, candles_5m, candles_1h, trend_4h, btc, CFG_5M_CONFIRM)
    if not confirm:
        return None, why or "5dk kurulum yok"
    if confirm["dir"] != hourly_tech["dir"]:
        return None, f"5dk yönü {confirm['dir']}; saatlik yönle uyuşmuyor"
    return confirm, None


def daily_return_correlation(candles_a, candles_b):
    """Pearson correlation of aligned daily close returns; require 20 common days."""
    def returns(candles):
        if not isinstance(candles, list):
            return {}
        tail = candles[-(CORRELATION_LOOKBACK_DAYS + 1):]
        return {cur["ts"]: cur["c"] / prev["c"] - 1
                for prev, cur in zip(tail, tail[1:]) if prev["c"] > 0}

    ra, rb = returns(candles_a or []), returns(candles_b or [])
    keys = sorted(ra.keys() & rb.keys())[-CORRELATION_LOOKBACK_DAYS:]
    if len(keys) < CORRELATION_MIN_DAYS:
        return None
    xa, xb = [ra[k] for k in keys], [rb[k] for k in keys]
    ma, mb = sum(xa) / len(xa), sum(xb) / len(xb)
    da = sum((x - ma) ** 2 for x in xa)
    db = sum((x - mb) ** 2 for x in xb)
    if da <= 0 or db <= 0:
        return None
    covariance = sum((x - ma) * (y - mb) for x, y in zip(xa, xb))
    return max(-1.0, min(1.0, covariance / (da * db) ** 0.5))


def opportunity_message(name, direction, plan, tech, market_price, market_ts, spread_pct, headlines, news_ok, event,
                        calendar_ok, btc, score, timeframe, cfg, exchange_confirmation, funding, oi_change, volume_24h,
                        confirmation_5m, correlation_info):
    """Coin odaklı bilgi kartı. Emir açmaz ve kullanıcıya işlem talimatı vermez."""
    atr = tech.get("atr") or 0
    entry = plan["entry"]
    band = atr * OPPORTUNITY_ENTRY_BAND_ATR
    entry_low, entry_high = entry - band, entry + band
    rr2 = plan.get("rr2", TARGET_R)
    entry_name = "geri çekilme" if tech.get("setup") == "PB" else "kırılım"
    setup_level = tech.get("setup_zone")
    setup_name = tech.get("setup_zone_name", entry_name)
    if setup_level is None:
        setup_level = entry
    add_band = atr * OPPORTUNITY_ENTRY_BAND_ATR
    add_low, add_high = setup_level - add_band, setup_level + add_band
    score_view = max(0.0, min(10.0, float(score)))
    quality = "kalite eşiğinin üzerinde" if score_view >= MIN_SCORE else "izleme adayı; kalite eşiğinin altında"
    icon = "🟢" if direction == "LONG" else "🔴"
    bar_ms = 300_000 if timeframe == "5dk" else 3600_000
    candle_close_ts = tech["ts"] + bar_ms
    live_price = market_price if market_price and market_price > 0 else None
    live_move_pct = (live_price / entry - 1) * 100 if live_price else None
    stale = live_price is not None and not entry_low <= live_price <= entry_high
    direction_sign = 1 if direction == "LONG" else -1
    tp1_price = plan.get("tp1", entry)
    tp1_move_pct = direction_sign * (tp1_price - entry) / entry * 100
    tp2_move_pct = direction_sign * (plan["target"] - entry) / entry * 100
    stop_move_pct = direction_sign * (plan["stop"] - entry) / entry * 100
    rvol = float(tech.get("vr") or 0.0)
    rvol_change_pct = (rvol - 1.0) * 100
    min_rvol = (1.2 if tech.get("setup") == "PB" else
                cfg.get("range_bo_vol", 2.2) if tech.get("exception") else cfg.get("bo_vol", 1.5))
    lines = ["━━━━━━━━━━━━━━━━", f"🧭 COİN FIRSATI • {icon} {name}/USDT • {direction}",
             f"Kurulum: {entry_name} ({tech.get('setup', '?')}) • tarayıcı puanı {score_view:.1f}/10 ({quality}; kazanma olasılığı değildir)",
             f"Son kapanan {timeframe} mum: {tr_time(candle_close_ts, '%d.%m %H:%M')} TSİ • kapanış {fmt_price(entry)}",
             (f"OKX fiyatı {tr_time(market_ts, '%H:%M')} TSİ: {fmt_price(live_price)} ({live_move_pct:+.2f}% kapanıştan)"
              if live_price else "Tarama anı fiyatı alınamadı; planın güncelliği doğrulanamadı"),
             (f"OKX alış-satış farkı: %{spread_pct:.3f}" if spread_pct is not None else "OKX alış-satış farkı: veri yok"),
             (f"24s toplam hacim: ${volume_24h / 1_000_000:.1f}M (araştırma tabanı ${MIN_RESEARCH_VOL_USDT / 1_000_000:.0f}M; işlem tabanı ${MIN_VOL_USDT / 1_000_000:.0f}M)"
              if volume_24h is not None else "24s toplam hacim: veri yok"),
             f"Coin'e göre son 1 saatlik hacim: {rvol:.2f}x kendi 24s ortalaması ({rvol_change_pct:+.0f}%); kurulum eşiği {min_rvol:.2f}x",
             f"Giriş izleme aralığı: {fmt_price(entry_low)} – {fmt_price(entry_high)} (son kapanış ± {OPPORTUNITY_ENTRY_BAND_ATR:.2f} ATR; dışına taşarsa planı güncelle)",
             f"Stop seviyesi: {fmt_price(plan['stop'])}",
             f"TP1: {fmt_price(tp1_price)} ({tp1_move_pct:+.2f}% kaldıraçsız; ~{tp1_move_pct - FEE_ROUNDTRIP_PCT:+.2f}% masraf sonrası*)",
             f"TP2: {fmt_price(plan['target'])} ({tp2_move_pct:+.2f}% kaldıraçsız; {rr2:.2f}R; ~{tp2_move_pct - FEE_ROUNDTRIP_PCT:+.2f}% masraf sonrası*)",
             f"Stop hareketi: {stop_move_pct:.2f}% kaldıraçsız",
             f"Kurulum seviyesi: {setup_name} {fmt_price(setup_level)}",
             f"Koşullu ekleme alanı: {fmt_price(add_low)} – {fmt_price(add_high)}; yalnızca TP1 sonrası, retest teyidiyle. Zararda pozisyona ekleme varsayılmaz.",
             f"Destekler: {_format_levels(tech.get('levels'), 'support')}",
             f"Dirençler: {_format_levels(tech.get('levels'), 'resistance')}",
             (f"Borsa teyidi: {exchange_confirmation[0]}/{exchange_confirmation[1]} ikincil borsanın 24s yönü uyumlu"
              if exchange_confirmation[1] else "Borsa teyidi: yalnızca OKX verisi"),
             (f"Funding: {funding:+.4f}%" if funding is not None else "Funding: veri yok"),
             (f"OI değişimi: {oi_change:+.2f}% (yaklaşık son 3s)" if oi_change is not None else "OI değişimi: güncel karşılaştırma yok"),
             (f"5dk teyidi: aynı yönde {confirmation_5m['setup']} • puan {confirmation_5m['strength']:.1f}/10 • "
              f"mum kapanışı {fmt_price(confirmation_5m['price'])}" if confirmation_5m else "5dk teyidi yok"),
             correlation_info,
             "İndikatörler:"]
    if stale:
        lines.insert(6, "⚠️ GÜNCELLİK: OKX fiyatı giriş aralığının dışında; seviyeleri yeniden değerlendirmeden bu planı güncel giriş planı sayma.")
    lines.extend("• " + x for x in _indicator_lines(direction, tech, btc, timeframe, cfg))
    risk_tags = {"güvenlik", "regülasyon"}
    dangerous = any(set(n.get("tags", [])) & risk_tags and n.get("sent", 0) < 0 for n in headlines)
    risk_notes = []
    if event:
        when = tr_time(event["ts"], "%d.%m %H:%M")
        relation = "yakın zamanda gerçekleşti" if event["ts"] < int(time.time() * 1000) else "yaklaşıyor"
        risk_notes.append(f"⚠️ yüksek etkili ABD takvim olayı {relation}: {event.get('title', 'ABD verisi')} • {when} TSİ")
    if dangerous:
        risk_notes.append("⚠️ coin haberlerinde olumsuz güvenlik/regülasyon başlığı var")
    elif headlines:
        risk_notes.append("coinle eşleşen haber var; başlıkları kontrol et")
    if len(news_ok) < len(NEWS_FEEDS):
        risk_notes.append(f"haber kontrolü kısmi ({len(news_ok)}/{len(NEWS_FEEDS)} kaynak); risk dışlanamadı")
    if not calendar_ok:
        risk_notes.append("makro takvim alınamadı; olay riski kontrolü eksik")
    if not risk_notes:
        risk_notes.append("eşleşen başlık bulunmadı; bu, haber riskinin olmadığı anlamına gelmez")
    news_status = "; ".join(risk_notes)
    lines += [f"Haber riski: {news_status} • kaynak erişimi {len(news_ok)}/{len(NEWS_FEEDS)}"]
    if headlines:
        for item in headlines[:3]:
            tags = ", ".join(item.get("tags", [])) or "etiketlenmedi"
            link = item.get("link", "")
            lines.append(f"• {item['title']} — {item['src']}, {ago(item['ts'], int(time.time() * 1000))}; {tags}"
                         + (f"\n  {link}" if link.startswith("https://") else ""))
    wait_reasons = []
    if score_view < MIN_SCORE:
        wait_reasons.append(f"puan {score_view:.1f}/10, eşik {MIN_SCORE:.1f}")
    if volume_24h is None or volume_24h < MIN_VOL_USDT:
        wait_reasons.append("24s mutlak hacim işlem tabanının altında")
    if spread_pct is None or spread_pct > MAX_SPREAD_PCT:
        wait_reasons.append("alış-satış farkı/verisi uygun değil")
    if rvol < min_rvol:
        wait_reasons.append("coin'e göre hacim teyidi zayıf")
    if stale:
        wait_reasons.append("fiyat giriş aralığının dışında")
    if not confirmation_5m:
        wait_reasons.append("5dk teyidi yok")
    if not calendar_ok or len(news_ok) < len(NEWS_FEEDS):
        wait_reasons.append("haber/takvim kontrolü eksik")
    hard_risk = bool(event or dangerous)
    if event:
        wait_reasons.append("yüksek etkili takvim olayı var")
    if dangerous:
        wait_reasons.append("olumsuz güvenlik/regülasyon haberi var")
    if hard_risk:
        decision = "🔴 ŞİMDİLİK UYGUN DEĞİL"
    elif wait_reasons:
        decision = "🟡 BEKLE / İZLE"
    else:
        decision = "🟢 KOŞULLU DEĞERLENDİRİLEBİLİR"
    lines += [f"", f"Kısa değerlendirme: {decision}" + (" — " + "; ".join(wait_reasons) if wait_reasons else " — ana filtreler geçti; garanti değildir."),
              "*Masraf sonrası yüzde, kodun %0,12 gidiş-dönüş varsayımıyla yaklaşık hesaplanır; gerçek borsa ücreti/kayma değişebilir."]
    lines += ["", "Bu bir emir veya işlem talimatı değildir. Bot işlem açmaz; kararı ve işlemin yönetimini sen yaparsın."]
    return "\n".join(lines)


# ---------------------------- YARDIMCI / IZLEME LISTESI -----------------------
TREND_TR = {"up": "yükseliş", "down": "düşüş", "range": "yatay"}


def sg(x, d=1):
    """Isaretli sayi; -0.0 gibi gorunumleri engeller."""
    v = round(x, d)
    return f"{0:.{d}f}" if v == 0 else f"{v:+.{d}f}"


def reasons_for(c):
    """Coin neden takipte: teknik notlar + varsa OI teyidi."""
    r = list(c["n_tech"][:3]) + [x for x in c["n_der"] if "OI" in x][:1]
    return r[:4]


def missing_for(c):
    """Canli sinyal icin eksik kalanlar."""
    m = []
    gap = MIN_SCORE - c["total"]
    if gap > 0:
        m.append(f"skor {gap:.1f} puan eksik")
    if not any("OI" in x for x in c["n_der"]):
        m.append("OI teyidi yok")
    if c["parts"]["rejim"] < 0:
        m.append("BTC trendine ters")
    if c["n_dev"]:
        m.append("itiraz: " + c["n_dev"][0])
    if c.get("confirm_5m") is not True:
        m.append("5dk teyidi: " + c.get("confirm_5m_why", "aday ilk 24 içinde değil; teyit edilmedi"))
    st = c["status"].split(": ", 1)[-1]
    if c["status"].startswith("veto") or any(k in st for k in ("takvim", "limit")):
        m.append(st)
    return m[:4]


def score_drop(old_parts, new_parts):
    """Son saatte skoru en cok dusuren bilesenler."""
    diffs = sorted(((new_parts.get(k, 0) - old_parts.get(k, 0), k) for k in new_parts), key=lambda x: x[0])
    worst = [f"{k} {d:+.1f}" for d, k in diffs[:2] if d < -0.2]
    return " (bu saatte düşenler: " + ", ".join(worst) + ")" if worst else ""


def update_watch(state, cands, skip, new_live, universe_set, now_ms):
    """Izleme listesini gunceller. Donus: bu saatte listeden cikanlar ve nedenleri."""
    watch = state["watch"]
    by_key = {f"{c['name']}|{c['tech']['dir']}": c for c in cands}
    by_name = {c["name"]: c for c in cands}
    live_names = {s["name"] for s, _ in new_live}
    exits = []
    for key in list(watch):
        w = watch[key]
        name, d = key.split("|")
        c = by_key.get(key)
        why = None
        if c is not None and name in live_names:
            why = f"✅ tetiklendi: skor {c['total']:.1f} ile canlı sinyale dönüştü (ayrı kart gönderildi)"
        elif c is None:
            other = by_name.get(name)
            if other is not None:
                why = f"yön değişti ({d} → {other['tech']['dir']}), eski kurulum geçersiz"
            elif name not in universe_set:
                why = "evrenden çıktı (24s hacim eşiğin altına düştü)"
            else:
                why = "kurulum bozuldu: " + skip.get(name, "bu saat taramaya girmedi")
        elif c["total"] < WATCH_OUT:
            why = (f"skor {w['last_score']:.1f} → {c['total']:.1f} (çıkış eşiği {WATCH_OUT:.1f})"
                   + score_drop(w.get("parts", {}), c["parts"])
                   + (". Şu an: " + "; ".join(c["n_tech"][:2]) if c["n_tech"] else ""))
        elif now_ms - w["since"] > WATCH_MAX_H * 3600_000:
            why = f"{WATCH_MAX_H} saatte tetiklenmedi (zaman aşımı), skor {c['total']:.1f}"
        if why:
            exits.append({"name": name, "dir": d, "why": why,
                          "hours": (now_ms - w["since"]) // 3600_000, "ts": now_ms})
            del watch[key]
        else:
            w.update(last_score=round(c["total"], 2), parts={k: round(v, 2) for k, v in c["parts"].items()},
                     reasons=reasons_for(c), missing=missing_for(c))
    for key, c in by_key.items():
        if key not in watch and c["total"] >= WATCH_IN and c["status"] != "canlı":
            watch[key] = {"since": now_ms, "entry_score": round(c["total"], 2),
                          "last_score": round(c["total"], 2),
                          "parts": {k: round(v, 2) for k, v in c["parts"].items()},
                          "reasons": reasons_for(c), "missing": missing_for(c)}
    return exits



# --------------------------------- ANA AKIS ----------------------------------
def run():
    now_ms = int(time.time() * 1000)
    now_tr = datetime.now(TR_TZ)
    state = load_state()

    okx_t = fetch_okx_tickers()
    market_ts = int(time.time() * 1000)
    others = {}
    for name, fn in (("bitget", fetch_bitget), ("hyperliquid", fetch_hyperliquid)):
        try:
            others[name] = fn()
        except Exception as e:
            print(f"{name} alinamadi: {e}")
    oi_now = safe(fetch_okx_oi, default={})

    # 1) acik sinyalleri guncelle
    update_open(state, now_ms)

    # 2) evren
    def total_vol(n):
        return okx_t[n]["vol"] + sum(o[n]["vol"] for o in others.values() if n in o)
    raw_names = [n for n in okx_t if n not in EXCLUDE]
    volume_names = [n for n in raw_names if total_vol(n) >= MIN_RESEARCH_VOL_USDT]
    cats = safe(fetch_okx_categories)
    if not isinstance(cats, dict) or not cats:
        raise RuntimeError("OKX enstrüman türü verisi alınamadı; kripto evreni doğrulanmadan tarama durduruldu")
    crypto_names = [n for n in volume_names if not is_non_crypto(n, cats)]  # yalnizca kripto
    names = [n for n in crypto_names if okx_t[n]["spread"] is not None
             and 0 <= okx_t[n]["spread"] <= MAX_SPREAD_PCT]
    names.sort(key=total_vol, reverse=True)
    universe = names[:TOP_N]
    sane = {}
    for n in universe:       # borsalar 24s degisimde ciddi ayriliyorsa veri supheli (ornek: -%55 hatalari)
        oth = [o[n]["chg24"] for o in others.values() if n in o]
        med = statistics.median(oth) if oth else None
        sane[n] = med is None or abs(okx_t[n]["chg24"] - med) <= MAX_CHG_DISAGREE

    # 3) BTC rejimi
    btc = None
    try:
        b1 = get_candles("BTC-USDT-SWAP", "1H", 300)
        b4 = resample(b1, 4 * 3600_000)
        bd = get_candles("BTC-USDT-SWAP", "1D", 100)
        c1, c4 = [c["c"] for c in b1], [c["c"] for c in b4]
        ts4, tsd = trend_state(b4), trend_state(bd)
        btc = {"up": ema(c4, 20)[-1] > ema(c4, 50)[-1], "up1": ema(c1, 20)[-1] > ema(c1, 50)[-1],
               "atr_pct": atr_abs(b1) / c1[-1] * 100, "rsi": rsi(c1) or 50, "price": c1[-1],
               "t": ts4["dir"], "h": tsd["dir"], "adx": ts4.get("adx")}
    except Exception as e:
        print(f"BTC rejimi alinamadi: {e}")
    if btc is None or not b1:
        raise RuntimeError("BTC rejimi alınamadı; piyasa yönü doğrulanmadan fırsat taraması durduruldu")
    if len(bd) < 55:
        raise RuntimeError("BTC günlük rejimi için yeterli kapanmış mum yok; fırsat taraması durduruldu")
    if now_ms - (b1[-1]["ts"] + 3600_000) > MAX_HOURLY_CANDLE_AGE_MIN * 60_000:
        raise RuntimeError("BTC saatlik mum verisi eski; güvenli tarama için güncel mum bekleniyor")
    bt_f = [o["BTC"]["funding"] for o in others.values() if "BTC" in o and o["BTC"].get("funding") is not None]
    btc_fund = statistics.median(bt_f) if bt_f else None
    prev_btc_oi = state["oi"].get("BTC")
    btc_oi_chg = ((oi_now["BTC"] / prev_btc_oi["v"] - 1) * 100
                  if "BTC" in oi_now and prev_btc_oi and now_ms - prev_btc_oi["ts"] < 3 * 3600_000 else None)

    # 4) haber, takvim, duygu
    news, news_ok = safe(fetch_news, now_ms, set(universe) | {"BTC", "ETH"}, default=([], []))
    events = safe(fetch_events, now_ms)
    blocked = None
    for e in events or []:
        dt_min = (e["ts"] - now_ms) / 60000
        if -EVENT_BLOCK_AFTER_MIN <= dt_min <= EVENT_BLOCK_BEFORE_MIN:
            blocked = e
            break

    # 5) adaylar
    open_names = {s["name"] for s in state["signals"] if s["status"] == "open"}
    recent = {s["name"] for s in state["signals"] if now_ms - s["ts"] < COOLDOWN_H * 3600_000}
    cands, skip, n_deep = [], {}, 0
    # Fırsat taraması, kâğıt günlüğündeki açık/son işlemlerden bağımsız çalışır.
    eligible = [n for n in universe if sane.get(n, True)]
    c1_map = fetch_many([okx_t[n]["inst"] for n in eligible], "1H", limit=300)
    stage1 = []
    for n in universe:
        if not sane.get(n, True):
            skip[n] = "borsalar arası veri uyuşmazlığı"
            continue
        c1 = c1_map.get(okx_t[n]["inst"])
        if c1 is None or isinstance(c1, Exception):
            print(f"{n} atlandi: {c1}")
            skip[n] = "veri alınamadı"
            continue
        if len(c1) < 150:
            skip[n] = "mum verisi yetersiz"
            continue
        if now_ms - (c1[-1]["ts"] + 3600_000) > MAX_HOURLY_CANDLE_AGE_MIN * 60_000:
            skip[n] = "saatlik mum verisi eski"
            continue
        why = prefilter(c1, btc)
        if why:
            skip[n] = why
            continue
        stage1.append(n)
    n_deep = len(stage1)
    d_map = fetch_many([okx_t[n]["inst"] for n in stage1], "1D", limit=100)
    for n in stage1:
        c1 = c1_map[okx_t[n]["inst"]]
        cd = d_map.get(okx_t[n]["inst"])
        if cd is None or isinstance(cd, Exception):
            cd = []
        tech, why = find_setup(n, c1, resample(c1, 4 * 3600_000), cd, btc, CFG_H)
        if not tech:
            skip[n] = why
            continue
        tech["zones"] = levels_to_zones(tech["levels"], tech["price"])
        if tech["atr_pct"] > MAX_ATR_PCT_1H:
            skip[n] = f"aşırı oynak (1s ATR %{tech['atr_pct']:.1f})"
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
                      "volume_24h": total_vol(n),
                      "mult": mult, "src": 1 + len(listed[1:]), "confirm": n_confirm,
                      "funding": funding, "oi_chg": oi_chg, "status": "",
                      "n_tech": tech["notes"], "n_der": d_notes, "n_reg": r_notes, "n_news": nw_notes,
                      "n_dev": objections, "rel_news": rel_news, "news_flag": nflag,
                      "parts": {"teknik": tech["strength"], "türev": d_score, "rejim": r_score,
                                "haber": nw_score, "itiraz": -pen}})
    cands.sort(key=lambda c: c["total"], reverse=True)

    # Sadece yüksek sıralı adayları daha kısa zaman diliminde teyit et.
    confirm_candidates = [c for c in cands if c["total"] >= SHADOW_MIN_SCORE][:OPPORTUNITY_CONFIRM_CANDIDATES]
    c5_map = fetch_many([c["inst"] for c in confirm_candidates], "5m", limit=300)
    for c in confirm_candidates:
        confirm5, confirm5_why = confirm_candidate_5m(
            c["name"], c["tech"], c5_map.get(c["inst"]), c1_map[c["inst"]],
            {"t": btc["t"], "h": btc["h"]})
        c["confirm_5m"] = confirm5 is not None
        c["confirm_5m_data"] = confirm5
        c["confirm_5m_why"] = confirm5_why

    # 30 günlük ortak günlük getirilerle mevcut açık pozisyonlara korelasyon bak.
    open_live_sigs = [s for s in state["signals"] if s["status"] == "open" and s.get("live")]
    corr_daily = dict(d_map)
    missing_open = list({
        s["inst"] for s in open_live_sigs
        if not isinstance(corr_daily.get(s["inst"]), list)
        or len(corr_daily[s["inst"]]) < CORRELATION_MIN_DAYS + 1
    })
    if missing_open:
        corr_daily.update(fetch_many(missing_open, "1D", limit=100))

    def correlation_exposure(candidate, plan):
        positions = open_live_sigs + [sig for sig, _ in new_live]
        peers, unknown = [], []
        for position in positions:
            if position["name"] == candidate["name"] or position["dir"] != candidate["tech"]["dir"]:
                continue
            corr = daily_return_correlation(corr_daily.get(candidate["inst"]), corr_daily.get(position["inst"]))
            if corr is None:
                unknown.append(position["name"])
            elif corr >= CORRELATION_THRESHOLD:
                peers.append((position, corr))
        existing_pct = sum(float(position.get("risk", 0)) for position, _ in peers) / BALANCE * 100
        proposed_pct = existing_pct + float(plan.get("risk", 0)) / BALANCE * 100
        peer_text = ", ".join(f"{p['name']} r={corr:.2f}" for p, corr in peers)
        if peers:
            note = (f"Korelasyon grubu: {peer_text}; bu adayla toplam risk %{proposed_pct:.2f} "
                    f"(tavan %{MAX_CORRELATED_RISK_PCT:.1f})")
        elif unknown:
            note = "Korelasyon teyidi yetersiz: " + ", ".join(sorted(set(unknown)))
        else:
            note = "Son 30 günde yüksek korelasyonlu açık aynı yön pozisyonu yok"
        return proposed_pct, peers, unknown, note

    # 6) risk yoneticisi + kayit
    live_open = sum(1 for s in state["signals"] if s["status"] == "open" and s["live"])
    today0 = now_tr.replace(hour=0, minute=0, second=0, microsecond=0).timestamp() * 1000
    day_r = sum(s["r_net"] for s in state["signals"]
                if s["status"] == "closed" and s["live"] and s.get("closed_ts", 0) >= today0)
    paused = day_r <= DAILY_LOSS_LIMIT_R
    pause_why = "günlük zarar limiti doldu"
    closed_live = sorted((s for s in state["signals"] if s["status"] == "closed" and s["live"]),
                         key=lambda s: s.get("closed_ts", 0))
    last_n = closed_live[-LOSS_STREAK_PAUSE:]
    if (len(last_n) == LOSS_STREAK_PAUSE and all(s["r_net"] < 0 for s in last_n)
            and now_ms - last_n[-1].get("closed_ts", 0) < LOSS_STREAK_PAUSE_H * 3600_000):
        paused, pause_why = True, f"art arda {LOSS_STREAK_PAUSE} stop: {LOSS_STREAK_PAUSE_H} saat mola"

    def same_dir(d):
        return sum(1 for s in state["signals"] if s["status"] == "open" and s["live"] and s["dir"] == d)
    dd_mult = 0.5 if day_r <= DAILY_LOSS_LIMIT_R / 2 else 1.0   # kayiptaysa risk kucult
    new_live, new_shadow = [], 0
    opportunity_plans = []
    for c in cands:
        if c["total"] < SHADOW_MIN_SCORE:
            c["status"] = "skor düşük"
            continue
        conf10 = max(0.0, min(10.0, c["total"]))
        conf_mult = 0.6 if c["total"] < 6.0 else 0.8 if c["total"] < 7.5 else 1.0
        plan, veto = agent_risk(c["tech"], c["mult"] * conf_mult * dd_mult, c["pen"])
        if plan is None:
            c["status"] = f"veto: {veto}"
            continue
        corr_pct, corr_peers, corr_unknown, corr_note = correlation_exposure(c, plan)
        c["correlation_note"] = corr_note
        why = None
        if c["total"] < MIN_SCORE:
            why = "skor eşiğin altında"
        elif blocked:
            why = "veri takvimi nedeniyle bekletiliyor"
        elif c.get("confirm_5m") is not True:
            why = "5dk yön teyidi yok"
        elif corr_unknown:
            why = "açık aynı yön pozisyonlarıyla korelasyon ölçülemedi"
        elif corr_pct > MAX_CORRELATED_RISK_PCT:
            why = f"korelasyonlu pozisyonlarla toplam risk %{corr_pct:.2f} tavanı aşıyor"
        elif paused:
            why = pause_why
        elif live_open + len(new_live) >= MAX_OPEN or len(new_live) >= MAX_NEW_PER_RUN:
            why = "açık sinyal limiti dolu"
        elif same_dir(c["tech"]["dir"]) >= MAX_SAME_DIR:
            why = f"aynı yönde {MAX_SAME_DIR} açık işlem var (korelasyon limiti)"
        want_live = why is None
        if c.get("confirm_5m") and len(opportunity_plans) < OPPORTUNITY_MAX_PER_RUN:
            opportunity_plans.append((c, plan))
        # Telegram fırsatı gösterilir; kâğıt günlüğünde aynı coin için açık
        # işlem veya bekleme süresi varsa ikinci bir simüle kayıt oluşturulmaz.
        if c["name"] in open_names or c["name"] in recent:
            c["status"] = "fırsat gösterildi (kâğıt kaydı atlandı: açık/bekleme)"
            continue
        if not want_live and new_shadow >= MAX_SHADOW_PER_RUN:
            c["status"] = why
            continue
        sig = {"name": c["name"], "inst": c["inst"], "dir": c["tech"]["dir"], "ts": now_ms,
               "bar_ts": c["tech"]["ts"], "score": round(c["total"], 2), "conf": round(conf10, 1),
               "live": want_live, "status": "open", "src": c["src"], "confirm": c["confirm"],
               "mode": "hourly",
               "journal": {"timeframe": "1H", "regime": (
                               "bullish" if btc and btc["up"] else "bearish" if btc else "unknown"),
                           "zones": c["tech"]["zones"],
                           "indicators": {"rsi_1h": c["tech"]["rsi"],
                                          "atr_pct_1h": round(c["tech"]["atr_pct"], 4),
                                          "volume_ratio": round(c["tech"]["vr"], 3),
                                          "breakout": c["tech"]["brk"], "setup": c["tech"]["setup"],
                                           "t_dir": c["tech"]["t_dir"], "h_dir": c["tech"]["h_dir"],
                                           "adx_4h": c["tech"]["adx"], "rr2": c["tech"]["rr2"],
                                          "btc_trend_4h": btc["up"] if btc else None,
                                          "btc_trend_1h": btc["up1"] if btc else None,
                                          "btc_atr_pct_1h": round(btc["atr_pct"], 4) if btc else None,
                                          "btc_funding_pct": btc_fund,
                                          "btc_oi_change_pct": btc_oi_chg},
                           "score_components": c["parts"],
                           "reasons": {"technical": list(c["n_tech"]), "derivatives": list(c["n_der"]),
                                       "regime": list(c["n_reg"]), "news": list(c["n_news"]),
                                       "risk_objections": list(c["n_dev"])}}, **plan}
        state["signals"].append(sig)
        if want_live:
            c["status"] = "canlı"
            new_live.append((sig, c))
        else:
            c["status"] = f"gölge (ölçüm): {why}"
            new_shadow += 1

    # 6b) izleme listesi: giren/cikan + nedenleri
    exits = update_watch(state, cands, skip, new_live, set(universe), now_ms)
    state["watch_exits"] = exits

    # 7) OI hafizasi + tarama kaydi
    for n, v in oi_now.items():
        state["oi"][n] = {"v": v, "ts": now_ms}
    log = state["runlog"]
    log.append({"ts": now_ms, "u": len(universe), "c": len(cands), "l": len(new_live), "s": new_shadow})
    state["runlog"] = [r for r in log if now_ms - r["ts"] < 24 * 3600_000]

    # Bildirim akışı coin bazlı fırsat kartlarından oluşur; toplu saatlik bülten yok.
    seen_opp = state.setdefault("opportunity_seen", {})
    if not isinstance(seen_opp, dict):
        seen_opp = state["opportunity_seen"] = {}
    sent_opportunities = 0
    for c, plan in opportunity_plans:
        tech = c["tech"]
        key = f"hourly|{c['name']}|{tech['dir']}|{tech['setup']}"
        if now_ms - seen_opp.get(key, 0) < 50 * 60_000:
            continue
        send_telegram(opportunity_message(c["name"], tech["dir"], plan, tech,
                                          okx_t[c["name"]]["last"], market_ts,
                                          okx_t[c["name"]]["spread"], c["rel_news"], news_ok,
                                          _relevant_macro_event(events, now_ms), events is not None,
                                          btc, c["total"], "1s", CFG_H,
                                          (c["confirm"], c["src"] - 1), c["funding"], c["oi_chg"],
                                          c["volume_24h"],
                                          c["confirm_5m_data"],
                                          c.get("correlation_note", "Korelasyon teyidi henüz hesaplanmadı")))
        seen_opp[key] = now_ms
        sent_opportunities += 1
    if sent_opportunities == 0:
        repeat_note = (f"5dk teyidini geçen plan: {len(opportunity_plans)}; varsa yakın zamanda bildirilmiş olabilir."
                       if opportunity_plans else "5dk teyidi ve diğer filtreleri geçen yeni plan bulunmadı.")
        send_telegram(f"🔎 Tarama tamamlandı — bu turda bildirilecek yeni fırsat yok.\n"
                      f"OKX sembol: {len(raw_names)} • hacim tabanı geçen: {len(volume_names)}"
                      f" • kripto: {len(crypto_names)} • spread filtresi geçen: {len(names)}"
                      f" • ayrıntılı tarama: {len(universe)} • kurulum adayı: {len(cands)}\n{repeat_note}")
    state["opportunity_seen"] = {k: ts for k, ts in seen_opp.items() if now_ms - ts < 48 * 3600_000}

    save_state(state)
    print(f"Bitti. evren={len(universe)} fırsat={len(opportunity_plans)} aday={len(cands)} canli={len(new_live)} golge={new_shadow} "
          f"derin={n_deep} takip={len(state['watch'])} cikan={len(exits)} haber={len(news)} btc={'yukari' if btc and btc['up'] else 'asagi' if btc else '?'}")


def write_dash():
    try:
        dashboard.write_dashboard(STATE_PATH, "docs/index.html")
    except Exception as e:
        print(f"panel yazilamadi: {e}")


def main():
    try:
        run()
        write_dash()
    except Exception as e:
        print(f"HATA: {type(e).__name__}: {e}")
        try:
            st = load_state()
            can_save_error_ts = True
        except Exception as state_error:
            print(f"Durum kaydi korunuyor; hata zaman damgasi yazilamadi: {state_error}")
            st = {"last_error_ts": 0}
            can_save_error_ts = False
        if time.time() - st.get("last_error_ts", 0) > 6 * 3600:   # hata spami olmasin
            try:
                send_telegram(f"⚠️ Tarama hatası: {type(e).__name__}: {e}")
                if can_save_error_ts:
                    st["last_error_ts"] = time.time()
                    save_state(st)
            except Exception:
                pass
        sys.exit(1)


if __name__ == "__main__":
    main()

