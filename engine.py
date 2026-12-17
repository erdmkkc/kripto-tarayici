"""Saf strateji motoru: ağ yok, sadece mum listeleri.

Canlı tarama (scan.py) ve geçmiş test (backtest.py) AYNI kodu kullanır; böylece
backtest sonuçları canlı davranışı temsil eder.

Mum biçimi: {"ts": ms, "o", "h", "l", "c", "qv"}  (eskiden yeniye, hepsi KAPANMIŞ mum)
"""

HOUR = 3600_000


# ------------------------------------------------------------------ göstergeler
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


def adx(cs, n=14):
    """Wilder ADX; trend gücü (yön değil). <18 yatay, >25 güçlü trend."""
    if len(cs) < 2 * n + 2:
        return None
    tr, pdm, ndm = [], [], []
    for i in range(1, len(cs)):
        h, l, pc = cs[i]["h"], cs[i]["l"], cs[i - 1]["c"]
        up, dn = h - cs[i - 1]["h"], cs[i - 1]["l"] - l
        pdm.append(up if up > dn and up > 0 else 0.0)
        ndm.append(dn if dn > up and dn > 0 else 0.0)
        tr.append(max(h - l, abs(h - pc), abs(l - pc)))

    def wilder(x):
        s = sum(x[:n])
        out = [s]
        for v in x[n:]:
            s = s - s / n + v
            out.append(s)
        return out
    trs, pds, nds = wilder(tr), wilder(pdm), wilder(ndm)
    dx = []
    for t, p, m in zip(trs, pds, nds):
        if t == 0:
            dx.append(0.0)
            continue
        pdi, ndi = 100 * p / t, 100 * m / t
        dx.append(100 * abs(pdi - ndi) / (pdi + ndi) if pdi + ndi else 0.0)
    a = sum(dx[:n]) / n
    for v in dx[n:]:
        a = (a * (n - 1) + v) / n
    return a


def macd_hist(closes):
    if len(closes) < 40:
        return None
    m = [a - b for a, b in zip(ema(closes, 12), ema(closes, 26))]
    sig = ema(m, 9)
    return [a - b for a, b in zip(m, sig)]


def resample(cs, tf_ms, base_ms=HOUR):
    """Alt zaman dilimi mumlarını UTC hizalı üst zaman dilimine birleştirir; eksik kovaları atar."""
    full = tf_ms // base_ms
    out, cur = [], None
    for c in cs:
        k = c["ts"] // tf_ms * tf_ms
        if cur is None or cur["ts"] != k:
            if cur is not None and cur["n"] == full:
                out.append({x: cur[x] for x in ("ts", "o", "h", "l", "c", "qv")})
            cur = {"ts": k, "o": c["o"], "h": c["h"], "l": c["l"], "c": c["c"], "qv": c["qv"], "n": 1}
        else:
            cur["h"] = max(cur["h"], c["h"])
            cur["l"] = min(cur["l"], c["l"])
            cur["c"] = c["c"]
            cur["qv"] += c["qv"]
            cur["n"] += 1
    if cur is not None and cur["n"] == full:
        out.append({x: cur[x] for x in ("ts", "o", "h", "l", "c", "qv")})
    return out


# ------------------------------------------------------------------ trend / seviye
def trend_state(cs):
    """Trend yönü: EMA20/50 dizilimi + eğim + fiyatın EMA50'ye göre konumu."""
    cl = [c["c"] for c in cs]
    if len(cl) < 55:
        return {"dir": "range", "adx": None, "strong": False}
    e20, e50 = ema(cl, 20), ema(cl, 50)
    slope = (e50[-1] / e50[-6] - 1) * 100
    up = e20[-1] > e50[-1] and cl[-1] > e50[-1] and slope > 0
    dn = e20[-1] < e50[-1] and cl[-1] < e50[-1] and slope < 0
    a = adx(cs)
    return {"dir": "up" if up else "down" if dn else "range", "adx": a,
            "strong": a is not None and a >= 25, "e20": e20[-1], "e50": e50[-1], "slope": slope}


def sr_levels(cs, atr, k=3, weight=1.0, tf=""):
    """Swing (pivot) tepe/dip noktalarından destek-direnç seviyeleri; yakın pivotlar kümelenir.
    Güç = dokunuş sayısı x zaman dilimi ağırlığı."""
    if not atr:
        return []
    piv = []
    for i in range(k, len(cs) - k):
        win = cs[i - k:i + k + 1]
        if cs[i]["h"] >= max(c["h"] for c in win):
            piv.append((cs[i]["h"], i, "resistance"))
        if cs[i]["l"] <= min(c["l"] for c in win):
            piv.append((cs[i]["l"], i, "support"))
    # A tepeyi ve dibi tek kümeye koymak, arada işlem görmemiş hayali bir
    # seviyenin güç puanını şişirebilir. Her yönü kendi içinde kümeliyoruz.
    piv.sort(key=lambda x: (x[2], x[0]))
    out = []
    for p, i, kind in piv:
        if out and out[-1]["kind"] == kind and abs(p - out[-1]["price"]) <= 0.5 * atr:
            z = out[-1]
            z["n"] += 1
            z["price"] += (p - z["price"]) / z["n"]
            z["age"] = min(z["age"], len(cs) - 1 - i)
        else:
            out.append({"price": p, "n": 1, "age": len(cs) - 1 - i,
                        "w": weight, "tf": tf, "kind": kind})
    for z in out:
        z["s"] = z["n"] * z["w"]
    return out


def _nearest_level(levels, price, direction, min_dist, min_strength):
    """Fiyatın `direction` (+1 yukarı, -1 aşağı) yönündeki en yakın güçlü seviye."""
    best = None
    for z in levels:
        d = (z["price"] - price) * direction
        if d >= min_dist and z["s"] >= min_strength and (best is None or d < best[0]):
            best = (d, z)
    return best


# ------------------------------------------------------------------ kurulum bulucu
DEFAULT_CFG = {
    "look": 24,              # kırılım penceresi (giriş TF mumu)
    "min_stop_atr": 0.8,
    "max_stop_atr": 2.5,
    "min_stop_pct": 0.0,     # fiyatın yüzdesi olarak minimum stop mesafesi
    "tp1_r": 1.0,
    "min_rr2": 1.8,          # TP2 en az bu R olmalı; önünde yer yoksa işlem yok
    "max_rr2": 3.5,
    "min_strength": 3.5,
    "bo_vol": 1.5,           # kırılım için min hacim oranı
    "range_bo_vol": 2.2,     # yatay piyasada aralık kırılımı için
    "min_bars": 120,
    "enable_pb": True,       # geri çekilme kurulumu
    "enable_bo": True,       # kırılım kurulumu
}


def find_setup(name, ce, ct, ch, btc, cfg=None):
    """Tek coin için kurulum arar.
    ce: giriş TF, ct: trend TF, ch: üst TF (günlük), btc: {"t": "up|down|range", "h": ...} ya da None.
    Dönüş: (tech_dict, None) | (None, ret_sebebi)"""
    c = dict(DEFAULT_CFG)
    c.update(cfg or {})
    if len(ce) < c["min_bars"] or len(ct) < 55:
        return None, "mum verisi yetersiz"
    if not ch or len(ch) < 55:
        return None, "üst zaman dilimi (günlük) verisi yetersiz"
    a = atr_abs(ce)
    if not a:
        return None, "ATR hesaplanamadı"
    price = ce[-1]["c"]
    cl = [x["c"] for x in ce]
    ts_ = trend_state(ct)
    hs_ = trend_state(ch)

    last, prev = ce[-1], ce[-1 - c["look"]:-1]
    avg_qv = sum(x["qv"] for x in prev) / len(prev)
    vr = last["qv"] / avg_qv if avg_qv > 0 else 0.0
    rng = last["h"] - last["l"]

    # yön izni: trend yönünde; yatayda yalnızca hacimli aralık kırılımı (yarım risk)
    dirs = []
    exception = None
    if ts_["dir"] == "up" and hs_["dir"] != "down":
        dirs.append("LONG")
    elif ts_["dir"] == "down" and hs_["dir"] != "up":
        dirs.append("SHORT")
    elif ts_["dir"] == "range":
        dirs += ["LONG", "SHORT"]
        exception = "range"
    if not dirs:
        return None, f"trend yönü uyumsuz (4s {ts_['dir']}, günlük {hs_['dir']})"
    if btc and name != "BTC":
        if btc.get("t") == "down":
            dirs = [d for d in dirs if d == "SHORT"]
        elif btc.get("t") == "up":
            dirs = [d for d in dirs if d == "LONG"]
        if not dirs:
            return None, f"BTC 4s {btc.get('t')}: ters yönlü işlem yok"

    a_t = atr_abs(ct)
    levels = (sr_levels(ce[-200:], a, 3, 1.0, "E")
              + sr_levels(ct[-120:], a_t, 3, 2.0, "T"))
    if ch and len(ch) >= 30:
        a_h = atr_abs(ch)
        levels += sr_levels(ch[-90:], a_h, 2, 3.0, "G")
    e20, e50 = ema(cl, 20)[-1], ema(cl, 50)[-1]
    e20_t = ts_.get("e20")
    macd = macd_hist(cl)
    r14 = rsi(cl)

    best, why = None, "kurulum yok (geri çekilme/kırılım koşulu sağlanmadı)"
    for d in dirs:
        s = 1 if d == "LONG" else -1
        cand = None
        # ---- A) seviyeden geri çekilme (PB): trend yönünde, seviye/EMA reddi
        zones = [(z["price"], z["s"], "seviye") for z in levels if z["s"] >= 2.0]
        zones += [(e20, 1.0, "EMA20"), (e50, 1.0, "EMA50")]
        if e20_t:
            zones.append((e20_t, 1.5, "4s EMA20"))
        recent = ce[-3:]
        if s == 1:
            probe = min(x["l"] for x in recent)
            body_ok = last["c"] > last["o"] and (last["c"] - last["l"]) >= 0.55 * rng if rng else False
            prev_c = ce[-2]
            engulf = last["c"] > prev_c["o"] and last["o"] <= prev_c["c"] and prev_c["c"] < prev_c["o"]
        else:
            probe = max(x["h"] for x in recent)
            body_ok = last["c"] < last["o"] and (last["h"] - last["c"]) >= 0.55 * rng if rng else False
            prev_c = ce[-2]
            engulf = last["c"] < prev_c["o"] and last["o"] >= prev_c["c"] and prev_c["c"] > prev_c["o"]
        rej = body_ok or engulf
        if c.get("enable_pb", True) and exception is None and rej and rng >= 0.5 * a and r14 is not None and (40 <= r14 <= 70 if s == 1 else 30 <= r14 <= 60):
            pick = None
            for zp, zs, zn in zones:
                # seviye girişin gerisinde (LONG: altında, SHORT: üstünde) ve probe ona dokunmuş
                behind = (price - zp) * s
                if s == 1:
                    touched = probe <= zp + 0.25 * a and probe >= zp - 0.8 * a
                else:
                    touched = probe >= zp - 0.25 * a and probe <= zp + 0.8 * a
                if 0 <= behind <= 1.3 * a and touched and (pick is None or zs > pick[1]):
                    pick = (zp, zs, zn)
            if pick:
                zp, zs, zn = pick
                conf_ema = any(abs(zp - e) <= 0.35 * a for e in (e20, e50))
                stop = (min(probe, zp) - 0.25 * a) if s == 1 else (max(probe, zp) + 0.25 * a)
                q = min(2.0, 0.5 * zs) + (0.5 if conf_ema and zn == "seviye" else 0.0)
                cand = {"type": "PB", "stop": stop, "zone": zp, "zone_name": zn, "q": q,
                        "notes": [f"{zn} bölgesinden {'toparlanma' if s == 1 else 'ret'} ({zp:.6g}), güç {zs:.1f}"]}
        # ---- B) trend yönünde kırılım (BO): hacimli, güçlü kapanış, önünde yer var
        hi, lo = max(x["h"] for x in prev), min(x["l"] for x in prev)
        need_vol = c["range_bo_vol"] if exception else c["bo_vol"]
        if c.get("enable_bo", True) and rng > 0 and vr >= need_vol and rng <= 2.6 * a:
            pos = (last["c"] - last["l"]) / rng
            if (s == 1 and last["c"] > hi and pos >= 0.7) or (s == -1 and last["c"] < lo and pos <= 0.3):
                adx_ok = (ts_.get("adx") or 0) >= 18 or exception is not None
                if adx_ok:
                    stop = (last["l"] - 0.2 * a) if s == 1 else (last["h"] + 0.2 * a)
                    q = 1.0 + (0.5 if vr >= 2.5 else 0.0) + (0.5 if (ts_.get("adx") or 0) >= 25 else 0.0)
                    bo = {"type": "BO", "stop": stop, "zone": hi if s == 1 else lo, "zone_name": "kırılım", "q": q,
                          "notes": [f"{c['look']} mumluk {'zirve' if s == 1 else 'dip'} kırılımı, hacim {vr:.1f}x"]}
                    if cand is None or bo["q"] > cand["q"]:
                        cand = bo
        if cand is None:
            continue
        # ---- stop / hedef / yer kontrolü
        stop = cand["stop"]
        stop_d = abs(price - stop)
        stop_d = max(stop_d, c["min_stop_atr"] * a, price * c["min_stop_pct"] / 100)
        if stop_d > c["max_stop_atr"] * a:
            why = f"stop çok uzak ({stop_d / a:.1f} ATR): giriş geç kalınmış"
            continue
        stop = price - s * stop_d
        found = _nearest_level(levels, price, s, 0.3 * a, 2.0)
        room = None
        if found:
            room = found[0] - 0.15 * a                      # seviyenin hemen önüne hedef
            if room < c["min_rr2"] * stop_d:
                why = (f"hemen önde {'direnç' if s == 1 else 'destek'} var: yer {room / stop_d:.1f}R "
                       f"(min {c['min_rr2']}R), kovalamıyorum")
                continue
            rr2 = min(room / stop_d, c["max_rr2"])
        else:
            rr2 = 3.0
        tp1 = price + s * c["tp1_r"] * stop_d
        tp2 = price + s * rr2 * stop_d
        # ---- puan
        sc, notes = 0.0, list(cand["notes"])
        if exception:
            sc += 0.5
            notes.append("yatay piyasada aralık kırılımı (yarım risk)")
        else:
            adx_v = ts_.get("adx") or 0
            tr_pts = 2.0 if adx_v >= 25 else 1.5 if adx_v >= 18 else 1.0
            sc += tr_pts
            notes.append(f"4s trend {'yukarı' if s == 1 else 'aşağı'} (ADX {adx_v:.0f})")
        if hs_["dir"] == ("up" if s == 1 else "down"):
            sc += 1.0
            notes.append("günlük trend aynı yönde")
        elif hs_["dir"] == "range":
            notes.append("günlük trend yatay")
        sc += cand["q"]
        if macd and len(macd) > 2:
            if macd[-1] * s > 0 or macd[-1] * s > macd[-2] * s:
                sc += 0.5
                notes.append("MACD momentumu yönde")
        if vr >= 2.5:
            sc += 1.0
        elif vr >= 1.5:
            sc += 0.5
        if rr2 >= 3.0:
            sc += 0.5
        elif rr2 >= 2.2:
            sc += 0.25
        notes.append(f"yer: TP2 {rr2:.1f}R" + (f" (önde {'direnç' if s == 1 else 'destek'} {found[1]['price']:.6g})" if found else ""))
        if vr >= 1.5:
            notes.append(f"hacim {vr:.1f}x")
        if sc < c["min_strength"]:
            why = f"kalite düşük ({sc:.1f} < {c['min_strength']})"
            continue
        chg1 = (cl[-1] / cl[-2] - 1) * 100
        chg4 = (cl[-1] / cl[-5] - 1) * 100
        setup = {"dir": d, "strength": round(sc, 2), "vr": vr, "chg1": chg1, "chg4": chg4, "rsi": r14,
                 "atr": a, "atr_pct": a / price * 100, "price": price,
                 "brk": ("up" if s == 1 else "down") if cand["type"] == "BO" else None,
                 "notes": notes, "ts": last["ts"], "setup": cand["type"], "stop": stop, "tp1": tp1, "tp2": tp2,
                 "rr2": rr2, "stop_d": stop_d, "t_dir": ts_["dir"], "h_dir": hs_["dir"], "adx": ts_.get("adx"),
                 "exception": exception, "setup_zone": cand["zone"], "setup_zone_name": cand["zone_name"],
                 "macd_hist": macd[-1] if macd and len(macd) > 1 else None,
                 "macd_prev": macd[-2] if macd and len(macd) > 1 else None,
                 "levels": _near_levels(levels, price)}
        if best is None or setup["strength"] > best["strength"]:
            best = setup
    if best is None:
        return None, why
    return best, None


def _near_levels(levels, price, n=2):
    above = sorted((z for z in levels if z["price"] > price and z["s"] >= 2.0), key=lambda z: z["price"] - price)[:n]
    below = sorted((z for z in levels if z["price"] < price and z["s"] >= 2.0), key=lambda z: price - z["price"])[:n]
    f = lambda z: {"price": round(z["price"], 8), "strength": round(z["s"], 1), "tf": z["tf"]}
    return {"resistance": [f(z) for z in above], "support": [f(z) for z in below]}


# ------------------------------------------------------------------ işlem yönetimi
def advance_trade(tr, candles, fee_pct=0.12):
    """Açık işlemi yeni (kapanmış) mumlarla ilerletir. Muhafazakar: aynı mumda stop ve hedef
    birlikte görünürse stop sayılır.
    tr alanları: dir, entry, stop, tp1 (opsiyonel), target (=TP2), tp1_r.
    Aşama 0: ilk stop geçerli. TP1'e ulaşınca pozisyonun yarısı kapanır, stop girişe çekilir (aşama 1).
    Kapanırsa sonuç alanlarını yazar ve True döner."""
    long = tr["dir"] == "LONG"
    risk = abs(tr["entry"] - tr["stop"])
    tp1 = tr.get("tp1")
    for c in candles:
        tp1_this_bar = False
        if not tr.get("tp1_hit"):
            if (c["l"] <= tr["stop"]) if long else (c["h"] >= tr["stop"]):
                return _close(tr, tr["stop"], "stop", c["ts"], risk, fee_pct)
            if tp1 is not None and ((c["h"] >= tp1) if long else (c["l"] <= tp1)):
                tr["tp1_hit"] = True
                tr["tp1_ts"] = c["ts"]
                tp1_this_bar = True
        else:
            if (c["l"] <= tr["entry"]) if long else (c["h"] >= tr["entry"]):
                return _close(tr, tr["entry"], "başa baş (TP1 sonrası)", c["ts"], risk, fee_pct)
        # Mum OHLC sırası bilinmediğinden aynı mumda TP1 ve TP2'yi
        # gerçekleşmiş sayma; TP2 için sonraki kapanmış mum teyit etsin.
        if (tr.get("tp1_hit") and not tp1_this_bar) or tp1 is None:
            if (c["h"] >= tr["target"]) if long else (c["l"] <= tr["target"]):
                return _close(tr, tr["target"], "hedef", c["ts"], risk, fee_pct)
    return False


def _close(tr, px, reason, ts, risk, fee_pct):
    d = 1 if tr["dir"] == "LONG" else -1
    rem = d * (px - tr["entry"]) / risk
    gross = (0.5 * tr.get("tp1_r", 1.0) + 0.5 * rem) if tr.get("tp1_hit") else rem
    stop_pct = risk / tr["entry"] * 100
    fee_r = tr.get("fee_pct", fee_pct) / stop_pct
    tr.update(status="closed", reason=reason, exit=px, closed_ts=ts,
              r_gross=round(gross, 4), fee_r=round(fee_r, 4), r_net=round(gross - fee_r, 4))
    return True


def mark_expired(tr, px, ts, fee_pct=0.12, reason="süre doldu"):
    risk = abs(tr["entry"] - tr["stop"])
    return _close(tr, px, reason, ts, risk, fee_pct)
