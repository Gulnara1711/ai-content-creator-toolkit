import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("creator", Path(__file__).parents[1] / "tools/creator.py")
creator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(creator)


class TestAudit(unittest.TestCase):
    def test_examples(self):
        report = creator.audit(Path(__file__).parents[1] / "examples/reels.csv")
        self.assertEqual(report["sample_size"], 3)
        self.assertEqual(report["median_views"], 400)
        self.assertEqual(report["reels"][0]["views_vs_sample_median"], 3.0)
        self.assertEqual(report["reels"][0]["engagement_by_reach_pct"], 11.44)
        self.assertIsNone(report["reels"][1]["engagement_by_reach_pct"])
        self.assertIsNone(report["reels"][2]["engagement_by_reach_pct"])

    def test_bad_values(self):
        with self.assertRaises(ValueError):
            creator.number("NaN", "views")
        with self.assertRaises(ValueError):
            creator.number("-1", "views")

    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "v.csv"
            file.write_text("id,views,reach\na,1,1\na,2,2\n")
            with self.assertRaises(ValueError):
                creator.audit(file)


if __name__ == "__main__":
    unittest.main()
