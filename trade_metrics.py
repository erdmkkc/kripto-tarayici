"""Pure performance calculations for the paper-trading journal.

All returns are measured in net R so performance can be compared across
segments without mixing different position sizes.
"""
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from math import sqrt

TR_TZ = timezone(timedelta(hours=3))


def _wilson_interval(wins, n, z=1.96):
    """Wilson 95% interval for a historical win rate; not a forecast."""
    if n <= 0:
        return None
    p = wins / n
    z2 = z * z
    denom = 1 + z2 / n
    center = (p + z2 / (2 * n)) / denom
    margin = z * sqrt((p * (1 - p) / n) + (z2 / (4 * n * n))) / denom
    return (100 * max(0.0, center - margin), 100 * min(1.0, center + margin))


def _period_key(ts_ms, period):
    dt = datetime.fromtimestamp(ts_ms / 1000, TR_TZ)
    if period == "day":
        return dt.strftime("%Y-%m-%d")
    if period == "week":
        iso = dt.isocalendar()
        return f"{iso.year}-W{iso.week:02d}"
    return dt.strftime("%Y-%m")


def summarize(trades):
    """Return dashboard-ready metrics for closed trades, using net R."""
    done = [t for t in trades if t.get("status") == "closed" and t.get("r_net") is not None]
    if not done:
        return {"trades": 0, "wins": 0, "losses": 0, "win_rate_pct": 0.0,
                "win_rate_ci95_pct": None,
                "net_r": 0.0, "expectancy_r": 0.0, "avg_win_r": 0.0,
                "avg_loss_r": 0.0, "profit_factor": None, "max_drawdown_r": 0.0}

    returns = [float(t["r_net"]) for t in sorted(done, key=lambda x: (x.get("closed_ts", 0), x.get("ts", 0)))]
    wins = [r for r in returns if r > 0]
    losses = [r for r in returns if r < 0]
    gross_win, gross_loss = sum(wins), abs(sum(losses))
    equity = peak = max_dd = 0.0
    for r in returns:
        equity += r
        peak = max(peak, equity)
        max_dd = max(max_dd, peak - equity)

    def breakdown(period):
        buckets = defaultdict(float)
        for t in done:
            ts = t.get("closed_ts", t.get("ts", 0))
            buckets[_period_key(ts, period)] += float(t["r_net"])
        return dict(sorted(buckets.items()))

    return {
        "trades": len(done), "wins": len(wins), "losses": len(losses),
        "breakeven": len(done) - len(wins) - len(losses),
        "win_rate_pct": 100.0 * len(wins) / len(done),
        "win_rate_ci95_pct": _wilson_interval(len(wins), len(done)),
        "net_r": sum(returns), "expectancy_r": sum(returns) / len(returns),
        "avg_win_r": sum(wins) / len(wins) if wins else 0.0,
        "avg_loss_r": sum(losses) / len(losses) if losses else 0.0,
        "profit_factor": gross_win / gross_loss if gross_loss else (None if gross_win == 0 else "infinite"),
        "max_drawdown_r": max_dd,
        "daily_r": breakdown("day"), "weekly_r": breakdown("week"), "monthly_r": breakdown("month"),
    }


def segment(trades, key, value):
    """Summarize a journal segment, e.g. direction=LONG or setup=PB."""
    return summarize([t for t in trades if t.get(key) == value])
