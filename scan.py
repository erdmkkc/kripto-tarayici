#!/usr/bin/env python3
"""
Kripto Tarayici v2 - SADECE BILDIRIM + KAGIT UZERINDE (paper) TAKIP.
Borsa hesabina baglanmaz, islem ACMAZ. Bagimsiz calisir (GitHub Actions, ucretsiz).

Ajanlar:  teknik | turev (funding/OI) | rejim (BTC) | seytani kusku | risk yoneticisi
Olcum:    her sinyal data/state.json'a yazilir, sonuclari (stop/hedef) otomatik islenir.
Veri:     OKX (mum + OI), Bitget ve Hyperliquid (funding, hacim, capraz teyit).
"""
import json
import os
import statistics
import sys
import time
import urllib.parse
import urllib.request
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
        L += 1; notes.append("1s trend yukari")
    elif e20 < e50 and cl[-1] < e20:
        S += 1; notes.append("1s trend asagi")
    if f20 > f50:
        L += 1.5; notes.append("4s trend yukari")
    else:
        S += 1.5; notes.append("4s trend asagi")
    if brk == "up" and vr >= 1.5:
        L += 2; notes.append("24s zirve kirilimi")
    elif brk == "down" and vr >= 1.5:
        S += 2; notes.append("24s dip kirilimi")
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
    """Funding/OI ile destek puani (0..1.5). Ceza 'seytani kusku'da."""
    s, notes = 0.0, []
    d = tech["dir"]
    if oi_chg is not None and oi_chg > 2:
        moving_with = (d == "LONG" and tech["chg4"] > 0) or (d == "SHORT" and tech["chg4"] < 0)
        if moving_with:
            s += 1.0; notes.append(f"OI +{oi_chg:.1f}% (yeni pozisyon girisi)")
    if funding is not None:
        if (d == "LONG" and funding <= 0.01) or (d == "SHORT" and funding >= 0.0):
            s += 0.5; notes.append(f"funding {funding:+.3f}% (kalabalik degil)")
    return s, notes


def agent_regime(tech, btc):
    """BTC 4s trendi ve oynakligi. (puan, boyut carpani, notlar)"""
    if not btc:
        return 0.0, 1.0, []
    s, mult, notes = 0.0, 1.0, []
    with_btc = (tech["dir"] == "LONG") == btc["up"]
    if with_btc:
        s += 0.5; notes.append("BTC trendiyle uyumlu")
    else:
        s -= 1.0; notes.append("BTC trendine ters")
    if btc["atr_pct"] > 1.5:
        mult = 0.5; notes.append(f"BTC oynak (ATR {btc['atr_pct']:.1f}%) -> boyut yarim")
    return s, mult, notes


def agent_devil(tech, funding, oi_chg, n_listed, n_confirm, vol_total):
    """Sinyali curutmeye calisir. (ceza, itirazlar)"""
    p, obj = 0.0, []
    d, r = tech["dir"], tech["rsi"]
    if r is not None and ((d == "LONG" and r > 75) or (d == "SHORT" and r < 25)):
        p += 1.5; obj.append(f"RSI {r:.0f}: hareket asiri uzamis olabilir")
    move_atr = abs(tech["chg4"]) / tech["atr_pct"] if tech["atr_pct"] else 0
    if move_atr > 3.5:
        p += 1.5; obj.append(f"4s hareket {move_atr:.1f} ATR: gec kalinmis olabilir")
    if funding is not None and ((d == "LONG" and funding > 0.05) or (d == "SHORT" and funding < -0.05)):
        p += 1.5; obj.append(f"funding {funding:+.3f}%: kalabalik taraf, tasfiye (squeeze) riski")
    if oi_chg is not None and oi_chg < -3 and tech["brk"]:
        p += 1.0; obj.append(f"OI {oi_chg:.1f}%: kirilim yeni pozisyonla desteklenmiyor")
    if n_listed >= 2 and n_confirm == 0:
        p += 1.5; obj.append("diger borsalar ayni yonde degil")
    elif n_listed < 2:
        p += 0.5; obj.append("tek borsada dogrulanabildi")
    if vol_total < 60_000_000:
        p += 0.5; obj.append("likidite dusuk")
    return p, obj


def agent_risk(tech, mult, devil_pen, state, now_ms):
    """Veto + boyutlandirma. Donus: (plan | None, veto_sebebi)."""
    if devil_pen >= 3.0:
        return None, "seytani kusku vetosu"
    price, a = tech["price"], tech["atr"]
    stop_d = STOP_ATR * a
    stop = price - stop_d if tech["dir"] == "LONG" else price + stop_d
    target = price + TARGET_R * stop_d if tech["dir"] == "LONG" else price - TARGET_R * stop_d
    stop_pct = stop_d / price
    if stop_pct > 0.5 / LEVERAGE:
        return None, "stop mesafesi kaldiracla uyumsuz (tasfiyeye yakin)"
    risk = BALANCE * RISK_PCT / 100 * mult
    notional = risk / stop_pct
    margin = notional / LEVERAGE
    cap = BALANCE * MAX_MARGIN_PCT / 100
    if margin > cap:
        margin, notional = cap, cap * LEVERAGE
        risk = notional * stop_pct
    return {"entry": price, "stop": stop, "target": target, "stop_pct": stop_pct * 100,
            "notional": notional, "margin": margin, "risk": risk}, None


# --------------------------- TAKIP / OLCUM -----------------------------------
def r_result(sig, exit_price, reason, now_ms):
    d = 1 if sig["dir"] == "LONG" else -1
    gross = d * (exit_price - sig["entry"]) / abs(sig["entry"] - sig["stop"])
    fee_r = FEE_ROUNDTRIP_PCT / sig["stop_pct"]
    sig.update(status="closed", reason=reason, exit=exit_price, closed_ts=now_ms,
               r_gross=round(gross, 2), r_net=round(gross - fee_r, 2))


def update_open(state, now_ms):
    """Acik sinyalleri kapanmis mumlarla degerlendirir. Kapananlari dondurur."""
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
        # sinyalden SONRA acilan kapanmis mumlar (sinyal mumunun kendisi dahil degil)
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
            r_result(sig, px, "sure doldu", now_ms)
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
        return f"{label}: henuz sonuclanan yok"
    return (f"{label}: {st['n']} islem, kazanma %{st['win']:.0f}, "
            f"ort. {st['avg_r']:+.2f}R, toplam {st['tot_r']:+.1f}R (komisyon sonrasi)")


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
    return s


def save_state(s):
    os.makedirs(os.path.dirname(STATE_PATH) or ".", exist_ok=True)
    s["signals"] = s["signals"][-600:]
    with open(STATE_PATH, "w") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)


# ------------------------------- TELEGRAM ------------------------------------
def send_telegram(text):
    token, chat = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        print("[TELEGRAM YOK - ekrana yaziliyor]\n" + text + "\n")
        return
    body = urllib.parse.urlencode({"chat_id": chat, "text": text[:4000]}).encode()
    with urllib.request.urlopen(urllib.request.Request(
            f"https://api.telegram.org/bot{token}/sendMessage", data=body), timeout=20) as r:
        r.read()


def signal_message(s, lines_for, lines_against):
    emoji = "🟢" if s["dir"] == "LONG" else "🔴"
    t = [f"{emoji} {s['dir']} – {s['name']}  (skor {s['score']:.1f})",
         f"Giriş: {fmt_price(s['entry'])}",
         f"Stop: {fmt_price(s['stop'])}  (%{s['stop_pct']:.2f})",
         f"Hedef: {fmt_price(s['target'])}  ({TARGET_R:.0f}R)",
         f"Kaldıraç: {LEVERAGE}x | Marjin: {s['margin']:.0f}$ (bakiyenin %{s['margin']/BALANCE*100:.1f}'i)"
         f" | Pozisyon: {s['notional']:.0f}$",
         f"Stop olursa kayıp ≈ {s['risk']:.1f}$ (bakiyenin %{s['risk']/BALANCE*100:.1f}'i)",
         "", "Neden: " + "; ".join(lines_for)]
    if lines_against:
        t.append("İtirazlar: " + "; ".join(lines_against))
    t += ["", f"⏱ Sinyal {EXPIRY_H}s içinde sonuçlanmazsa kapanır. Kağıt üzerinde takip ediliyor.",
          "Yatırım tavsiyesi değildir."]
    return "\n".join(t)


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
    try:
        oi_now = fetch_okx_oi()
    except Exception as e:
        print(f"OI alinamadi: {e}")
        oi_now = {}

    # 1) acik sinyalleri guncelle
    closed_now = update_open(state, now_ms)
    for s in closed_now:
        if s["live"]:
            ok = "✅" if s["r_net"] > 0 else "❌"
            send_telegram(f"{ok} {s['name']} {s['dir']} kapandı ({s['reason']}): {s['r_net']:+.2f}R "
                          f"(komisyon sonrası)")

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
        btc = {"up": ema([c["c"] for c in b4], 20)[-1] > ema([c["c"] for c in b4], 50)[-1],
               "atr_pct": atr_abs(b1) / b1[-1]["c"] * 100}
    except Exception as e:
        print(f"BTC rejimi alinamadi: {e}")

    # 4) aday uret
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
            tech_probe = c1[-1]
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
        oi_chg = None
        if n in oi_now and prev_oi and now_ms - prev_oi["ts"] < 3 * 3600_000:
            oi_chg = (oi_now[n] / prev_oi["v"] - 1) * 100
        listed = [okx_t[n]["chg24"]] + [o[n]["chg24"] for o in others.values() if n in o]
        sign = 1 if tech["dir"] == "LONG" else -1
        n_confirm = sum(1 for c in listed[1:] if c * sign > 0)
        d_score, d_notes = agent_derivatives(tech, funding, oi_chg)
        r_score, mult, r_notes = agent_regime(tech, btc)
        pen, objections = agent_devil(tech, funding, oi_chg, len(listed), n_confirm, total_vol(n))
        total = tech["strength"] + d_score + r_score - pen
        cands.append({"name": n, "inst": okx_t[n]["inst"], "tech": tech, "total": total, "pen": pen,
                      "mult": mult, "for": tech["notes"] + d_notes + r_notes, "against": objections,
                      "src": 1 + len(listed[1:]), "confirm": n_confirm})
    cands.sort(key=lambda c: c["total"], reverse=True)

    # 5) risk yoneticisi + kayit
    live_open = sum(1 for s in state["signals"] if s["status"] == "open" and s["live"])
    today0 = now_tr.replace(hour=0, minute=0, second=0, microsecond=0).timestamp() * 1000
    day_r = sum(s["r_net"] for s in state["signals"]
                if s["status"] == "closed" and s["live"] and s.get("closed_ts", 0) >= today0)
    paused = day_r <= DAILY_LOSS_LIMIT_R
    new_live = new_shadow = 0
    for c in cands:
        if c["total"] < SHADOW_MIN_SCORE:
            break
        plan, veto = agent_risk(c["tech"], c["mult"], c["pen"], state, now_ms)
        if plan is None:
            continue
        want_live = (c["total"] >= MIN_SCORE and live_open + new_live < MAX_OPEN
                     and new_live < MAX_NEW_PER_RUN and not paused)
        if not want_live and new_shadow >= MAX_SHADOW_PER_RUN:
            continue
        sig = {"name": c["name"], "inst": c["inst"], "dir": c["tech"]["dir"], "ts": now_ms,
               "bar_ts": c["tech"]["ts"], "score": round(c["total"], 2), "live": want_live,
               "status": "open", "src": c["src"], "confirm": c["confirm"], **plan}
        state["signals"].append(sig)
        if want_live:
            new_live += 1
            send_telegram(signal_message(sig, c["for"], c["against"]))
        else:
            new_shadow += 1

    # 6) OI hafizasi
    for n, v in oi_now.items():
        state["oi"][n] = {"v": v, "ts": now_ms}

    # 7) gunluk rapor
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
        st = stats(live)
        if not st or st["n"] < 30:
            lines.append("⚠️ 30 işlemden az: sonuçlar henüz istatistiksel olarak anlamsız.")
        send_telegram("\n".join(lines))
        state["last_report"] = today

    save_state(state)
    print(f"Bitti. evren={len(universe)} aday={len(cands)} canli={new_live} golge={new_shadow} "
          f"btc={'yukari' if btc and btc['up'] else 'asagi' if btc else '?'}")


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
