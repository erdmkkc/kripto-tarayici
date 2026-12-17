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
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from trade_metrics import summarize as summarize_trades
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
MIN_VOL_USDT = 8_000_000       # borsalar toplami 24s hacim alt siniri; evreni olcumlu genisletir
MAX_ATR_PCT_1H = 3.0           # asiri oynak filtresi
VOL_SPIKE_MIN = 1.8            # son saat hacmi / onceki 24s ortalamasi
MIN_SCORE = 6.0                # canli sinyal esigi (yeni motor olcegi: 0-10)
SHADOW_MIN_SCORE = 4.5         # "golge" (sadece olcum) sinyal esigi
MAX_SHADOW_PER_RUN = 3
COOLDOWN_H = 6                 # ayni coin icin yeni sinyal bekleme suresi

STOP_ATR = 1.5                 # stop mesafesi = 1.5 x ATR(1s)
TARGET_R = 2.0                 # hedef = 2R
EXPIRY_H = 36                  # sinyal bu surede sonuclanmazsa kapatilir
FEE_ROUNDTRIP_PCT = 0.12       # komisyon + kayma tahmini (giris+cikis), notional %'si

DAILY_REPORT_HOUR_TR = 9
EXCLUDE = {"USDC", "DAI", "TUSD", "FDUSD", "USDE", "USDG"}
BULLETIN = os.environ.get("BULLETIN", "1") == "1"   # 1: her saat detayli bulten
GEMINI_KEY = os.environ.get("GEMINI_API_KEY") or None   # opsiyonel, ucretsiz: bas analist yorumu
# Gemini model is resolved from the models enabled for the configured API key.
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "").strip()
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
WATCH_SHOW = 6                 # bultende en fazla kac satir

# ---- ek guvenlik
MAX_SAME_DIR = 2               # ayni yonde en fazla acik canli sinyal (altcoinler korele)
LOSS_STREAK_PAUSE = 999        # TEST SURECI: kapali (eski deger 3)
LOSS_STREAK_PAUSE_H = 6
MOVER_MIN_VOL = 20_000_000     # "en cok yukselen/dusen" listesi icin hacim tabani
MAX_CHG_DISAGREE = 15.0        # borsalar arasi 24s degisim farki (puan) bunu asarsa veri supheli

# ---- scalp (MODE=scalp ile calisir, ayri durum dosyasi)
MODE = os.environ.get("MODE", "hourly")                      # hourly | scalp
SCALP_STATE_PATH = os.environ.get("SCALP_STATE_PATH", "data/scalp_state.json")
SCALP_LOOP_MIN = int(os.environ.get("SCALP_LOOP_MIN", "0"))  # >0: is icinde dakikada bir tara
SCALP_TOP_N = 80
SCALP_MIN_VOL = 30_000_000     # OKX 24s hacim tabani; spread/trend teyitleri korunur
SCALP_MAX_SPREAD_PCT = 0.03    # alis-satis farki tavani (%)
SCALP_VOL_SPIKE = 2.0          # 5dk hacim / onceki 20 mum ortalamasi
SCALP_BREAK_BARS = 20          # kirilim penceresi (5dk mum)
SCALP_STOP_ATR = 1.2
SCALP_MIN_STOP_PCT = 0.30      # stop mesafesi en az %0.30 (komisyon payini sinirlar)
SCALP_TARGET_R = 1.5
SCALP_EXPIRY_MIN = 90          # zaman stopu
SCALP_FEE_PCT = 0.10           # giris+cikis komisyon + kayma tahmini (%)
SCALP_RISK_PCT = 0.5           # scalp basina bakiye riski (%)
SCALP_MAX_OPEN = 2
SCALP_COOLDOWN_MIN = 30
SCALP_DAILY_LOSS_R = -1000.0   # TEST SURECI: kapali (eski deger -2.0)
SCALP_MAX_ATR_PCT = 1.0        # 5dk ATR bunu asarsa (haber patlamasi) girme
SCALP_NEWS_MAX_AGE_H = 3       # scalp akisi yalnızca son 3 saatin haberini uyarir
SCALP_NEWS_ALERT_MAX = 5

# ---- strateji motoru (engine.py): trend + destek/direnc + kademeli cikis
CFG_H = {"look": 24, "min_stop_atr": 0.8, "max_stop_atr": 2.5, "min_rr2": 1.8, "max_rr2": 3.5,
         "min_strength": 3.5, "bo_vol": 1.5, "range_bo_vol": 2.2}
CFG_SCALP = {"look": 20, "min_stop_atr": 1.0, "max_stop_atr": 3.0, "min_stop_pct": 0.30, "min_rr2": 1.8,
             "max_rr2": 3.0, "min_strength": 4.5, "bo_vol": 2.0, "range_bo_vol": 2.5}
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


def support_resistance(c1, c4, price, atr1=None, atr4=None):
    """Nearest confirmed swing zones from closed 1h and 4h candles."""
    points = []
    for label, candles, atr in (("1H", c1, atr1), ("4H", c4, atr4)):
        if not candles or len(candles) < 7:
            continue
        width = max((atr or 0) * 0.25, price * 0.001)
        for i in range(2, len(candles) - 2):
            c = candles[i]
            older, newer = candles[i - 2:i], candles[i + 1:i + 3]
            if c["l"] < min(x["l"] for x in older + newer):
                points.append({"price": c["l"], "kind": "support", "tf": label,
                               "age_bars": len(candles) - 1 - i, "width": width})
            if c["h"] > max(x["h"] for x in older + newer):
                points.append({"price": c["h"], "kind": "resistance", "tf": label,
                               "age_bars": len(candles) - 1 - i, "width": width})

    zones = []
    for kind in ("support", "resistance"):
        candidates = sorted((p for p in points if p["kind"] == kind), key=lambda p: p["price"])
        clusters = []
        for point in candidates:
            if clusters and point["price"] - clusters[-1]["high"] <= max(point["width"], clusters[-1]["width"]):
                z = clusters[-1]
                z["prices"].append(point["price"])
                z["high"] = max(z["high"], point["price"])
                z["low"] = min(z["low"], point["price"])
                z["width"] = max(z["width"], point["width"])
                z["tfs"].add(point["tf"])
                z["age_bars"] = min(z["age_bars"], point["age_bars"])
            else:
                clusters.append({"low": point["price"], "high": point["price"],
                                 "prices": [point["price"]], "width": point["width"],
                                 "tfs": {point["tf"]}, "age_bars": point["age_bars"]})
        for z in clusters:
            prices = z.pop("prices")
            z["level"] = sum(prices) / len(prices)
            z["strength"] = round(len(prices) + 0.75 * (len(z["tfs"]) - 1), 2)
            z["tfs"] = "+".join(sorted(z["tfs"]))
            z["kind"] = kind
            if (kind == "support" and z["level"] < price) or (kind == "resistance" and z["level"] > price):
                z["distance_pct"] = abs(price - z["level"]) / price * 100
                zones.append(z)
    nearest = {}
    for kind in ("support", "resistance"):
        same = [z for z in zones if z["kind"] == kind]
        if same:
            nearest[kind] = min(same, key=lambda z: abs(z["level"] - price))
    return nearest


def zone_text(zones):
    parts = []
    for kind, label in (("support", "Destek"), ("resistance", "Direnç")):
        z = zones.get(kind)
        if z:
            parts.append(f"{label} {fmt_price(z['low'])}-{fmt_price(z['high'])} "
                         f"({z['tfs']}, %{z['distance_pct']:.2f} uzak)")
    return " • ".join(parts) if parts else "yakın doğrulanmış swing bölgesi bulunamadı"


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
            items.append({"key": key, "src": src, "title": title, "ts": ts, "sent": sent, "tags": tags,
                          "coins": sorted(coins_in(title, names))})
    items.sort(key=lambda x: x["ts"], reverse=True)
    return items, ok


def fetch_events(now_ms):
    out = []
    # The provider exposes thisweek; nextweek returns 404 and is not a valid
    # endpoint. This feed itself includes all events in the current week.
    try:
        d = _fetch("https://nfs.faireconomy.media/ff_calendar_thisweek.json", retries=2)
    except Exception as e:
        print(f"takvim (thisweek) alinamadi: {e}")
        return out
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
        # Model availability changes and can differ by API key. Ask the API
        # which generateContent models this key can actually use.
        models_url = "https://generativelanguage.googleapis.com/v1beta/models?" + urllib.parse.urlencode({"key": GEMINI_KEY})
        available = _fetch(models_url, retries=2).get("models", [])
        usable = [m for m in available if "generateContent" in m.get("supportedGenerationMethods", [])]
        preferred = next((m for m in usable if m.get("name", "").rsplit("/", 1)[-1] == GEMINI_MODEL), None)
        candidates = [m for m in usable if "flash" in m.get("name", "").lower()
                      and not any(x in m.get("name", "").lower() for x in ("audio", "image", "embedding", "live"))]
        model = preferred or (sorted(candidates, key=lambda m: m.get("name", ""))[-1] if candidates else None)
        if not model:
            print("Gemini: bu API anahtariyla generateContent destekleyen Flash modeli bulunamadi")
            return None
        model_name = model["name"].rsplit("/", 1)[-1]
        url = (f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}"
               f":generateContent?" + urllib.parse.urlencode({"key": GEMINI_KEY}))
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
    zones = support_resistance(c1, c4, cl[-1], a, atr_abs(c4))
    for kind, label in (("support", "destek"), ("resistance", "direnç")):
        z = zones.get(kind)
        if z:
            notes.append(f"yakın {label} bölgesi {fmt_price(z['low'])}-{fmt_price(z['high'])} "
                         f"({z['tfs']}, güç {z['strength']:.1f}, %{z['distance_pct']:.2f} uzak)")
    return {"dir": direction, "strength": abs(L - S), "vr": vr, "chg1": chg1, "chg4": chg4,
            "rsi": rsi(cl), "atr": a, "atr_pct": a / cl[-1] * 100, "price": cl[-1],
            "brk": brk, "zones": zones, "notes": notes, "ts": last["ts"]}


def quick_gate(c1):
    """agent_technical'in hacim/kirilim kapisinin aynisi; 4s mum cekmeden once ucuz on eleme."""
    if len(c1) < 55:
        return False
    prev = c1[-25:-1]
    avg = sum(c["qv"] for c in prev) / len(prev)
    vr = c1[-1]["qv"] / avg if avg > 0 else 0
    hi, lo = max(c["h"] for c in prev), min(c["l"] for c in prev)
    return vr >= VOL_SPIKE_MIN or c1[-1]["c"] > hi or c1[-1]["c"] < lo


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


def notify_tp1(state, tag=""):
    """TP1 vurulan CANLI sinyaller icin tek seferlik uyari (yari kapat, stop'u girise cek)."""
    sent = False
    for s in state["signals"]:
        if s["status"] == "open" and s.get("tp1_hit") and not s.get("tp1_notified") and s.get("live"):
            send_telegram(f"🎯{tag} TP1 vuruldu: {s['name']} {s['dir']}. Pozisyonun YARISINI kapat ve stop'u "
                          f"girişe ({fmt_price(s['entry'])}) çek. Kalan yarı TP2 {fmt_price(s['target'])} hedefinde.")
            s["tp1_notified"] = True
            sent = True
    return sent


def stats(sigs):
    result = summarize_trades(sigs)
    if not result["trades"]:
        return None
    # Keep legacy keys consumed by existing Telegram text.
    result.update(n=result["trades"], win=result["win_rate_pct"],
                  avg_r=result["expectancy_r"], tot_r=result["net_r"])
    return result


def stat_line(label, st):
    if not st:
        return f"{label}: henüz sonuçlanan yok"
    pf = "∞" if st["profit_factor"] == "infinite" else (
        "—" if st["profit_factor"] is None else f"{st['profit_factor']:.2f}")
    return (f"{label}: {st['n']} işlem, kazanma %{st['win']:.0f}, "
            f"beklenti {st['avg_r']:+.2f}R, toplam {st['tot_r']:+.1f}R, "
            f"ort. kazanç/kayıp {st['avg_win_r']:+.2f}/{st['avg_loss_r']:+.2f}R, "
            f"PF {pf}, max düşüş {st['max_drawdown_r']:.1f}R (komisyon sonrası)")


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
    s.setdefault("last_report", "")
    s.setdefault("last_error_ts", 0)
    s.setdefault("runlog", [])
    s.setdefault("watch", {})
    s.setdefault("watch_exits", [])
    s.setdefault("news_seen", {})
    s.setdefault("universe_prev", [])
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


def conf_label(c10):
    return "Yüksek" if c10 >= 7 else "Orta" if c10 >= 5.5 else "Düşük-Orta"


def signal_message(sig, c, ctx):
    long = sig["dir"] == "LONG"
    emoji = "🟢" if long else "🔴"
    rr2 = sig.get("rr2", TARGET_R)
    gain = sig["risk"] * (0.5 + 0.5 * rr2)
    chase = sig["entry"] + (0.25 if long else -0.25) * sig["atr"]
    expiry = tr_time(sig["ts"] + EXPIRY_H * 3600_000, "%d.%m %H:%M")
    t = ["━━━━━━━━━━━━━━━",
         f"{emoji} {sig['dir']} — {sig['name']}/USDT",
         f"Güven: {conf_label(sig['conf'])} ({sig['conf']:.1f}/10) • bu bir olasılık değil, modelin iç puanıdır",
         "━━━━━━━━━━━━━━━",
         "📍 İŞLEM PLANI",
         f"Giriş: {fmt_price(sig['entry'])}  (fiyat {fmt_price(chase)} {'üstüne' if long else 'altına'} geçtiyse GİRME)",
         f"Stop-loss: {fmt_price(sig['stop'])}  (%{sig['stop_pct']:.2f} uzakta)",
         f"TP1: {fmt_price(sig.get('tp1', sig['entry']))}  (1R) → pozisyonun YARISINI kapat, stop'u girişe çek",
         f"TP2: {fmt_price(sig['target'])}  ({rr2:.1f}R) → kalan yarı",
         "Destek/direnç (1 saat+4 saat swing): " + zone_text(c["tech"].get("zones", {})),
         f"Kaldıraç {LEVERAGE}x • Marjin {sig['margin']:.0f}$ (bakiyenin %{sig['margin'] / BALANCE * 100:.1f}'i) • Pozisyon {sig['notional']:.0f}$",
         f"Stop olursa ≈ -{sig['risk']:.1f}$ • Hedefe giderse ≈ +{gain:.1f}$ (komisyon öncesi)",
         f"Komisyon payı ≈ {sig['fee_r']:.2f}R → net risk/getiri ≈ 1 : {(0.5 + 0.5 * rr2 - sig['fee_r']) / (1 + sig['fee_r']):.1f}",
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
          f"6) Take-profit emirleri (reduce-only): TP1 {fmt_price(sig.get('tp1', sig['entry']))} için pozisyonun %50'si, "
          f"TP2 {fmt_price(sig['target'])} için kalan %50. TP1 dolunca stop'u girişe ({fmt_price(sig['entry'])}) çek.",
          f"7) Hedef/stop olmazsa {expiry} (TSİ) civarında elle kapat.",
          "8) Stop'u uzaklaştırma, pozisyona ekleme yapma. Sonuç otomatik takip edilir, kapanınca haber veririm.",
          "", "Yatırım tavsiyesi değildir; kâğıt üzerinde test aşamasındadır."]
    return "\n".join(t)


# ---------------------------- YARDIMCI / IZLEME LISTESI -----------------------
TREND_TR = {"up": "yükseliş", "down": "düşüş", "range": "yatay"}


def regime_line(btc):
    t, h = btc.get("t"), btc.get("h")
    allow = {"down": "yalnızca SHORT aranıyor (trendin tersine işlem yok)",
             "up": "yalnızca LONG aranıyor (trendin tersine işlem yok)",
             "range": "yatay: sadece hacimli aralık kırılımı (yarım risk)"}.get(t, "belirsiz")
    adx_v = btc.get("adx")
    return (f"Piyasa rejimi: BTC 4s {TREND_TR.get(t, '?')}" + (f" (ADX {adx_v:.0f})" if adx_v else "") +
            f", günlük {TREND_TR.get(h, '?')} → {allow}")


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



# --------------------------------- BULTEN ------------------------------------
def posture_and_text(X):
    reasons, posture = [], "NORMAL"
    if X["blocked"]:
        posture = "BEKLE"; reasons.append("yüksek etkili ABD verisi çok yakın")
    if X["paused"]:
        posture = "BEKLE"; reasons.append(X.get("pause_why", "günlük zarar limiti doldu"))
    if posture != "BEKLE":
        if X["btc"] and X["btc"]["atr_pct"] > 1.5:
            posture = "TEMKİNLİ"; reasons.append("BTC oynaklığı yüksek")
        if X["fng"] and (X["fng"][0] <= 20 or X["fng"][0] >= 80):
            posture = "TEMKİNLİ"; reasons.append(f"duygu aşırı uçta ({X['fng'][1]})")
        if X["mkt_sent"] <= -0.7:
            posture = "TEMKİNLİ"; reasons.append("haber akışı belirgin olumsuz")
    b = X["btc"]
    trend = ("BTC 4s grafikte yukarı yönlü" if b and b["up"] else "BTC 4s grafikte aşağı yönlü") if b else "BTC durumu belirsiz"
    txt = f"{trend}." + (f" Gerekçe: {', '.join(reasons)}." if reasons else "")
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
    ov = [f"{k} ${fmt_price(okx_t[k]['last'])} (24s {sg(okx_t[k]['chg24'])}%)" for k in ("BTC", "ETH") if k in okx_t]
    L += ["", "🌍 PİYASA DURUMU", " · ".join(ov)]
    if btc:
        L.append(f"BTC trend: 4s {'yukarı' if btc['up'] else 'aşağı'}, 1s {'yukarı' if btc['up1'] else 'aşağı'} • "
                 f"RSI {btc['rsi']:.0f} • saatlik oynaklık %{btc['atr_pct']:.2f}")
        L.append(regime_line(btc))
    uni = X["universe"]
    if uni:
        up = sum(1 for n in uni if okx_t[n]["chg24"] > 0)
        mvu = [n for n in uni if X["sane"].get(n, True) and X["tvol"].get(n, 0) >= MOVER_MIN_VOL]
        mv = sorted(mvu or uni, key=lambda n: okx_t[n]["chg24"])
        L.append(f"Genişlik: taranan {len(uni)} coinin %{up / len(uni) * 100:.0f}'i 24s yükselişte")
        L.append("En çok yükselen: " + ", ".join(f"{n} {sg(okx_t[n]['chg24'])}%" for n in mv[-3:][::-1]) +
                 " | En çok düşen: " + ", ".join(f"{n} {sg(okx_t[n]['chg24'])}%" for n in mv[:3]))
        if X["insane"]:
            L.append("⚠️ Veri uyuşmazlığı, liste ve sinyallerden çıkarıldı: " + "; ".join(X["insane"][:3]))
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
        seen = X["state"]["news_seen"]
        fresh = [n for n in items if n["key"] not in seen]
        top = sorted(fresh, key=lambda n: (bool(n["tags"]), abs(n["sent"]), n["ts"]), reverse=True)[:6]
        if not fresh:
            L.append("Yeni başlık yok; önceki bültenlerde gösterilenler tekrarlanmadı.")
        elif len(items) > len(fresh):
            L.append(f"({len(items) - len(fresh)} eski başlık tekrar gösterilmedi)")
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
    L.append(f"• Türev: BTC funding {'-' if f is None else sg(f, 3) + '%'} ({fd})" +
             (f", açık pozisyon son saatlerde {sg(oi)}%." if oi is not None else "."))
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
                eff_stop = s["entry"] if s.get("tp1_hit") else s["stop"]
                tp1_txt = ("TP1 ALINDI, stop girişte • " if s.get("tp1_hit")
                           else f"TP1 {fmt_price(s['tp1'])} • " if s.get("tp1") else "")
                L.append(f"• {s['name']} {s['dir']}: şu an {fmt_price(cur)} ({r:+.2f}R) • stop {fmt_price(eff_stop)} • "
                         f"{tp1_txt}TP2 {fmt_price(s['target'])} • {ago(s['ts'], now_ms)} açıldı")

    # --- scalp
    L += [""] + X["scalp"]

    # --- sinyaller / izleme
    L += ["", f"🎯 BU SAATİN SİNYALLERİ: {len(X['new_live'])}" +
          (" (her coin için ayrı kart aşağıda)" if X["new_live"] else " — yok")]
    W = X["watch"]
    L += ["", f"👀 İZLEME LİSTESİ (takipte, giriş eşiği ≥ {WATCH_IN:.1f})"]
    if not W:
        L.append("Şu an takipte coin yok.")
    else:
        ranked = sorted(W.items(), key=lambda kv: kv[1]["last_score"], reverse=True)
        for key, w in ranked[:WATCH_SHOW]:
            name, d = key.split("|")
            age = (now_ms - w["since"]) // 3600_000
            tr = ("↑" if w["last_score"] > w["entry_score"] + 0.2 else
                  "↓" if w["last_score"] < w["entry_score"] - 0.2 else "→")
            L.append(f"• {name} {d}: {w['last_score']:.1f}/{MIN_SCORE:.1f} {tr} "
                     f"({'yeni' if age == 0 else f'{age} sa takipte'}, giriş skoru {w['entry_score']:.1f})")
            L.append("   Neden takipte: " + "; ".join(w["reasons"]))
            L.append("   Tetik için eksik: " + ("; ".join(w["missing"]) or "bir sonraki mum onayı"))
        if len(ranked) > WATCH_SHOW:
            L.append(f"(+{len(ranked) - WATCH_SHOW} coin daha takipte, en yüksek skorlular gösterildi)")
    if X["exits"]:
        L += ["", "🚪 TAKİPTEN ÇIKANLAR (geçen bültenden beri)"]
        for e in X["exits"]:
            L.append(f"• {e['name']} {e['dir']} ({e['hours']} sa takipteydi): {e['why']}")
    foot = (f"Tarama hunisi: evren {len(uni)} → 1s kapısını geçen {X['n_deep']} → aday {len(cands)} "
            f"→ canlı {len(X['new_live'])}"
            )
    L += ["", foot]
    if X["added"] or X["dropped"]:
        parts = []
        if X["added"]:
            parts.append("+" + ",".join(X["added"][:5]) + (f" (+{len(X['added']) - 5})" if len(X["added"]) > 5 else ""))
        for n in X["dropped"][:4]:
            parts.append(f"-{n} ({X['dropped_why'][n]})")
        L.append("Evren değişimi: " + " ".join(parts))
    return "\n".join(L)


# ----------------------------------- SCALP -----------------------------------
def scalp_gate(c5):
    """5dk: 20 mumluk zirve/dip kirilimi + hacim patlamasi + govdeli kapanis. (yon, hacim_orani) | None"""
    if len(c5) < 55:
        return None
    last, prev = c5[-1], c5[-1 - SCALP_BREAK_BARS:-1]
    avg = sum(c["qv"] for c in prev) / len(prev)
    vr = last["qv"] / avg if avg > 0 else 0
    if vr < SCALP_VOL_SPIKE:
        return None
    hi, lo = max(c["h"] for c in prev), min(c["l"] for c in prev)
    rng = last["h"] - last["l"]
    if rng <= 0:
        return None
    pos = (last["c"] - last["l"]) / rng        # kapanis mumun neresinde (1 = en tepe)
    if last["c"] > hi and pos >= 0.7:
        return "LONG", vr
    if last["c"] < lo and pos <= 0.3:
        return "SHORT", vr
    return None


def scalp_build(name, d, vr, c5, c15, btc15_up, risk_mult):
    """Filtreler + plan. Donus: (sinyal_taslagi, None) | (None, red_sebebi)."""
    cl5, cl15 = [c["c"] for c in c5], [c["c"] for c in c15]
    a = atr_abs(c5)
    if not a or len(c15) < 55:
        return None, "veri yetersiz"
    price = cl5[-1]
    if a / price * 100 > SCALP_MAX_ATR_PCT:
        return None, "5dk aşırı oynak"
    ext = abs(price - ema(cl5, 20)[-1]) / a
    if ext > 2.5:
        return None, f"geç kalınmış (EMA20'den {ext:.1f} ATR uzakta)"
    up15 = ema(cl15, 20)[-1] > ema(cl15, 50)[-1]
    if (d == "LONG") != up15:
        return None, "15dk trendine ters"
    if name != "BTC" and (d == "LONG") != btc15_up:
        return None, "BTC 15dk trendine ters"
    r = rsi(cl5)
    if r is not None and ((d == "LONG" and r > 78) or (d == "SHORT" and r < 22)):
        return None, f"RSI {r:.0f} aşırı uzamış"
    stop_d = max(SCALP_STOP_ATR * a, price * SCALP_MIN_STOP_PCT / 100)
    long = d == "LONG"
    stop = price - stop_d if long else price + stop_d
    target = price + SCALP_TARGET_R * stop_d if long else price - SCALP_TARGET_R * stop_d
    stop_pct = stop_d / price
    fee_r = SCALP_FEE_PCT / (stop_pct * 100)
    risk = BALANCE * SCALP_RISK_PCT / 100 * risk_mult
    notional = risk / stop_pct
    margin = notional / LEVERAGE
    cap = BALANCE * MAX_MARGIN_PCT / 100
    if margin > cap:
        margin, notional = cap, cap * LEVERAGE
        risk = notional * stop_pct
    notes = [f"5dk {SCALP_BREAK_BARS} mumluk {'zirve' if long else 'dip'} kırılımı, hacim {vr:.1f}x",
             f"15dk trend {'yukarı' if up15 else 'aşağı'} ✓", "BTC 15dk trendiyle uyumlu ✓" if name != "BTC" else "BTC",
             f"RSI(5dk) {r:.0f}" if r is not None else "RSI -"]
    zones = support_resistance(c5, c15, price, a, atr_abs(c15))
    return {"entry": price, "stop": stop, "target": target, "stop_pct": stop_pct * 100, "atr": a,
            "notional": notional, "margin": margin, "risk": risk, "fee_r": fee_r, "fee_pct": SCALP_FEE_PCT,
            "zones": zones,
            "vr": round(vr, 2), "rsi": r, "tf": "5m", "bar_ts": c5[-1]["ts"], "notes": notes}, None


def scalp_plan(tech, risk_mult):
    price, stop = tech["price"], tech["stop"]
    stop_pct = abs(price - stop) / price
    fee_r = SCALP_FEE_PCT / (stop_pct * 100)
    if fee_r > 0.35:
        return None, f"komisyon payı R'nin %{fee_r * 100:.0f}'i"
    risk = BALANCE * SCALP_RISK_PCT / 100 * risk_mult * (0.5 if tech.get("exception") else 1.0)
    notional = risk / stop_pct
    margin = notional / LEVERAGE
    cap = BALANCE * MAX_MARGIN_PCT / 100
    if margin > cap:
        margin, notional = cap, cap * LEVERAGE
        risk = notional * stop_pct
    return {"entry": price, "stop": stop, "tp1": tech["tp1"], "target": tech["tp2"], "tp1_r": 1.0,
            "rr2": round(tech["rr2"], 2), "setup": tech["setup"], "stop_pct": stop_pct * 100, "atr": tech["atr"],
            "notional": notional, "margin": margin, "risk": risk, "fee_r": fee_r, "fee_pct": SCALP_FEE_PCT,
            "vr": round(tech["vr"], 2), "rsi": tech["rsi"], "tf": "5m", "bar_ts": tech["ts"],
            "notes": list(tech["notes"]), "strength": tech["strength"],
            "zones": levels_to_zones(tech["levels"], tech["price"])}, None


def scalp_message(sig):
    long = sig["dir"] == "LONG"
    chase = sig["entry"] + (0.25 if long else -0.25) * sig["atr"]
    exp = tr_time(sig["ts"] + SCALP_EXPIRY_MIN * 60_000, "%H:%M")
    rr2 = sig.get("rr2", SCALP_TARGET_R)
    net_t = 0.5 + 0.5 * rr2 - sig["fee_r"]
    return "\n".join([
        "━━━━━━━━━━━━━━━",
        f"⚡ SCALP {'🟢' if long else '🔴'} {sig['dir']} — {sig['name']}/USDT",
        "━━━━━━━━━━━━━━━",
        "Kurulum: " + "; ".join(sig["notes"]),
        "",
        f"Giriş: {fmt_price(sig['entry'])}  (fiyat {fmt_price(chase)} {'üstüne' if long else 'altına'} geçtiyse GİRME)",
        f"Stop: {fmt_price(sig['stop'])}  (%{sig['stop_pct']:.2f} uzakta)",
        f"TP1: {fmt_price(sig.get('tp1', sig['entry']))}  (1R) → yarısını kapat, stop'u girişe çek",
        f"TP2: {fmt_price(sig['target'])}  ({rr2:.1f}R) → kalan yarı",
        "Destek/direnç (5dk/1s/4s seviyeleri): " + zone_text(sig.get("zones", {})),
        f"⏱ Zaman stopu: {exp} (TSİ) — {SCALP_EXPIRY_MIN} dk içinde ne hedef ne stop olduysa piyasadan kapat",
        f"Kaldıraç {LEVERAGE}x • Marjin {sig['margin']:.0f}$ • Pozisyon {sig['notional']:.0f}$ • izole",
        f"Stop olursa ≈ -{sig['risk']:.1f}$ • TP2'ye giderse ≈ +{sig['risk'] * (0.5 + 0.5 * rr2):.1f}$ (komisyon öncesi)",
        f"Komisyon+kayma payı ≈ {sig['fee_r']:.2f}R → net TP2 sonucu ≈ {net_t:.2f}R, net stop ≈ -{1 + sig['fee_r']:.2f}R",
        "",
        "Scalp'te gecikme kârı yer. Mesaj geldiğinde fiyat yukarıdaki sınırı geçtiyse atla; stop'u mutlaka koy.",
        "Kâğıt üzerinde test aşamasındadır, yatırım tavsiyesi değildir."])


def scalp_section(now_ms):
    """Saatlik bulten icin scalp ozeti (scalp durum dosyasindan)."""
    if not os.path.exists(SCALP_STATE_PATH):
        return ["⚡ SCALP", "Scalp tarayıcı henüz çalışmadı (scalp.yml iş akışı kurulu mu?)."]
    st = load_state(SCALP_STATE_PATH)
    sg_ = st["signals"]
    L = ["⚡ SCALP (hızlı işlemler)"]
    hb = st.get("hb", 0)
    if now_ms - hb > 150 * 60_000:
        L.append(f"⚠️ Scalp tarayıcıdan {ago(hb, now_ms)} haber yok: iş akışı durmuş olabilir.")
    h1 = [s for s in sg_ if now_ms - s["ts"] < 3600_000]
    opens = [s for s in sg_ if s["status"] == "open"]
    L.append(f"Son 1 saatte {len(h1)} scalp sinyali • açık: {len(opens)}/{SCALP_MAX_OPEN}")
    for s in opens:
        cur = None
        L.append(f"• AÇIK {s['name']} {s['dir']}: giriş {fmt_price(s['entry'])} • stop {fmt_price(s['stop'])} • "
                 f"hedef {fmt_price(s['target'])} • {ago(s['ts'], now_ms)} açıldı")
    for s in [x for x in sg_ if x["status"] == "closed" and now_ms - x.get("closed_ts", 0) < 3600_000]:
        L.append(f"• KAPANDI {s['name']} {s['dir']}: {s['reason']}, {s['r_net']:+.2f}R")
    L.append(stat_line("Scalp toplam (komisyon sonrası)", stats(sg_)))
    s_all = stats(sg_)
    if s_all and s_all["n"] < 30:
        L.append("⚠️ 30 scalp'ten az: sonuçlar henüz istatistiksel olarak anlamsız.")
    return L


def scalp_pass(state, events, now_ms, now_tr):
    """Tek tarama. Durum degistiyse True."""
    changed = False
    sigs = state["signals"]
    okx_t = fetch_okx_tickers()
    news, _ = safe(fetch_news, now_ms, set(okx_t) | {"BTC", "ETH"}, default=([], []))
    seen_news = state.setdefault("news_seen", {})
    if not isinstance(seen_news, dict):
        seen_news = state["news_seen"] = {}
    fresh_news = [n for n in news
                  if now_ms - n["ts"] <= SCALP_NEWS_MAX_AGE_H * 3600_000
                  and n["key"] not in seen_news]
    if fresh_news:
        fresh_news.sort(key=lambda n: n["ts"], reverse=True)
        lines = ["📰 YENİ KRİPTO HABERLERİ (otomatik başlık taraması; fiyat etkisi doğrulanmış değildir)"]
        for n in fresh_news[:SCALP_NEWS_ALERT_MAX]:
            tags = ", ".join(n["tags"]) or "etiketlenmedi"
            coins = ", ".join(n["coins"][:4]) or "coin bağlantısı bulunamadı"
            lines.append(f"• {n['title']} — {n['src']}, {ago(n['ts'], now_ms)} önce; {tags}; {coins}")
        if len(fresh_news) > SCALP_NEWS_ALERT_MAX:
            lines.append(f"(+{len(fresh_news) - SCALP_NEWS_ALERT_MAX} yeni başlık daha, sonrakiler için kayıtlandı)")
        send_telegram("\n".join(lines))
    newly_seen = [n for n in news if n["key"] not in seen_news]
    for n in newly_seen:
        seen_news[n["key"]] = n["ts"]
    state["news_seen"] = {k: v for k, v in seen_news.items() if now_ms - v < 48 * 3600_000}
    changed = changed or bool(newly_seen)
    for s in update_open(state, now_ms, "5m", SCALP_EXPIRY_MIN * 60_000):
        changed = True
        ok = "✅" if s["r_net"] > 0 else "❌"
        send_telegram(f"⚡{ok} SCALP {s['name']} {s['dir']} kapandı ({s['reason']}): "
                      f"{s['r_net']:+.2f}R (komisyon sonrası)")
    changed = notify_tp1(state, " SCALP") or changed
    if any(x["status"] == "open" for x in sigs):
        changed = True            # proc_ts/TP1 durumu kaydedilsin
    blocked = any(-EVENT_BLOCK_AFTER_MIN <= (e["ts"] - now_ms) / 60000 <= EVENT_BLOCK_BEFORE_MIN
                  for e in (events or []))
    today0 = now_tr.replace(hour=0, minute=0, second=0, microsecond=0).timestamp() * 1000
    day_r = sum(s["r_net"] for s in sigs if s["status"] == "closed" and s.get("closed_ts", 0) >= today0)
    open_s = [s for s in sigs if s["status"] == "open"]
    if blocked or day_r <= SCALP_DAILY_LOSS_R or len(open_s) >= SCALP_MAX_OPEN:
        return changed
    risk_mult = 0.5 if day_r <= SCALP_DAILY_LOSS_R / 2 else 1.0
    uni = [n for n, t in okx_t.items() if n not in EXCLUDE and t["vol"] >= SCALP_MIN_VOL
           and (t["spread"] is None or t["spread"] <= SCALP_MAX_SPREAD_PCT)]
    uni.sort(key=lambda n: okx_t[n]["vol"], reverse=True)
    uni = uni[:SCALP_TOP_N]
    recent = {s["name"] for s in sigs if now_ms - s["ts"] < SCALP_COOLDOWN_MIN * 60_000}
    busy = {s["name"] for s in open_s}
    try:
        b4 = get_candles("BTC-USDT-SWAP", "4H", 100)
        bd = get_candles("BTC-USDT-SWAP", "1D", 100)
        btc_ctx = {"t": trend_state(b4)["dir"], "h": trend_state(bd)["dir"]}
    except Exception as e:
        print(f"scalp: BTC rejimi alinamadi: {e}")
        return changed
    eligible = [n for n in uni if n not in recent and n not in busy]
    insts = [okx_t[n]["inst"] for n in eligible]
    c5_map = fetch_many(insts, "5m", limit=300)
    h1_map = fetch_many(insts, "1H", limit=100)
    h4_map = fetch_many(insts, "4H", limit=100)
    found = []
    for n in eligible:
        i = okx_t[n]["inst"]
        c5, c1h, c4h = c5_map.get(i), h1_map.get(i), h4_map.get(i)
        if any(x is None or isinstance(x, Exception) for x in (c5, c1h, c4h)):
            continue
        tech, why = find_setup(n, c5, c1h, c4h, btc_ctx if n != "BTC" else None, CFG_SCALP)
        if not tech:
            continue
        res, why = scalp_plan(tech, risk_mult)
        if res is None:
            print(f"scalp {n} {tech['dir']} elendi: {why}")
            continue
        res.update(name=n, inst=i, dir=tech["dir"])
        found.append(res)
    found.sort(key=lambda x: x["strength"], reverse=True)
    for res in found:
        if len(open_s) >= SCALP_MAX_OPEN:
            break
        sig = {**res, "ts": now_ms, "score": res["strength"], "conf": "", "live": True, "status": "open",
               "src": 1, "confirm": 0, "mode": "scalp",
               "journal": {"timeframe": "5m", "regime": f"btc_4h_{btc_ctx['t']}_d_{btc_ctx['h']}",
                           "zones": res["zones"],
                           "indicators": {"rsi_5m": res["rsi"],
                                          "atr_pct_5m": round(res["atr"] / res["entry"] * 100, 4),
                                          "volume_ratio": res["vr"], "setup": res["setup"]},
                           "reasons": {"setup": list(res["notes"]),
                                       "entry": "trend uyumlu 5m kurulum (geri çekilme/kırılım) + destek/direnç alanı"}}}
        sigs.append(sig)
        open_s.append(sig)
        send_telegram(scalp_message(sig))
        changed = True
    return changed


def run_scalp():
    state = load_state(SCALP_STATE_PATH)
    start = time.time()
    events = safe(fetch_events, int(start * 1000))
    while True:
        now_ms = int(time.time() * 1000)
        changed = scalp_pass(state, events, now_ms, datetime.now(TR_TZ))
        # her 5 dakikada commit olmasin: sadece degisiklik varsa ya da ~saatte bir nabiz yaz
        if changed or now_ms - state.get("hb", 0) > 55 * 60_000:
            state["hb"] = now_ms
            save_state(state, SCALP_STATE_PATH, "scalp_islemler.csv")
            if changed:
                write_dash()
        if SCALP_LOOP_MIN <= 0 or time.time() - start + 75 > SCALP_LOOP_MIN * 60:
            break
        time.sleep(60)
    print(f"scalp bitti. acik={sum(1 for s in state['signals'] if s['status'] == 'open')}")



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

    notify_tp1(state)

    # 2) evren
    def total_vol(n):
        return okx_t[n]["vol"] + sum(o[n]["vol"] for o in others.values() if n in o)
    names = [n for n in okx_t if n not in EXCLUDE and total_vol(n) >= MIN_VOL_USDT]
    cats = safe(fetch_okx_categories, default={}) or {}
    n_noncrypto = sum(1 for n in names if is_non_crypto(n, cats))
    names = [n for n in names if not is_non_crypto(n, cats)]      # yalnizca kripto: hisse/ETF/emtia perp'leri disarida
    names.sort(key=total_vol, reverse=True)
    universe = names[:TOP_N]
    tvol = {n: total_vol(n) for n in universe}
    sane, insane = {}, []
    for n in universe:       # borsalar 24s degisimde ciddi ayriliyorsa veri supheli (ornek: -%55 hatalari)
        oth = [o[n]["chg24"] for o in others.values() if n in o]
        med = statistics.median(oth) if oth else None
        sane[n] = med is None or abs(okx_t[n]["chg24"] - med) <= MAX_CHG_DISAGREE
        if not sane[n]:
            insane.append(f"{n} (OKX {sg(okx_t[n]['chg24'], 0)}% ↔ diğer borsalar {sg(med, 0)}%)")
    prev_u = set(state.get("universe_prev", []))
    added = sorted(set(universe) - prev_u) if prev_u else []
    dropped = sorted(prev_u - set(universe)) if prev_u else []

    def drop_why(n):
        if n not in okx_t:
            return "OKX'te listeden çıktı"
        if n in EXCLUDE:
            return "hariç tutulanlar listesinde"
        v = total_vol(n)
        return (f"24s hacim ${v / 1e6:.0f}M < ${MIN_VOL_USDT / 1e6:.0f}M" if v < MIN_VOL_USDT
                else f"ilk {TOP_N} dışında kaldı")
    dropped_why = {n: drop_why(n) for n in dropped}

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
    cands, skip, n_deep = [], {}, 0
    eligible = [n for n in universe if n not in recent and n not in open_names and sane.get(n, True)]
    c1_map = fetch_many([okx_t[n]["inst"] for n in eligible], "1H", limit=300)
    stage1 = []
    for n in universe:
        if n in recent or n in open_names:
            skip[n] = "sinyal kaydedildi, bekleme süresinde/açık"
            continue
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
                      "mult": mult, "src": 1 + len(listed[1:]), "confirm": n_confirm, "status": "",
                      "n_tech": tech["notes"], "n_der": d_notes, "n_reg": r_notes, "n_news": nw_notes,
                      "n_dev": objections, "rel_news": rel_news,
                      "parts": {"teknik": tech["strength"], "türev": d_score, "rejim": r_score,
                                "haber": nw_score, "itiraz": -pen}})
    cands.sort(key=lambda c: c["total"], reverse=True)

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
        why = None
        if c["total"] < MIN_SCORE:
            why = "skor eşiğin altında"
        elif blocked:
            why = "veri takvimi nedeniyle bekletiliyor"
        elif paused:
            why = pause_why
        elif live_open + len(new_live) >= MAX_OPEN or len(new_live) >= MAX_NEW_PER_RUN:
            why = "açık sinyal limiti dolu"
        elif same_dir(c["tech"]["dir"]) >= MAX_SAME_DIR:
            why = f"aynı yönde {MAX_SAME_DIR} açık işlem var (korelasyon limiti)"
        want_live = why is None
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

    # 8) bulten
    X = {"now_ms": now_ms, "now_tr": now_tr, "okx_t": okx_t, "others": others, "universe": universe,
         "btc": btc, "btc_fund": btc_fund, "btc_oi_chg": btc_oi_chg, "fng": fng, "events": events,
         "blocked": blocked, "news": news, "news_ok": news_ok, "mkt_sent": mkt_sent, "cands": cands,
         "new_live": new_live, "state": state, "day_r": day_r, "paused": paused, "llm": None,
         "n_open": live_open + len(new_live), "watch": state["watch"], "exits": exits,
         "sane": sane, "insane": insane, "tvol": tvol, "n_deep": n_deep, "added": added,
         "dropped": dropped, "dropped_why": dropped_why, "pause_why": pause_why,
         "scalp": scalp_section(now_ms), "n_noncrypto": n_noncrypto}
    if GEMINI_KEY:
        heads = "\n".join(f"- {n['title']} ({n['src']})" for n in news[:12]) or "- haber yok"
        facts = (f"BTC 4s trend {'yukari' if btc and btc['up'] else 'asagi'}; BTC funding {round(btc_fund, 4) if btc_fund is not None else None}; "
                 f"korku/acgozluluk {fng}; yaklasan ABD olaylari: {[e['title'] for e in (events or [])][:4]}; "
                 f"aday coinler (ad, yön, skor; canlı sinyal eşiği {MIN_SCORE}): "
                 f"{[(c['name'], c['tech']['dir'], round(c['total'], 1)) for c in cands[:5]]}.")
        X["llm"] = llm_note("Sen bir kripto piyasası baş analistisin. Aşağıdaki GERÇEK verilere dayanarak Türkçe, "
                            "en fazla 150 kelimelik bir yorum yaz: hangi haberler hangi coinleri nasıl etkileyebilir, "
                            "bugün dikkat edilmesi gerekenler. Kesin fiyat tahmini yapma, verilmeyen bilgiyi uydurma, "
                            "kâr garantisi verme. Skoru eşiğin altında kalan adaylar için güçlü ifade (öne çıkıyor, "
                            "güçlü fırsat) kullanma, sadece izlemede de. Piyasayla ilgisi olmayan haberlerle "
                            "(ör. spor bahsi) coin bağlantısı kurma.\n\nBaşlıklar:\n" + heads + "\n\nVeriler: " + facts)
    if BULLETIN:
        send_telegram(build_bulletin(X))
    for n in news:
        state["news_seen"][n["key"]] = now_ms
    state["news_seen"] = {k: v for k, v in state["news_seen"].items() if now_ms - v < 48 * 3600_000}
    state["universe_prev"] = universe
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
                 stat_line("Long canlı", stats([s for s in live if s["dir"] == "LONG"])),
                 stat_line("Short canlı", stats([s for s in live if s["dir"] == "SHORT"])),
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
          f"derin={n_deep} takip={len(state['watch'])} cikan={len(exits)} haber={len(news)} btc={'yukari' if btc and btc['up'] else 'asagi' if btc else '?'}")


def write_dash():
    try:
        dashboard.write_dashboard(STATE_PATH, SCALP_STATE_PATH, "docs/index.html")
    except Exception as e:
        print(f"panel yazilamadi: {e}")


def main():
    try:
        if MODE == "scalp":
            run_scalp()
        else:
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

