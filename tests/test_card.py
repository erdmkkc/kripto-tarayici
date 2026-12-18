import unittest

import firsat_card as fc
import scan

NOW = 1_800_000_000_000
CFG = {"bo_vol": 1.5, "range_bo_vol": 2.2}


def tech(**kw):
    t = {"dir": "LONG", "setup": "PB", "price": 100.0, "atr": 1.0, "ts": NOW - 3600_000, "vr": 1.4, "rsi": 55,
         "adx": 27, "t_dir": "up", "h_dir": "up", "macd_hist": 0.2, "macd_prev": 0.1, "chg4": 1.0,
         "setup_zone": 99.4, "setup_zone_name": "destek",
         "levels": {"support": [{"price": 99.4, "strength": 3.0, "tf": "E"}, {"price": 98.8, "strength": 2.5, "tf": "T"}],
                    "resistance": [{"price": 106.5, "strength": 3.0, "tf": "T"}, {"price": 110.0, "strength": 2.0, "tf": "G"}]}}
    t.update(kw)
    return t


def plan(direction="LONG"):
    if direction == "LONG":
        return {"entry": 100.0, "stop": 98.0, "tp1": 102.0, "target": 106.0, "notional": 150.0, "risk": 3.0, "fee_r": 0.06}
    return {"entry": 100.0, "stop": 102.0, "tp1": 98.0, "target": 94.0, "notional": 150.0, "risk": 3.0, "fee_r": 0.06}


K = {"BALANCE": 400, "RISK_PCT": 1.0, "MIN_SCORE": 6.0, "MIN_VOL": 8e6, "MAX_SPREAD": 0.08, "CFG": CFG}


def card(live=100.0, news=None, **kw):
    news = news or {"level": "ok", "notes": ["bu coine ait olumsuz başlık bulunmadı"]}
    return fc.build_card(K, "TEST", "LONG", plan(), tech(), None, news, NOW, live, NOW, 0.02, 90e6, {"t": "up"},
                         7.0, 0.005, 3.0, (1, 1), {"setup": "PB"}, "Korelasyon yok", [])


class EntryPlanTests(unittest.TestCase):
    def test_long_band_and_rr(self):
        ep = fc.entry_plan("LONG", plan(), tech(), None)
        self.assertAlmostEqual(ep["lo"], 99.3)
        self.assertAlmostEqual(ep["hi"], 100.2)
        self.assertAlmostEqual(ep["chase"], 100.2)
        self.assertAlmostEqual(ep["rr1"], (102 - 100.2) / 2.2, places=3)
        self.assertAlmostEqual(ep["rr2"], (106 - 100.2) / 2.2, places=3)
        self.assertLess(ep["lo"], ep["hi"])

    def test_short_band_mirrors(self):
        ep = fc.entry_plan("SHORT", plan("SHORT"), tech(dir="SHORT"), None)
        self.assertAlmostEqual(ep["lo"], 99.8)
        self.assertAlmostEqual(ep["hi"], 100.7)
        self.assertAlmostEqual(ep["chase"], 99.8)
        self.assertGreater(ep["rr2"], 2.0)

    def test_add_points_inside_valid_range(self):
        ep = fc.entry_plan("LONG", plan(), tech(), None)
        e = ep["ek1"]
        self.assertIsNotNone(e)
        self.assertGreater(e["lo"], 98.0 + 0.3 * 2.0 - 1e-9)          # stopa 0.3 sd'den fazla yaklaşmaz
        self.assertLess(e["hi"], 99.3)                                  # giriş aralığının altında
        self.assertIsNotNone(ep["split"])
        self.assertGreater(ep["split"]["total"], 0)

    def test_tp3_beyond_tp2(self):
        ep = fc.entry_plan("LONG", plan(), tech(), None)
        self.assertIsNotNone(ep["tp3"])
        self.assertGreater(ep["tp3"][0], 106.0)


class NewsTests(unittest.TestCase):
    def a(self, direction="LONG", coin=(), allnews=(), ok=("x", "y"), events=(), cal=True):
        return fc.assess_news("TEST", direction, list(coin), list(allnews), list(ok), 2, None if events is None else list(events), cal, NOW)

    def test_clean(self):
        self.assertEqual(self.a()["level"], "ok")

    def test_security_negative_is_danger_for_long(self):
        n = {"title": "TEST protocol hacked", "sent": -2, "tags": ["güvenlik"], "coins": {"TEST"}, "ts": NOW}
        self.assertEqual(self.a(coin=[n])["level"], "danger")

    def test_positive_listing_is_danger_for_short(self):
        n = {"title": "TEST gets listing on big exchange", "sent": 1, "tags": ["listeleme"], "coins": {"TEST"}, "ts": NOW}
        self.assertEqual(self.a("SHORT", coin=[n])["level"], "danger")
        self.assertEqual(self.a("LONG", coin=[n])["level"], "ok")

    def test_mild_negative_is_warn(self):
        n = {"title": "TEST falls slightly", "sent": -1, "tags": [], "coins": {"TEST"}, "ts": NOW}
        self.assertEqual(self.a(coin=[n])["level"], "warn")

    def test_event_windows(self):
        soon = {"title": "CPI", "ts": NOW + 60 * 60_000}
        later = {"title": "FOMC", "ts": NOW + 5 * 3600_000}
        far = {"title": "NFP", "ts": NOW + 40 * 3600_000}
        self.assertEqual(self.a(events=[soon])["level"], "danger")
        self.assertEqual(self.a(events=[later])["level"], "warn")
        self.assertEqual(self.a(events=[far])["level"], "ok")
        self.assertEqual(self.a(events=[{"title": "old", "ts": NOW - 3 * 3600_000}])["level"], "ok")

    def test_unknown_sources_are_not_clean(self):
        self.assertEqual(self.a(ok=())["level"], "warn")
        self.assertEqual(self.a(events=None, cal=False)["level"], "warn")


class IndicatorTests(unittest.TestCase):
    def test_all_supportive(self):
        ch = fc.indicator_checks("LONG", tech(), {"t": "up"}, CFG, 0.005, 3.0, (2, 2))
        pos, mid, neg, verdict = fc.summarize_checks(ch)
        self.assertEqual(neg, 0)
        self.assertEqual(verdict, "destekliyor")

    def test_opposed_for_short(self):
        ch = fc.indicator_checks("SHORT", tech(), {"t": "up"}, CFG, 0.08, None, (0, 2))
        pos, mid, neg, verdict = fc.summarize_checks(ch)
        self.assertGreaterEqual(neg, 3)
        self.assertEqual(verdict, "desteklemiyor")


class CardTests(unittest.TestCase):
    def test_green_card_has_all_sections(self):
        c = card()
        self.assertEqual(c["verdict"], "green")
        for needle in ("Giriş aralığı", "Stop:", "TP1:", "TP2:", "Ek-1", "Ek-2", "DESTEK / DİRENÇ", "GÖSTERGELER",
                       "HACİM", "HABER RİSKİ", "Büyüklük"):
            self.assertIn(needle, c["text"])

    def test_smc_against_downgrades_to_yellow(self):
        view = {"checks": [("❌", "yapı ters"), ("❌", "premium")], "pos": 0, "neg": 2, "verdict": "desteklemiyor",
                "entry_zone": None, "liq_target": None, "invalidation": None, "bias": "bear", "pd": {}, "sweep": None}
        c = fc.build_card(K, "TEST", "LONG", plan(), tech(), view, {"level": "ok", "notes": ["x"]}, NOW, 100.0, NOW, 0.02,
                          90e6, {"t": "up"}, 7.0, 0.005, 3.0, (1, 1), {"setup": "PB"}, "k", [])
        self.assertEqual(c["verdict"], "yellow")
        self.assertIn("SMC desteklemiyor", c["text"])
        self.assertEqual(c["meta"]["smc"], "desteklemiyor")

    def test_price_ran_away_is_red(self):
        self.assertEqual(card(live=101.5)["verdict"], "red")

    def test_price_near_stop_is_red(self):
        self.assertEqual(card(live=98.3)["verdict"], "red")

    def test_news_danger_is_red(self):
        c = card(news={"level": "danger", "notes": ["x"]})
        self.assertEqual(c["verdict"], "red")


class TrackingTests(unittest.TestCase):
    def test_card_stats_and_summary(self):
        st = {"cards": [
            {"name": "A", "dir": "LONG", "ts": NOW - 3600_000, "status": "closed", "r_net": 1.5, "reason": "hedef", "tp1_hit": True, "smc": "destekliyor"},
            {"name": "B", "dir": "SHORT", "ts": NOW - 3600_000, "status": "closed", "r_net": -1.1, "reason": "stop", "smc": "kısmen destekliyor"},
            {"name": "C", "dir": "LONG", "ts": NOW - 100, "status": "open"}],
            "card_drops": [{"ts": NOW - 1000, "name": "D", "dir": "LONG", "reason": "puan 4.9 < 5.5"}],
            "runlog": [{"ts": NOW - 1000, "u": 1, "c": 1, "l": 0, "s": 0}]}
        s = scan.card_stats(st["cards"])
        self.assertEqual(s["n"], 2)
        self.assertAlmostEqual(s["net"], 0.4)
        self.assertEqual((s["tp1"], s["tp2"], s["stop"]), (1, 1, 1))
        txt = scan.daily_summary_text(st, NOW, scan.datetime.fromtimestamp(NOW / 1000, scan.TR_TZ))
        self.assertIn("2 sonuçlanan", txt)
        self.assertIn("SMC destekli", txt)
        self.assertIn("30'dan az", txt)

    def test_record_card_uses_chase_entry_and_positive_tp1_r(self):
        ep = fc.entry_plan("LONG", plan(), tech(), None)
        st = {"cards": []}
        c = {"name": "T", "inst": "T-USDT-SWAP", "tech": tech(), "total": 7.0}
        scan.record_card(st, c, plan(), {"plan": ep, "verdict": "green", "meta": {"ind": "destekliyor", "smc": None}}, NOW)
        x = st["cards"][0]
        self.assertAlmostEqual(x["entry"], 100.2)
        self.assertGreater(x["tp1_r"], 0)
        self.assertGreater(x["stop_pct"], 0)
        # engine ile sonuç: önce TP1 sonra TP2
        import engine
        later = [{"ts": 1, "o": 100, "h": 102.1, "l": 100, "c": 102, "qv": 1}, {"ts": 2, "o": 102, "h": 106.5, "l": 101, "c": 106, "qv": 1}]
        self.assertTrue(engine.advance_trade(x, later, 0.12))
        self.assertEqual(x["reason"], "hedef")
        self.assertGreater(x["r_net"], 0)


if __name__ == "__main__":
    unittest.main()
