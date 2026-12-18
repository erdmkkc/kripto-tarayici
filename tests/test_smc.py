import unittest

import smc


def C(o, h, l, c, i=0, qv=1e6):
    return {"ts": i * 3600_000, "o": o, "h": h, "l": l, "c": c, "qv": qv}


def series(points):
    """points: [(o,h,l,c)] -> mum listesi."""
    return [C(*p, i=i) for i, p in enumerate(points)]


def zigzag(prices):
    """Basit mumlar: her fiyat bir kapanış; fitiller +-0.3."""
    out, prev = [], prices[0]
    for i, p in enumerate(prices):
        out.append(C(prev, max(prev, p) + 0.3, min(prev, p) - 0.3, p, i))
        prev = p
    return out


class StructureTests(unittest.TestCase):
    def test_bull_bos_then_choch(self):
        up = [10, 11, 12, 11, 10.5, 11.5, 13, 12, 11, 12.5, 14, 13, 12, 13.5, 15]
        cs = zigzag(up)
        st = smc.structure(cs)
        self.assertEqual(st["bias"], "bull")
        self.assertTrue(any(e["type"] == "BOS" and e["dir"] == "bull" for e in st["events"]))
        down = up + [13, 11, 10, 9.5, 8, 7]
        st2 = smc.structure(zigzag(down))
        self.assertEqual(st2["bias"], "bear")
        self.assertTrue(any(e["type"] == "CHoCH" and e["dir"] == "bear" for e in st2["events"]))

    def test_no_events_on_flat(self):
        self.assertIsNone(smc.structure(zigzag([10] * 30))["bias"])


class ZoneTests(unittest.TestCase):
    def test_fvg_bull_detected_and_filled(self):
        base = [C(10, 10.5, 9.5, 10, i) for i in range(5)]
        gap = [C(10, 10.4, 9.8, 10.2, 5), C(10.2, 12.5, 10.2, 12.3, 6), C(12.3, 13, 11.5, 12.8, 7)]  # low(7)=11.5 > high(5)=10.4
        cs = base + gap
        z = smc.fvgs(cs, atr=1.0)
        self.assertTrue(any(x["kind"] == "bull" and abs(x["lo"] - 10.4) < 1e-9 and abs(x["hi"] - 11.5) < 1e-9 for x in z))
        filled = cs + [C(12.8, 12.9, 9.0, 10.0, 8)]             # kapanış boşluğun altına indi
        self.assertFalse([x for x in smc.fvgs(filled, atr=1.0) if x["kind"] == "bull"])

    def test_order_block_bull_and_mitigation(self):
        base = [C(10, 10.5, 9.5, 10, i) for i in range(5)]
        ob = C(10, 10.2, 9.0, 9.2, 5)                           # düşüş mumu
        imp = [C(9.2, 11.8, 9.2, 11.6, 6), C(11.6, 12.5, 11.4, 12.3, 7), C(12.3, 12.8, 12.0, 12.6, 8)]
        cs = base + [ob] + imp + [C(12.6, 12.9, 12.2, 12.7, 9)]
        z = smc.order_blocks(cs, atr=1.0)
        self.assertTrue(any(x["kind"] == "bull" and x["lo"] == 9.0 and x["hi"] == 10 for x in z))
        broken = cs + [C(12.7, 12.8, 8.0, 8.5, 10)]             # OB dibinin altında kapanış
        self.assertFalse([x for x in smc.order_blocks(broken, atr=1.0) if x["kind"] == "bull"])

    def test_equal_highs_unswept(self):
        cs = zigzag([10, 10.2, 10.1, 12, 10.5, 11, 10.2, 12.02, 10.3, 11, 10.6, 11.2, 10.8, 11.1, 10.9])
        eq = smc.equal_levels(cs, atr=1.0, tol=0.15)
        self.assertTrue(eq["EQH"])
        self.assertGreater(eq["EQH"][0]["price"], 12.0)

    def test_sweep_bull(self):
        cs = zigzag([12, 11, 10, 10.5, 11, 11.5, 11, 11.4, 11.8, 12, 12.2, 12.1])
        # swing dip ~9.7; son mumda fitil bu seviyenin altına inip üstünde kapanır
        cs.append(C(12.1, 12.2, 9.0, 12.0, len(cs)))
        sw = smc.recent_sweep(cs, atr=1.0)
        self.assertIsNotNone(sw)
        self.assertEqual(sw["dir"], "bull")
        self.assertEqual(sw["age"], 0)


class AnalyzeTests(unittest.TestCase):
    def test_short_series_returns_none(self):
        self.assertIsNone(smc.analyze(zigzag([10] * 20), "LONG"))

    def test_outputs_for_both_directions(self):
        import random
        rng = random.Random(7)
        p, prices = 100.0, []
        for _ in range(200):
            p *= 1 + rng.gauss(0.0005, 0.01)
            prices.append(p)
        cs = zigzag(prices)
        for d in ("LONG", "SHORT"):
            v = smc.analyze(cs, d, c4=cs[::4])
            self.assertIsNotNone(v)
            self.assertIn(v["verdict"], ("destekliyor", "kısmen destekliyor", "desteklemiyor"))
            self.assertTrue(all(i in "✅➖❌" for i, _ in v["checks"]))
            self.assertEqual(v["pos"], sum(1 for i, _ in v["checks"] if i == "✅"))

    def test_premium_is_bad_for_long_good_for_short(self):
        prices = [10 + 0.05 * i for i in range(120)]          # sürekli yükseliş: fiyat aralığın tepesinde
        cs = zigzag(prices)
        long_v, short_v = smc.analyze(cs, "LONG"), smc.analyze(cs, "SHORT")
        self.assertTrue(any(i == "❌" and "premium" in t for i, t in long_v["checks"]))
        self.assertTrue(any(i == "✅" and "premium" in t for i, t in short_v["checks"]))


if __name__ == "__main__":
    unittest.main()
