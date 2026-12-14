import unittest

from trade_metrics import segment, summarize


class TradeMetricsTests(unittest.TestCase):
    def setUp(self):
        self.trades = [
            {"status": "closed", "r_net": 2.0, "ts": 1_800_000_000_000,
             "closed_ts": 1_800_000_000_000, "dir": "LONG", "mode": "hourly"},
            {"status": "closed", "r_net": -1.0, "ts": 1_800_003_600_000,
             "closed_ts": 1_800_003_600_000, "dir": "SHORT", "mode": "scalp"},
            {"status": "open", "r_net": 10.0, "ts": 1_800_007_200_000,
             "dir": "LONG", "mode": "hourly"},
        ]

    def test_summarize_uses_closed_net_returns(self):
        result = summarize(self.trades)
        self.assertEqual(result["trades"], 2)
        self.assertEqual(result["wins"], 1)
        self.assertEqual(result["losses"], 1)
        self.assertEqual(result["net_r"], 1.0)
        self.assertEqual(result["expectancy_r"], 0.5)
        self.assertEqual(result["profit_factor"], 2.0)
        self.assertEqual(result["max_drawdown_r"], 1.0)

    def test_empty_and_zero_loss_summaries(self):
        self.assertEqual(summarize([])["trades"], 0)
        result = summarize([{"status": "closed", "r_net": 1.0, "ts": 1}])
        self.assertEqual(result["profit_factor"], "infinite")

    def test_segment_filters_by_dimension(self):
        self.assertEqual(segment(self.trades, "mode", "scalp")["trades"], 1)
        self.assertEqual(segment(self.trades, "dir", "LONG")["wins"], 1)


if __name__ == "__main__":
    unittest.main()
