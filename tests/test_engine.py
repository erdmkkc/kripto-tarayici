import random
import unittest

import engine

H = engine.HOUR


def gen(n, drift, vol, seed, t0=1_700_000_000_000 // H * H):
    r = random.Random(seed)
    p, out = 100.0, []
    for i in range(n):
        o = p
        c = o * (1 + drift + r.gauss(0, vol))
        out.append({"ts": t0 + i * H, "o": o, "h": max(o, c) * 1.001, "l": min(o, c) * 0.999,
                    "c": c, "qv": 1e6})
        p = c
    return out


def bar(h, l, ts=1):
    return {"ts": ts, "h": h, "l": l, "o": 100, "c": 100, "qv": 1}


class EngineTests(unittest.TestCase):
    def test_resample_is_aligned_and_complete(self):
        c4 = engine.resample(gen(24 * 10, 0, 0.003, 1), 4 * H)
        self.assertTrue(all(c["ts"] % (4 * H) == 0 for c in c4))
        self.assertGreaterEqual(len(c4), 55 // 2)

    def test_trend_state_detects_direction(self):
        self.assertEqual(engine.trend_state(gen(200, 0.003, 0.002, 2))["dir"], "up")
        self.assertEqual(engine.trend_state(gen(200, -0.003, 0.002, 3))["dir"], "down")

    def test_stop_before_target(self):
        t = {"dir": "SHORT", "entry": 100.0, "stop": 101.0, "tp1": 99.0, "target": 97.0}
        self.assertTrue(engine.advance_trade(t, [bar(101.2, 99.5)]))
        self.assertEqual(t["reason"], "stop")
        self.assertEqual(t["r_gross"], -1.0)

    def test_tp1_then_breakeven_and_tp2(self):
        t = {"dir": "SHORT", "entry": 100.0, "stop": 101.0, "tp1": 99.0, "target": 97.0}
        self.assertTrue(engine.advance_trade(t, [bar(100.2, 98.8), bar(100.1, 99.2)]))
        self.assertEqual(t["reason"], "başa baş (TP1 sonrası)")
        self.assertEqual(t["r_gross"], 0.5)
        t = {"dir": "SHORT", "entry": 100.0, "stop": 101.0, "tp1": 99.0, "target": 97.0}
        self.assertTrue(engine.advance_trade(t, [bar(100.2, 98.8), bar(99.5, 96.9)]))
        self.assertEqual(t["reason"], "hedef")
        self.assertEqual(t["r_gross"], 2.0)

    def test_same_candle_stop_and_tp1_counts_as_stop(self):
        t = {"dir": "LONG", "entry": 100.0, "stop": 99.0, "tp1": 101.0, "target": 103.0}
        self.assertTrue(engine.advance_trade(t, [bar(101.5, 98.5)]))
        self.assertEqual(t["reason"], "stop")

    def test_find_setup_never_crashes_and_explains(self):
        for seed in range(6):
            c = gen(400, -0.0005, 0.005, seed)
            s, why = engine.find_setup("X", c[-300:], engine.resample(c, 4 * H)[-100:],
                                       engine.resample(c, 24 * H)[-100:], None)
            self.assertTrue(s is not None or isinstance(why, str))
            if s:
                self.assertGreaterEqual(s["rr2"], 1.8)
                self.assertGreater(abs(s["price"] - s["stop"]), 0)
                if s["dir"] == "SHORT":
                    self.assertGreater(s["stop"], s["price"])
                    self.assertLess(s["tp2"], s["tp1"])
                else:
                    self.assertLess(s["stop"], s["price"])

    def test_counter_btc_trend_is_blocked(self):
        c = gen(400, 0.0008, 0.003, 11)
        s, why = engine.find_setup("ALT", c[-300:], engine.resample(c, 4 * H)[-100:],
                                   engine.resample(c, 24 * H)[-100:], {"t": "down", "h": "down"})
        self.assertIsNone(s)


if __name__ == "__main__":
    unittest.main()
