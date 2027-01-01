"""Date-wise record of every signal, followed for 30 trading days on daily closes."""
import csv
from pathlib import Path

TRACKER = Path(__file__).with_name("signal_tracker.csv")
FIELDS = ["date", "candle_time", "symbol", "index", "signal_price", "stop_5pct", "target_10pct",
          "rsi14", "volume_ratio", "days_tracked", "latest_date", "latest_close", "change_pct", "status"]


def load() -> list[dict]:
    if not TRACKER.exists():
        return []
    with TRACKER.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save(rows: list[dict]) -> None:
    with TRACKER.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def record(signals: list[dict]) -> None:
    """Add new signals; one row per symbol per day."""
    rows = load()
    seen = {(r["date"], r["symbol"]) for r in rows}
    for s in signals:
        date, time = s["bar_time_ist"][:10], s["bar_time_ist"][11:16]
        if (date, s["symbol"]) in seen:
            continue
        price = s["last_close"]
        rows.append({"date": date, "candle_time": time, "symbol": s["symbol"], "index": s["index"],
                     "signal_price": price, "stop_5pct": round(price * 0.95, 2),
                     "target_10pct": round(price * 1.10, 2), "rsi14": s.get("rsi14"),
                     "volume_ratio": s.get("volume_ratio"), "days_tracked": 0, "status": "OPEN"})
        seen.add((date, s["symbol"]))
    save(rows)


def follow_up(closes: dict, today: str) -> None:
    """closes = {symbol: today's close}. Counts one trading day per run date."""
    rows = load()
    for r in rows:
        if r["status"] != "OPEN" or r["date"] >= today or r.get("latest_date") == today:
            continue
        close = closes.get(r["symbol"])
        if close is None:
            continue
        days = int(r["days_tracked"]) + 1
        r.update(days_tracked=days, latest_date=today, latest_close=close,
                 change_pct=round((close / float(r["signal_price"]) - 1) * 100, 2))
        if close <= float(r["stop_5pct"]):
            r["status"] = "STOP"
        elif close >= float(r["target_10pct"]):
            r["status"] = "TARGET"
        elif days >= 30:
            r["status"] = "TIME_EXIT"
    save(rows)
