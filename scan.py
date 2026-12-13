#!/usr/bin/env python3
"""
ASAMA 1 - Saatlik Kripto Tarayici
SADECE BILDIRIM gonderir. Borsa hesabina baglanmaz, islem ACMAZ.
Veri: OKX herkese acik (anahtarsiz) verisi. Bildirim: Telegram.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

# ------------------------- AYARLAR (istersen degistir) -------------------------
TOP_N = 40                       # hacme gore ilk kac coin taransin
MIN_VOL_USDT_24H = 100_000_000   # 24s hacmi bunun altindaki coinler elenir (likidite filtresi)
MAX_ATR_PCT_1H = 3.0             # 1 saatlik ortalama oynaklik bunu asarsa elenir ("asiri oynak" filtresi)
VOL_SPIKE_MIN = 2.0              # son saat hacmi, onceki 24 saat ortalamasinin en az kac kati olsun
SHOW_TOP = 3                     # mesajda en fazla kac coin gosterilsin
EXCLUDE = {"USDC", "DAI", "TUSD", "FDUSD", "USDE"}   # stabil coinler
# -------------------------------------------------------------------------------

OKX = "https://www.okx.com"
TR_TZ = timezone(timedelta(hours=3))


def http_get(path, params=None, retries=3):
    url = OKX + path + ("?" + urllib.parse.urlencode(params) if params else "")
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                data = json.loads(r.read().decode())
            if data.get("code") == "0":
                return data["data"]
            raise RuntimeError(f"OKX hata kodu {data.get('code')}: {data.get('msg')}")
        except Exception:
            if i == retries - 1:
                raise
            time.sleep(2 * (i + 1))


def get_candles(inst):
    """Son kapanmis 1 saatlik mumlar, eskiden yeniye."""
    rows = http_get("/api/v5/market/candles", {"instId": inst, "bar": "1H", "limit": "60"})
    out = []
    for r in reversed(rows):
        if r[8] != "1":          # kapanmamis (olusmakta olan) mumu atla
            continue
        close = float(r[4])
        qv = float(r[7]) if len(r) > 7 and r[7] else float(r[6]) * close
        out.append({"o": float(r[1]), "h": float(r[2]), "l": float(r[3]), "c": close, "qv": qv})
    return out


def rsi(closes, n=14):
    if len(closes) < n + 1:
        return None
    gains, losses = [], []
    for i in range(1, len(closes)):
        d = closes[i] - closes[i - 1]
        gains.append(max(d, 0))
        losses.append(max(-d, 0))
    avg_g = sum(gains[:n]) / n
    avg_l = sum(losses[:n]) / n
    for i in range(n, len(gains)):
        avg_g = (avg_g * (n - 1) + gains[i]) / n
        avg_l = (avg_l * (n - 1) + losses[i]) / n
    if avg_l == 0:
        return 100.0
    rs = avg_g / avg_l
    return 100 - 100 / (1 + rs)


def atr_pct(cs, n=14):
    trs = []
    for i in range(1, len(cs)):
        pc = cs[i - 1]["c"]
        trs.append(max(cs[i]["h"] - cs[i]["l"], abs(cs[i]["h"] - pc), abs(cs[i]["l"] - pc)))
    if len(trs) < n:
        return None
    return sum(trs[-n:]) / n / cs[-1]["c"] * 100


def analyze(cs):
    if len(cs) < 30:
        return None
    last = cs[-1]
    prev24 = cs[-25:-1]
    avg_qv = sum(c["qv"] for c in prev24) / len(prev24)
    vol_ratio = last["qv"] / avg_qv if avg_qv > 0 else 0
    chg_1h = (cs[-1]["c"] / cs[-2]["c"] - 1) * 100
    chg_4h = (cs[-1]["c"] / cs[-5]["c"] - 1) * 100
    hi24 = max(c["h"] for c in prev24)
    lo24 = min(c["l"] for c in prev24)
    breakout = None
    if last["c"] > hi24:
        breakout = "yukari kirilim (24s zirve)"
    elif last["c"] < lo24:
        breakout = "asagi kirilim (24s dip)"
    r = rsi([c["c"] for c in cs])
    a = atr_pct(cs)
    score = (min(vol_ratio, 5) + abs(chg_1h) * 0.8 + (2 if breakout else 0)
             + (1 if r is not None and (r > 70 or r < 30) else 0))
    return {"price": last["c"], "vol_ratio": vol_ratio, "chg_1h": chg_1h, "chg_4h": chg_4h,
            "breakout": breakout, "rsi": r, "atr": a, "score": score}


def fmt_price(p):
    if p >= 100:
        return f"{p:,.0f}"
    if p >= 1:
        return f"{p:,.2f}"
    return f"{p:.4f}"


def build_message():
    tickers = http_get("/api/v5/market/tickers", {"instType": "SWAP"})
    rows = []
    for t in tickers:
        inst = t["instId"]
        if not inst.endswith("-USDT-SWAP"):
            continue
        name = inst.split("-")[0]
        if name in EXCLUDE:
            continue
        last = float(t["last"])
        vol = float(t["volCcy24h"]) * last
        chg24 = (last / float(t["open24h"]) - 1) * 100 if float(t["open24h"]) else 0
        rows.append({"inst": inst, "name": name, "last": last, "vol": vol, "chg24": chg24})
    rows.sort(key=lambda x: x["vol"], reverse=True)
    by_name = {r["name"]: r for r in rows}
    universe = [r for r in rows if r["vol"] >= MIN_VOL_USDT_24H][:TOP_N]

    found = []
    for r in universe:
        try:
            res = analyze(get_candles(r["inst"]))
        except Exception as e:
            print(f"{r['name']} atlandi: {e}")
            continue
        time.sleep(0.15)
        if not res:
            continue
        if res["atr"] is not None and res["atr"] > MAX_ATR_PCT_1H:
            continue
        if res["vol_ratio"] >= VOL_SPIKE_MIN or res["breakout"]:
            res["name"] = r["name"]
            found.append(res)
    found.sort(key=lambda x: x["score"], reverse=True)

    now = datetime.now(TR_TZ).strftime("%d.%m.%Y %H:%M")
    lines = [f"📡 Saatlik Tarama – {now} (TSİ)"]
    ov = []
    for k in ("BTC", "ETH"):
        if k in by_name:
            ov.append(f"{k} ${fmt_price(by_name[k]['last'])} (24s {by_name[k]['chg24']:+.1f}%)")
    if ov:
        lines.append("Piyasa: " + " · ".join(ov))
    lines.append(f"Taranan coin: {len(universe)}")
    lines.append("")
    if found:
        lines.append("🔎 Dikkat çeken coinler:")
        for i, f in enumerate(found[:SHOW_TOP], 1):
            s = (f"{i}) {f['name']} ${fmt_price(f['price'])} — hacim {f['vol_ratio']:.1f}x ortalama, "
                 f"1s {f['chg_1h']:+.1f}%, 4s {f['chg_4h']:+.1f}%")
            if f["rsi"] is not None:
                s += f", RSI {f['rsi']:.0f}"
            if f["breakout"]:
                s += f", {f['breakout']}"
            lines.append(s)
    else:
        lines.append("Şu an dikkat çeken coin yok: hacim patlaması veya kırılım filtresini geçen yok.")
    lines.append("")
    lines.append("ℹ️ Aşama 1: sadece bildirim. İşlem önerisi veya yatırım tavsiyesi değildir.")
    return "\n".join(lines)


def send_telegram(text):
    token = os.environ.get("TELEGRAM_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        print("TELEGRAM bilgileri yok, mesaj ekrana yaziliyor:\n")
        print(text)
        return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    body = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode()
    with urllib.request.urlopen(urllib.request.Request(url, data=body), timeout=20) as r:
        r.read()
    print("Telegram mesaji gonderildi.")


def main():
    try:
        send_telegram(build_message())
    except Exception as e:
        err = f"⚠️ Tarama hatası: {type(e).__name__}: {e}"
        print(err)
        try:
            send_telegram(err)
        except Exception:
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()
