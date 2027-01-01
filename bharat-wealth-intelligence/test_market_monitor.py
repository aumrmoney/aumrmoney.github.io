import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd

from market_monitor import in_regular_session, evaluate

IST = ZoneInfo("Asia/Kolkata")


class MonitorTests(unittest.TestCase):
    def test_regular_session_boundaries(self):
        self.assertFalse(in_regular_session(datetime(2026,12,14,9,14,tzinfo=IST)))
        self.assertTrue(in_regular_session(datetime(2026,12,14,9,15,tzinfo=IST)))
        self.assertTrue(in_regular_session(datetime(2026,12,14,15,30,tzinfo=IST)))
        self.assertFalse(in_regular_session(datetime(2026,12,14,15,31,tzinfo=IST)))

    def test_weekend_is_closed(self):
        self.assertFalse(in_regular_session(datetime(2026,12,12,11,0,tzinfo=IST)))

    def test_exchange_holiday_is_closed(self):
        self.assertFalse(in_regular_session(datetime(2026,12,25,11,0,tzinfo=IST)))

    def test_unknown_year_fails_closed(self):
        self.assertFalse(in_regular_session(datetime(2028,1,3,11,0,tzinfo=IST)))

    def test_2027_calendar(self):
        self.assertTrue(in_regular_session(datetime(2027,1,4,11,0,tzinfo=IST)))
        self.assertFalse(in_regular_session(datetime(2027,1,26,11,0,tzinfo=IST)))

    def test_recent_completed_candle_is_fresh(self):
        end = pd.Timestamp.now(tz=IST).floor("15min")
        index = pd.date_range(end=end, periods=100, freq="15min")
        frame = pd.DataFrame({"Close": range(100), "High": range(100),
                              "Low": range(100), "Volume": [1000]*100}, index=index)
        result = evaluate(frame)
        self.assertEqual(result["status"], "FRESH")
        self.assertEqual(result["last_close"], 98)  # forming candle ignored

    def test_empty_price_data_is_rejected(self):
        self.assertEqual(evaluate(pd.DataFrame())["status"], "NO_DATA")


if __name__ == "__main__":
    unittest.main()
