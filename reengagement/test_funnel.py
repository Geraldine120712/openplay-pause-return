"""Regression checks for fixed-cohort funnel estimands (no raw data required)."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("reengagement_analyze", HERE / "analyze.py")
analysis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(analysis)


class FunnelTests(unittest.TestCase):
    def test_conditioning_keeps_original_breaks_and_weights(self):
        # A's first break never returns; a later break in another title does.
        # B has two returns, C one: resetting weights among returners is different
        # from conditioning the original player-weighted population.
        z = pd.DataFrame([
            (0, "A", "X", 1, False, 200, False, np.nan),
            (1, "A", "Y", 2, True, 10, True, 4),
            (2, "B", "X", 1, True, 10, False, 1),
            (3, "B", "Y", 2, True, 10, True, 4),
            (4, "C", "X", 1, True, 10, True, 4),
        ], columns=["event_id", "pid", "appid", "t0n", "event", "time", "rec", "D_post"])
        z["cls"] = "open_ended"
        story = z.assign(cls="story_finite", event_id=z.event_id + 100)
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(analysis, "OUT", Path(directory)), patch.object(analysis, "TITLES", []):
            result = analysis.funnel(pd.concat([z, story], ignore_index=True))
        result = result[result.group == "open-ended (all titles)"].set_index("estimand")
        for est, expected in {"event": .75, "player": .8, "first": .5}.items():
            row = result.loc[est]
            self.assertAlmostEqual(row.reengaged_share_of_returners, expected)
            self.assertAlmostEqual(row.reengaged_share_of_returners, row.reengaged_180 / row.returned_180)
            self.assertTrue(np.isfinite(row.reengaged_share_of_returners_lo))
        self.assertEqual(result.loc["first", "breaks"], 3)
        self.assertAlmostEqual(result.loc["first", "returned_180"], 2 / 3)
        self.assertAlmostEqual(result.loc["first", "reengaged_180"], 1 / 3)
        self.assertAlmostEqual(result.loc["first", "mean_active_days_after_return"], 2.5)
        self.assertAlmostEqual(result.loc["first", "short_visit_share"], .5)

    def test_first_break_ties_are_resolved_without_using_outcomes(self):
        z = pd.DataFrame({"event_id": [12, 11, 13], "pid": ["A"] * 3, "t0n": [1, 1, 2]})
        for frame in (z, z.iloc[::-1]):
            weights = analysis.estimand_weights(frame)["first"]
            self.assertEqual(frame.loc[weights.astype(bool), "event_id"].tolist(), [11])
            self.assertEqual(weights.sum(), 1)

    def test_no_return_has_undefined_conditional_rate(self):
        z = pd.DataFrame({"event_id": [1, 2], "pid": ["A", "B"], "t0n": [1, 1], "num": [0., 0.], "den": [0., 0.]})
        result = analysis.ratio_stats(z, ["num"], "den")
        for values in result.values():
            self.assertTrue(np.isnan(values).all())

    def test_published_funnel_uses_one_population_per_row(self):
        result = pd.read_csv(HERE / "outputs/funnel_by_horizon.csv")
        np.testing.assert_allclose(result.reengaged_share_of_returners,
                                   result.reengaged_180 / result.returned_180, atol=1e-12)
        first = result[result.estimand == "first"]
        np.testing.assert_array_equal(first.breaks, first.players)


if __name__ == "__main__":
    unittest.main()
