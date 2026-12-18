"""Smart Money Concepts (SMC) - MEKANİK, test edilebilir tanımlar. Ağ yok, sadece mum listeleri.

SMC normalde yoruma dayalıdır; burada her kavram sabit bir kurala bağlandı ki sonuç tekrarlanabilsin
ve kart sonuçlarıyla karşılaştırılabilsin (SMC destekli kartlar gerçekten daha mı iyi?).

Mum biçimi: {"ts","o","h","l","c","qv"}  (eskiden yeniye, hepsi KAPANMIŞ mum)

Tanımlar
  Swing      : fraktal (n mum solda/sağda daha düşük/yüksek)
  BOS/CHoCH  : kapanışla son swing'in kırılması. Mevcut yöne devam = BOS, ters yöne ilk kırılım = CHoCH
  FVG        : 3 mumluk dengesizlik boşluğu (>= 0.2 ATR), kapanışla tamamen geçilmedikçe geçerli
  Order Block: güçlü itkiden (>= 1.2 ATR, 3 mum içinde) önceki son ters mum; kapanışla delinmedikçe geçerli
  Likidite   : eşit tepe/dipler (EQH/EQL) ve fitille alınıp geri dönülen swing (sweep)
  Premium/Discount: son 60 mumluk aralığın %50'sinin altı discount, üstü premium
"""
from engine import atr_abs

SWING_N = 2
RANGE_BARS = 60


def swings(cs, n=SWING_N):
    out = []
    for i in range(n, len(cs) - n):
        h, l = cs[i]["h"], cs[i]["l"]
        if all(h > cs[j]["h"] for j in range(i - n, i)) and all(h >= cs[j]["h"] for j in range(i + 1, i + n + 1)):
            out.append({"i": i, "kind": "H", "price": h})
        if all(l < cs[j]["l"] for j in range(i - n, i)) and all(l <= cs[j]["l"] for j in range(i + 1, i + n + 1)):
            out.append({"i": i, "kind": "L", "price": l})
    return out


def structure(cs, n=SWING_N):
    """Piyasa yapısı: bias (bull/bear/None) ve BOS/CHoCH olayları."""
    sw = swings(cs, n)
    by_conf = {}
    for s in sw:
        by_conf.setdefault(s["i"] + n, []).append(s)
    hi = lo = None
    bias, events = None, []
    for j in range(len(cs)):
        for s in by_conf.get(j, []):
            if s["kind"] == "H":
                hi = s
            else:
                lo = s
        c = cs[j]["c"]
        if hi and c > hi["price"]:
            events.append({"type": "CHoCH" if bias == "bear" else "BOS", "dir": "bull", "level": hi["price"], "i": j})
            bias, hi = "bull", None
        elif lo and c < lo["price"]:
            events.append({"type": "CHoCH" if bias == "bull" else "BOS", "dir": "bear", "level": lo["price"], "i": j})
            bias, lo = "bear", None
    return {"bias": bias, "events": events, "swings": sw}


def fvgs(cs, atr, lookback=100, min_atr=0.2):
    """Henüz kapanışla geçilmemiş (dolmamış) boşluklar."""
    out, n = [], len(cs)
    for i in range(max(2, n - lookback), n):
        a, c = cs[i - 2], cs[i]
        if c["l"] > a["h"] and c["l"] - a["h"] >= min_atr * atr:
            lo, hi, kind = a["h"], c["l"], "bull"
            filled = any(x["c"] < lo for x in cs[i + 1:])
        elif c["h"] < a["l"] and a["l"] - c["h"] >= min_atr * atr:
            lo, hi, kind = c["h"], a["l"], "bear"
            filled = any(x["c"] > hi for x in cs[i + 1:])
        else:
            continue
        if not filled:
            out.append({"kind": kind, "lo": lo, "hi": hi, "i": i, "age": n - 1 - i, "src": "FVG"})
    return out


def order_blocks(cs, atr, lookback=120, disp_atr=1.2):
    """Yükseliş OB: güçlü yukarı itkiden önceki son düşüş mumu (bölge: dip fitil - gövde tepesi).
    Düşüş OB: aşağı itkiden önceki son yükseliş mumu (bölge: gövde dibi - tepe fitil).
    Sonraki bir mum bölgenin ötesinde kapanırsa OB delinmiş sayılır."""
    out, n = [], len(cs)
    for i in range(max(1, n - lookback), n - 1):
        c, nxt = cs[i], cs[i + 1:i + 4]
        if not nxt:
            continue
        if c["c"] < c["o"] and max(x["h"] for x in nxt) - c["h"] >= disp_atr * atr and any(x["c"] > c["h"] for x in nxt):
            lo, hi = c["l"], c["o"]
            if not any(x["c"] < lo for x in cs[i + 4:]):
                out.append({"kind": "bull", "lo": lo, "hi": hi, "i": i, "age": n - 1 - i, "src": "OB"})
        elif c["c"] > c["o"] and c["l"] - min(x["l"] for x in nxt) >= disp_atr * atr and any(x["c"] < c["l"] for x in nxt):
            lo, hi = c["o"], c["h"]
            if not any(x["c"] > hi for x in cs[i + 4:]):
                out.append({"kind": "bear", "lo": lo, "hi": hi, "i": i, "age": n - 1 - i, "src": "OB"})
    return out


def equal_levels(cs, atr, tol=0.15, lookback=100, n=SWING_N):
    """Eşit tepe/dip kümeleri (likidite havuzu); henüz alınmamış olanlar."""
    sw = [s for s in swings(cs, n) if s["i"] >= len(cs) - lookback]
    res = {"EQH": [], "EQL": []}
    for kind, key in (("H", "EQH"), ("L", "EQL")):
        pts = sorted((s for s in sw if s["kind"] == kind), key=lambda s: s["price"])
        group = []
        for s in pts + [None]:
            if s is not None and (not group or s["price"] - group[-1]["price"] <= tol * atr):
                group.append(s)
                continue
            if len(group) >= 2:
                level = max(g["price"] for g in group) if kind == "H" else min(g["price"] for g in group)
                last_i = max(g["i"] for g in group)
                later = cs[last_i + 1:]
                swept = (any(x["h"] > level + 0.05 * atr for x in later) if kind == "H"
                         else any(x["l"] < level - 0.05 * atr for x in later))
                if not swept:
                    res[key].append({"price": level, "n": len(group)})
            group = [s] if s is not None else []
    return res


def recent_sweep(cs, atr, within=8, n=SWING_N):
    """Son `within` mumda: swing dibi/tepesi fitille alınıp aynı mumda geri kapanış (stop avı)."""
    sw, N = swings(cs, n), len(cs)
    for j in range(N - 1, max(N - 1 - within, 0), -1):
        c = cs[j]
        for s in sorted(sw, key=lambda s: -s["i"]):
            if s["i"] + n >= j or j - s["i"] > 80:
                continue
            if s["kind"] == "L" and c["l"] < s["price"] - 0.02 * atr and c["c"] > s["price"]:
                return {"dir": "bull", "level": s["price"], "ext": c["l"], "age": N - 1 - j}
            if s["kind"] == "H" and c["h"] > s["price"] + 0.02 * atr and c["c"] < s["price"]:
                return {"dir": "bear", "level": s["price"], "ext": c["h"], "age": N - 1 - j}
    return None


def _zone_distance(z, price):
    if z["lo"] <= price <= z["hi"]:
        return 0.0
    return z["lo"] - price if price < z["lo"] else price - z["hi"]


def analyze(cs, direction, c4=None, atr=None):
    """Yön için SMC görünümü. Dönüş: checks [(ikon, metin)], pos/neg sayıları, verdict, bölgeler, hedefler."""
    if len(cs) < 60:
        return None
    price = cs[-1]["c"]
    atr = atr or atr_abs(cs)
    if not atr:
        return None
    long = direction == "LONG"
    want = "bull" if long else "bear"
    st = structure(cs)
    checks = []

    # 1) 1s piyasa yapısı
    last = st["events"][-1] if st["events"] else None
    if st["bias"] is None:
        checks.append(("➖", "yapı: net BOS/CHoCH yok"))
    elif st["bias"] == want:
        ev = f"{last['type']} {'↑' if last['dir'] == 'bull' else '↓'}"
        checks.append(("✅", f"yapı yönü destekliyor (son olay {ev}, {len(cs) - 1 - last['i']} mum önce)"))
    else:
        ev = f"{last['type']} {'↑' if last['dir'] == 'bull' else '↓'}"
        checks.append(("❌", f"yapı ters (son olay {ev}, {len(cs) - 1 - last['i']} mum önce)"))

    # 2) 4s yapı
    if c4 and len(c4) >= 40:
        b4 = structure(c4)["bias"]
        if b4 is None:
            checks.append(("➖", "4s yapı: net değil"))
        elif b4 == want:
            checks.append(("✅", "4s yapı aynı yönde"))
        else:
            checks.append(("❌", "4s yapı ters yönde"))

    # 3) Premium / discount
    win = cs[-RANGE_BARS:]
    rng_hi, rng_lo = max(x["h"] for x in win), min(x["l"] for x in win)
    pos = (price - rng_lo) / (rng_hi - rng_lo) if rng_hi > rng_lo else 0.5
    pd = {"pos": pos, "hi": rng_hi, "lo": rng_lo, "eq": (rng_hi + rng_lo) / 2}
    good = pos if not long else 1 - pos            # 1'e yakın = yön için ucuz taraf
    if good >= 0.5:
        checks.append(("✅", f"{'discount' if long else 'premium'} bölgesi (aralığın %{pos * 100:.0f}'inde): {'alış' if long else 'satış'} için uygun taraf"))
    elif good >= 0.4:
        checks.append(("➖", f"denge civarı (aralığın %{pos * 100:.0f}'inde)"))
    else:
        checks.append(("❌", f"{'premium' if long else 'discount'} bölgesi (aralığın %{pos * 100:.0f}'inde): {'alış pahalı' if long else 'satış ucuz'}"))

    # 4) Giriş bölgesi (OB / FVG) ve karşı bölge
    zones = order_blocks(cs, atr) + fvgs(cs, atr)
    mine = [z for z in zones if z["kind"] == want and _zone_distance(z, price) <= 3 * atr]
    mine.sort(key=lambda z: (_zone_distance(z, price), 0 if z["src"] == "OB" else 1))
    entry_zone = mine[0] if mine else None
    if entry_zone:
        dist = _zone_distance(entry_zone, price) / atr
        if dist <= 0.5:
            checks.append(("✅", f"fiyat {'yükseliş' if long else 'düşüş'} {entry_zone['src']} bölgesinde/yanında ({entry_zone['lo']:.8g}–{entry_zone['hi']:.8g})"))
        else:
            checks.append(("➖", f"en yakın {entry_zone['src']} {entry_zone['lo']:.8g}–{entry_zone['hi']:.8g}, fiyattan {dist:.1f} ATR uzak"))
    else:
        checks.append(("➖", "3 ATR içinde uygun OB/FVG yok"))
    opp = [z for z in zones if z["kind"] != want and _zone_distance(z, price) <= 1.0 * atr and
           ((z["lo"] >= price - 0.1 * atr) if long else (z["hi"] <= price + 0.1 * atr))]
    if opp:
        z = min(opp, key=lambda z: _zone_distance(z, price))
        checks.append(("❌", f"karşı {z['src']} çok yakın ({z['lo']:.8g}–{z['hi']:.8g}): {'direnç' if long else 'destek'} gibi çalışabilir"))

    # 5) Likidite avı
    sw = recent_sweep(cs, atr)
    if sw and sw["dir"] == want:
        checks.append(("✅", f"{'alt' if long else 'üst'} likidite alındı ({sw['level']:.8g}) ve geri dönüldü ({sw['age']} mum önce)"))
    elif sw:
        checks.append(("❌", f"{'üst' if long else 'alt'} likidite alınıp ters dönüş var ({sw['level']:.8g}, {sw['age']} mum önce)"))
    else:
        checks.append(("➖", "son 8 mumda belirgin likidite avı yok"))

    eq = equal_levels(cs, atr)
    if long:
        above = sorted((x for x in eq["EQH"] if x["price"] > price), key=lambda x: x["price"] - price)
        liq_target = above[0] if above else None
    else:
        below = sorted((x for x in eq["EQL"] if x["price"] < price), key=lambda x: price - x["price"])
        liq_target = below[0] if below else None

    inval = None
    if entry_zone:
        inval = entry_zone["lo"] - 0.1 * atr if long else entry_zone["hi"] + 0.1 * atr
    elif sw and sw["dir"] == want:
        inval = sw["ext"] - 0.1 * atr if long else sw["ext"] + 0.1 * atr

    pos_n = sum(1 for i, _ in checks if i == "✅")
    neg_n = sum(1 for i, _ in checks if i == "❌")
    verdict = ("destekliyor" if pos_n >= 3 and neg_n == 0 else
               "desteklemiyor" if neg_n >= 2 or (neg_n >= 1 and pos_n <= 1) else "kısmen destekliyor")
    return {"checks": checks, "pos": pos_n, "neg": neg_n, "verdict": verdict, "bias": st["bias"],
            "entry_zone": entry_zone, "liq_target": liq_target, "invalidation": inval,
            "pd": pd, "sweep": sw}
