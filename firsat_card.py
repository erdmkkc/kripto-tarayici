"""Coin fırsat kartı: plan (giriş aralığı, stop, TP, ekleme), gösterge/SMC/hacim değerlendirmesi, haber riski.

Ağ yok, saf fonksiyonlar (test edilebilir). scan.py bu modülü çağırır.
Kart bilgi amaçlıdır: emir açmaz. Karar sende.
"""
from datetime import datetime, timedelta, timezone

TR_TZ = timezone(timedelta(hours=3))
RISK_TAGS = {"güvenlik", "regülasyon", "listeleme", "token kilidi"}
TREND_TR = {"up": "yükseliş", "down": "düşüş", "range": "yatay"}


def fmt_price(p):
    return f"{p:,.0f}" if p >= 1000 else f"{p:,.2f}" if p >= 1 else f"{p:.5f}" if p >= 0.01 else f"{p:.7f}"


def tr_time(ms, fmt="%d.%m %H:%M"):
    return datetime.fromtimestamp(ms / 1000, TR_TZ).strftime(fmt)


def ago(ms, now_ms):
    m = max(0, (now_ms - ms) // 60000)
    return f"{m} dk önce" if m < 60 else f"{m // 60} sa önce"


def _align(direction, trend):
    if trend not in ("up", "down"):
        return "➖"
    return "✅" if (trend == "up") == (direction == "LONG") else "❌"


# ------------------------------------------------------------------ göstergeler
def indicator_checks(direction, tech, btc, cfg, funding, oi_change, exch_conf):
    long = direction == "LONG"
    sign = 1 if long else -1
    out = []
    t_dir, h_dir = tech.get("t_dir"), tech.get("h_dir")
    out.append((_align(direction, t_dir), f"4s trend: {TREND_TR.get(t_dir, 'veri yok')}"))
    out.append((_align(direction, h_dir), f"günlük trend: {TREND_TR.get(h_dir, 'veri yok')}"))
    adx = tech.get("adx")
    if adx is None:
        out.append(("➖", "ADX: veri yok"))
    else:
        out.append(("✅" if adx >= 25 else "➖" if adx >= 18 else "❌",
                    f"ADX {adx:.0f}: {'trend güçlü' if adx >= 25 else 'orta' if adx >= 18 else 'trend zayıf/yatay'}"))
    r = tech.get("rsi")
    if r is None:
        out.append(("➖", "RSI: veri yok"))
    else:
        if long:
            icon = "✅" if 45 <= r <= 70 else "❌" if (r >= 75 or r < 35) else "➖"
        else:
            icon = "✅" if 30 <= r <= 55 else "❌" if (r <= 25 or r > 65) else "➖"
        out.append((icon, f"RSI {r:.0f}: " + {"✅": "uygun bölge", "❌": "aşırı/ters bölge", "➖": "nötr"}[icon]))
    mh, mp = tech.get("macd_hist"), tech.get("macd_prev")
    if mh is None:
        out.append(("➖", "MACD: veri yok"))
    else:
        ok = mh * sign > 0 or (mp is not None and (mh - mp) * sign > 0)
        out.append(("✅" if ok else "❌", "MACD histogramı " + ("yönü destekliyor/toparlıyor" if ok else "ters yönde")))
    vr = tech.get("vr")
    if vr is None:
        out.append(("➖", "hacim: veri yok"))
    elif tech.get("setup") == "PB":
        out.append(("✅" if vr >= 1.2 else "➖", f"son saat hacmi {vr:.2f}x ortalama (geri çekilme için eşik 1.2x)"))
    else:
        need = cfg["range_bo_vol"] if tech.get("exception") else cfg["bo_vol"]
        out.append(("✅" if vr >= need else "❌", f"son saat hacmi {vr:.2f}x ortalama (kırılım için eşik {need:.1f}x)"))
    out.append((_align(direction, (btc or {}).get("t")), f"BTC 4s rejimi: {TREND_TR.get((btc or {}).get('t'), 'veri yok')}"))
    if funding is None:
        out.append(("➖", "funding: veri yok"))
    else:
        crowded = (long and funding > 0.05) or (not long and funding < -0.05)
        calm = (long and funding <= 0.01) or (not long and funding >= 0.0)
        out.append(("❌" if crowded else "✅" if calm else "➖",
                    f"funding {funding:+.4f}%: " + ("kalabalık taraf (squeeze riski)" if crowded else "işlem kalabalık değil" if calm else "hafif kalabalık")))
    if oi_change is not None and oi_change > 2 and tech.get("chg4", 0) * sign > 0:
        out.append(("✅", f"açık pozisyon (OI) {oi_change:+.1f}%: harekete yeni para giriyor"))
    n_conf, n_other = exch_conf
    if n_other:
        out.append(("✅" if n_conf * 2 >= n_other else "❌", f"diğer borsalar: {n_conf}/{n_other} aynı yönde"))
    return out


def summarize_checks(checks, strong_min=5):
    pos = sum(1 for i, _ in checks if i == "✅")
    neg = sum(1 for i, _ in checks if i == "❌")
    mid = len(checks) - pos - neg
    verdict = ("destekliyor" if neg == 0 and pos >= strong_min else
               "desteklemiyor" if neg >= 3 else "kısmen destekliyor")
    return pos, mid, neg, verdict


# ------------------------------------------------------------------ haber / takvim
def assess_news(name, direction, coin_news, all_news, news_ok, n_feeds, events, calendar_ok, now_ms,
                before_min=90, after_min=30):
    """level: ok | warn | danger. 'ok' bile risk olmadığının garantisi değildir (2 RSS kaynağı + anahtar kelime)."""
    sign = 1 if direction == "LONG" else -1
    level, notes = 0, []
    if n_feeds and len(news_ok) == 0:
        level = max(level, 1)
        notes.append("haber kaynaklarına ulaşılamadı: haber riski kontrol EDİLEMEDİ")
    for it in coin_news:
        s = it.get("sent", 0) * sign
        tags = set(it.get("tags", []))
        if s < 0:
            if tags & RISK_TAGS or s <= -2:
                level = 2
                notes.append(f"işlem yönüne ters güçlü haber ({', '.join(sorted(tags)) or 'duygu'}): " + it["title"][:110])
            else:
                level = max(level, 1)
                notes.append("işlem yönüne ters haber: " + it["title"][:110])
    for it in all_news:
        if name in it.get("coins", ()) or level == 2:
            continue
        if set(it.get("tags", [])) & {"güvenlik", "regülasyon", "makro"} and it.get("sent", 0) * sign <= -2:
            level = max(level, 1)
            notes.append("genel piyasa haberi ters yönde: " + it["title"][:110])
            break
    if not calendar_ok or events is None:
        level = max(level, 1)
        notes.append("makro takvim alınamadı: veri riski kontrol EDİLEMEDİ")
    else:
        nearest = None
        for e in events:
            dt = (e["ts"] - now_ms) / 60000
            if -after_min <= dt <= before_min:
                level = 2
                rel = f"{int(dt)} dk sonra" if dt >= 0 else f"{int(-dt)} dk önce"
                notes.append(f"yüksek etkili ABD verisi {rel}: {e.get('title', '?')} ({tr_time(e['ts'], '%H:%M')} TSİ)")
            elif before_min < dt <= 24 * 60 and (nearest is None or e["ts"] < nearest["ts"]):
                nearest = e
        if nearest and level < 2:
            level = max(level, 1)
            hrs = (nearest["ts"] - now_ms) / 3600_000
            notes.append(f"{hrs:.0f} sa sonra yüksek etkili ABD verisi: {nearest.get('title', '?')} "
                         f"({tr_time(nearest['ts'])} TSİ); öncesinde pozisyonu küçük tut ya da kapat")
    if not notes:
        notes.append("bu coine ait olumsuz başlık bulunmadı")
    return {"level": ("ok", "warn", "danger")[level], "notes": notes}


# ------------------------------------------------------------------ plan
def entry_plan(direction, plan, tech, view, band_lo_k=0.35, band_hi_k=0.10):
    long = direction == "LONG"
    s = 1 if long else -1
    entry, stop = plan["entry"], plan["stop"]
    sd = abs(entry - stop)
    atr = tech.get("atr") or sd
    if long:
        lo, hi, chase = entry - band_lo_k * sd, entry + band_hi_k * sd, entry + band_hi_k * sd
    else:
        lo, hi, chase = entry - band_hi_k * sd, entry + band_lo_k * sd, entry - band_hi_k * sd
    tp1, tp2 = plan.get("tp1", entry), plan["target"]
    risk_c = abs(chase - stop)
    rr1 = s * (tp1 - chase) / risk_c if risk_c > 0 else 0.0
    rr2 = s * (tp2 - chase) / risk_c if risk_c > 0 else 0.0

    lv = tech.get("levels") or {}
    beyond_kind = "resistance" if long else "support"
    cands = [(z["price"] - s * 0.15 * atr, f"{'direnç' if long else 'destek'} {fmt_price(z['price'])} öncesi")
             for z in lv.get(beyond_kind, []) if s * (z["price"] - tp2) > 0.002 * tp2]
    if view and view.get("liq_target") and s * (view["liq_target"]["price"] - tp2) > 0.002 * tp2:
        p = view["liq_target"]["price"]
        cands.append((p - s * 0.1 * atr, f"{'EQH' if long else 'EQL'} likiditesi {fmt_price(p)} öncesi"))
    tp3 = min(cands, key=lambda x: s * (x[0] - tp2)) if cands else None

    # Ek-1: geri çekilmede ekleme (stop AYNI kalır). Bölge: stop ile aralık arasında.
    far_edge = stop + s * 0.3 * sd                       # stopa bu kadar yaklaşma
    near_edge = lo - s * 0.05 * sd if long else hi + s * 0.05 * sd
    rng_lo, rng_hi = (far_edge, near_edge) if long else (near_edge, far_edge)
    ek1 = None
    ez = view.get("entry_zone") if view else None
    options = []
    if ez:
        options.append((ez["lo"], ez["hi"], f"SMC {ez['src']}"))
    if tech.get("setup_zone") is not None:
        p = tech["setup_zone"]
        options.append((p - 0.1 * atr, p + 0.1 * atr, tech.get("setup_zone_name") or "kurulum seviyesi"))
    for z in lv.get("support" if long else "resistance", []):
        options.append((z["price"] - 0.1 * atr, z["price"] + 0.1 * atr, f"{'destek' if long else 'direnç'} (güç {z['strength']:.1f})"))
    for zlo, zhi, label in options:
        a, b = max(zlo, rng_lo), min(zhi, rng_hi)
        if a < b:
            ek1 = {"lo": a, "hi": b, "label": label}
            break
    ek2 = {"lo": tp1 - 0.15 * atr, "hi": tp1 + 0.15 * atr}

    notional_split = None
    if ek1 and plan.get("risk"):
        e1, e2 = entry, (ek1["lo"] + ek1["hi"]) / 2
        r1, r2 = abs(e1 - stop) / e1, abs(e2 - stop) / e2
        total = plan["risk"] / (0.5 * (r1 + r2)) if (r1 + r2) > 0 else None
        if total:
            notional_split = {"total": total, "avg_entry": (e1 + e2) / 2}
    return {"lo": min(lo, hi), "hi": max(lo, hi), "chase": chase, "sd": sd, "tp1": tp1, "tp2": tp2,
            "tp3": tp3, "rr1": rr1, "rr2": rr2, "ek1": ek1, "ek2": ek2, "split": notional_split}


# ------------------------------------------------------------------ kart
def build_card(k, name, direction, plan, tech, view, news, now_ms, market_price, market_ts, spread_pct,
               volume_24h, btc, score, funding, oi_change, exch_conf, confirm5, corr_note, coin_news):
    """k: sabitler sözlüğü (BALANCE, RISK_PCT, MIN_SCORE, MIN_VOL, MIN_RESEARCH_VOL, MAX_SPREAD, FEE, CFG).
    Dönüş: {"text", "verdict": green|yellow|red, "reasons", "plan", "meta"}"""
    long = direction == "LONG"
    s = 1 if long else -1
    ep = entry_plan(direction, plan, tech, view)
    checks = indicator_checks(direction, tech, btc, k["CFG"], funding, oi_change, exch_conf)
    ipos, imid, ineg, iverdict = summarize_checks(checks)
    nv = news
    red, yellow = [], []

    # canlı fiyat geçerliliği
    live = market_price if market_price and market_price > 0 else None
    stop = plan["stop"]
    if live is None:
        yellow.append("canlı fiyat alınamadı; planın güncelliği doğrulanamadı")
    else:
        if s * (live - ep["chase"]) > 0:
            red.append("fiyat giriş aralığını terk etti (kovalama): geri çekilme bekle")
        elif s * (ep["tp1"] - live) <= 0:
            red.append("fiyat TP1'e ulaşmış: fırsat kaçtı")
        elif s * (live - stop) <= 0.25 * ep["sd"]:
            red.append("fiyat stopa çok yakın/altında: plan geçersiz")
        elif s * (live - (ep["lo"] if long else ep["hi"])) < 0:
            yellow.append("fiyat giriş aralığının altında/üstünde (stopa yaklaşmış): dönüş teyidi bekle")
    if ep["rr2"] < 1.0:
        red.append(f"kovalama sınırından TP2 yalnızca {ep['rr2']:.1f}R")
    elif ep["rr2"] < 1.5:
        yellow.append(f"kovalama sınırından TP2 {ep['rr2']:.1f}R (zayıf)")

    # haber
    if nv["level"] == "danger":
        red.append("haber/takvim riski yüksek")
    elif nv["level"] == "warn":
        yellow.append("haber/takvim dikkat gerektiriyor")

    # likidite/spread/puan
    if volume_24h is None or volume_24h < k["MIN_VOL"]:
        yellow.append("24s hacim işlem tabanının altında")
    if spread_pct is None or spread_pct > k["MAX_SPREAD"]:
        yellow.append("alış-satış farkı yüksek/veri yok")
    if score < k["MIN_SCORE"]:
        yellow.append(f"tarayıcı puanı {score:.1f} < {k['MIN_SCORE']:.1f}")
    if iverdict == "desteklemiyor":
        yellow.append("göstergelerin çoğu ters")
    elif iverdict == "kısmen destekliyor":
        yellow.append("göstergeler kısmen destekliyor")
    if view:
        if view["verdict"] == "desteklemiyor":
            yellow.append("SMC desteklemiyor")
        elif view["verdict"] == "kısmen destekliyor":
            yellow.append("SMC kısmen destekliyor")
    corr_bad = "tavan" in (corr_note or "") and "aşıyor" in (corr_note or "")
    if corr_bad:
        yellow.append("korelasyonlu açık pozisyon riski")

    verdict = "red" if red else "yellow" if yellow else "green"
    head = {"green": "🟢 KOŞULLU UYGUN — ana filtreler geçti; garanti değildir",
            "yellow": "🟡 DİKKATLİ İZLE — " + "; ".join(yellow),
            "red": "🔴 UYGUN DEĞİL — " + "; ".join(red)}[verdict]
    icon = "🟢" if long else "🔴"
    setup_name = "geri çekilme" if tech.get("setup") == "PB" else "kırılım"
    sd_pct = ep["sd"] / plan["entry"] * 100

    def pct(p):
        return s * (p - plan["entry"]) / plan["entry"] * 100

    L = ["━━━━━━━━━━━━━━━━",
         f"🧭 FIRSAT • {icon} {direction} • {name}/USDT",
         f"Karar: {head}",
         f"Kurulum: {setup_name} ({tech.get('setup', '?')}) • tarayıcı puanı {score:.1f}/10 (kazanma olasılığı değildir)",
         f"Son kapanan 1s mum: {tr_time(tech['ts'] + 3600_000, '%d.%m %H:%M')} TSİ • kapanış {fmt_price(plan['entry'])}"
         + (f" • OKX şimdi {fmt_price(live)} ({tr_time(market_ts, '%H:%M')})" if live else ""),
         "", "📍 PLAN",
         f"Giriş aralığı: {fmt_price(ep['lo'])} – {fmt_price(ep['hi'])}  ({'üst' if long else 'alt'} uç = kovalama sınırı; dışına kaçarsa girme)",
         f"Stop: {fmt_price(stop)}  ({pct(stop):.2f}%, kaldıraçsız)",
         f"TP1: {fmt_price(ep['tp1'])}  ({pct(ep['tp1']):+.2f}%) → yarısını kapat, stop'u girişe çek",
         f"TP2: {fmt_price(ep['tp2'])}  ({pct(ep['tp2']):+.2f}%) → kalan yarı"]
    if ep["tp3"]:
        L.append(f"TP3 (isteğe bağlı): {fmt_price(ep['tp3'][0])}  ({ep['tp3'][1]})")
    L.append(f"R:R (kovalama sınırından): TP1 {ep['rr1']:.1f}R • TP2 {ep['rr2']:.1f}R • masraf payı ≈ {plan.get('fee_r', 0):.2f}R")
    if ep["ek1"]:
        e = ep["ek1"]
        L.append(f"Ek-1 (geri çekilmede, stop AYNI): {fmt_price(e['lo'])} – {fmt_price(e['hi'])}  [{e['label']}]")
    else:
        L.append("Ek-1: stop ile giriş aralığı arasında güvenilir bir ekleme bölgesi yok; ekleme yapma")
    L.append(f"Ek-2 (kârda, risksiz): TP1 alınıp stop girişteyse fiyat {fmt_price(ep['ek2']['lo'])} – {fmt_price(ep['ek2']['hi'])} "
             f"bandına geri dönüp tutunursa küçük ekleme. Zararda ekleme yok.")
    lev = plan["notional"] / k["BALANCE"]
    size = (f"Büyüklük: hesap {k['BALANCE']:.0f}$, risk %{k['RISK_PCT']:.1f} ≈ {plan['risk']:.1f}$ → pozisyon ≈ {plan['notional']:.0f}$ "
            f"(≈{lev:.1f}x kaldıraç)")
    L.append(size)
    if ep["split"]:
        L.append(f"Ek-1'i kullanacaksan planı 2 eşit parçaya böl (toplam ≈ {ep['split']['total']:.0f}$ = ≈{ep['split']['total'] / k['BALANCE']:.1f}x, parça başı ≈ {ep['split']['total'] / 2:.0f}$); "
                 f"ikisi de dolarsa ortalama giriş ≈ {fmt_price(ep['split']['avg_entry'])}, stopta toplam kayıp ≈ {plan['risk']:.1f}$.")

    lv = tech.get("levels") or {}

    def lvl(kind):
        z = lv.get(kind, [])
        return " • ".join(f"{fmt_price(x['price'])} (güç {x['strength']:.1f})" for x in z[:2]) or "doğrulanmış seviye bulunamadı"
    L += ["", "🧱 DESTEK / DİRENÇ", f"Destekler: {lvl('support')}", f"Dirençler: {lvl('resistance')}"]

    L += ["", f"📊 GÖSTERGELER: {ipos} ✅ / {imid} ➖ / {ineg} ❌ → {iverdict}"]
    L += [f"{i} {t}" for i, t in checks]

    if view:
        L += ["", f"🧠 SMC (1s, mekanik kurallar, kanıtlanmamış): {view['pos']} ✅ / {view['neg']} ❌ → {view['verdict']}"]
        L += [f"{i} {t}" for i, t in view["checks"]]
        if view["entry_zone"]:
            z = view["entry_zone"]
            L.append(f"SMC giriş bölgesi: {z['src']} {fmt_price(z['lo'])} – {fmt_price(z['hi'])}")
        if view["liq_target"]:
            L.append(f"Yakın likidite hedefi: {fmt_price(view['liq_target']['price'])} ({view['liq_target']['n']} eşit {'tepe' if long else 'dip'})")
        if view["invalidation"] is not None:
            bad = (view["invalidation"] < stop) if long else (view["invalidation"] > stop)
            L.append(f"SMC geçersizlik seviyesi: {fmt_price(view['invalidation'])}"
                     + (" (plan stopundan uzak: stop OB içinde kalabilir, dikkat)" if bad else " (plan stopu bunun içinde: tutarlı)"))
    else:
        L += ["", "🧠 SMC: hesaplanamadı (mum verisi yetersiz)"]

    rvol = tech.get("vr") or 0.0
    L += ["", "📈 HACİM / LİKİDİTE",
          f"Son saat hacmi: {rvol:.2f}x kendi 24s ortalaması",
          (f"24s toplam hacim: ${volume_24h / 1e6:.1f}M" if volume_24h is not None else "24s hacim: veri yok")
          + (f" • spread %{spread_pct:.3f}" if spread_pct is not None else " • spread: veri yok"),
          (f"5dk teyidi: ✅ aynı yönde {confirm5['setup']} kurulumu bulundu" if confirm5 else "5dk teyidi: yok"),
          corr_note]

    em = {"ok": "🟢", "warn": "🟡", "danger": "🔴"}[nv["level"]]
    L += ["", f"📰 HABER RİSKİ: {em} {'temiz görünüyor' if nv['level'] == 'ok' else 'dikkat' if nv['level'] == 'warn' else 'TEHLİKE'}"]
    L += ["• " + n for n in nv["notes"]]
    for it in sorted(coin_news, key=lambda x: -x["ts"])[:3]:
        e = "🟢" if it["sent"] > 0 else "🔴" if it["sent"] < 0 else "⚪"
        L.append(f"{e} {it['title'][:120]} ({it['src']}, {ago(it['ts'], now_ms)})" +
                 (f"\n  {it['link']}" if str(it.get("link", "")).startswith("https://") else ""))
    L.append("Not: haber kontrolü 2 RSS kaynağı + anahtar kelimedir; 'temiz' garanti değildir.")
    L += ["", "Bu bir emir veya işlem talimatı değildir. Bot işlem açmaz; kararı ve yönetimi sen yaparsın."]
    return {"text": "\n".join(L), "verdict": verdict, "reasons": red + yellow, "plan": ep,
            "meta": {"ind": iverdict, "smc": view["verdict"] if view else None,
                     "smc_pos": view["pos"] if view else None, "smc_neg": view["neg"] if view else None,
                     "news": nv["level"], "rr2_chase": round(ep["rr2"], 2)}}
