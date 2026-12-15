"""Arazi çarpanı karşılaştırması ana CSV'yi değiştirmemeli."""

import csv
import io
import unittest
from collections import Counter
from datetime import datetime, timedelta

from src.flood_risk.accumulation import FIELDS, add_comparison
from src.flood_risk.model import evaluate
from src.integration.pipeline import PILOT_LAND, PILOT_RAIN, ROOT
from src.integration.reporting import build_analysis


def sample(minutes, intensity, name="A"):
    terrain = dict(yukseklik_m=0, egim_yuzde=0, toprak_turu="tin", arazi_ortusu="kentsel")
    start = datetime(2015, 7, 25, 23, 15) + timedelta(minutes=minutes)
    return dict(nokta_adi=name, zaman=start.strftime("%Y-%m-%dT%H:%M:%SZ"), yagis_mm_saat=intensity,
                **evaluate(intensity, terrain, 0, 10))


class ComparisonTests(unittest.TestCase):
    def test_interleaved_points_and_midnight(self):
        rows = [sample(i * 15, value, name) for i in range(5)
                for name, value in (("A", 4), ("B", 0))]
        add_comparison(rows)
        self.assertTrue(all(r[k] is None for r in rows[:6] for k in FIELDS))
        self.assertEqual([r["birikim_60dk_mm"] for r in rows[6:]], [4, 0, 4, 0])

    def test_gap_restarts_window_and_excludes_future(self):
        rows = [sample(i * 15, 4 if i < 8 else 100) for i in [0, 1, 2, 4, 5, 6, 7, 8]]
        add_comparison(rows)
        self.assertTrue(all(r["sinif_v2"] is None for r in rows[:6]))
        self.assertEqual(rows[6]["birikim_60dk_mm"], 4)
        self.assertEqual(rows[7]["arazi_carpani_v2"], 1)

    def test_weak_rain_and_dry_tail(self):
        rows = [sample(i * 15, v) for i, v in enumerate([0, 0, 0, .01, 0, 0, 0, 0])]
        add_comparison(rows)
        self.assertEqual(rows[3]["risk_seviyesi"], "orta")
        self.assertEqual(rows[3]["sinif_v2"], "düşük")
        self.assertGreater(rows[4]["puan_v2"], 0)
        self.assertEqual(rows[7]["puan_v2"], 0)

    def test_same_rain_different_slope_and_cap(self):
        rows = [sample(i * 15, 12.5) for i in range(4)]
        flat = rows[-1]
        steep = [dict(r, egim_puani=0) for r in rows]
        add_comparison(rows)
        add_comparison(steep)
        self.assertEqual(flat["arazi_carpani_v2"], 1)
        self.assertAlmostEqual(flat["puan_v2"] - steep[-1]["puan_v2"], 10)
        self.assertAlmostEqual(flat["puan_v2"], flat["siniflandirma_puani"])

    def test_goteborg_reference_and_experiment(self):
        a = build_analysis(PILOT_RAIN.read_bytes(), PILOT_LAND.read_bytes(), "goteborg")
        self.assertEqual(a.files["risk_cikti.csv"], (ROOT / "data/processed/risk_cikti_son.csv").read_bytes())
        self.assertEqual(Counter(r["sinif_v2"] for r in a.records),
                         {None: 30, "düşük": 1878, "orta": 10, "yüksek": 2})
        self.assertEqual(sum(r["sinif_v2"] is not None and r["sinif_v2"] != r["risk_seviyesi"]
                             for r in a.records), 155)
        self.assertEqual(sum(r["yagis_mm_saat"] < 1 and r["risk_seviyesi"] == "orta"
                             for r in a.records), 64)
        rows = list(csv.DictReader(io.StringIO(a.files["risk_ayrintilari.csv"].decode())))
        self.assertEqual(rows[0]["sinif_v2"], "")
        self.assertFalse(a.metadata["birikim_deneyi"]["uyari_uretir"])
        again = build_analysis(PILOT_RAIN.read_bytes(), PILOT_LAND.read_bytes(),
                               "uploaded_unverified", compare_hour=True)
        self.assertEqual(a.files["risk_ayrintilari.csv"], again.files["risk_ayrintilari.csv"])

    def test_unverified_upload_not_assumed_quarter_hour(self):
        rain, land = PILOT_RAIN.read_bytes(), PILOT_LAND.read_bytes()
        a = build_analysis(rain, land, "uploaded_unverified")
        self.assertNotIn("birikim_deneyi", a.metadata)
        self.assertNotIn("sinif_v2", a.records[0])
        with self.assertRaisesRegex(ValueError, "çeyrek"):
            build_analysis(rain.replace(b"T00:00:00Z", b"T00:01:00Z"), land,
                           "uploaded_unverified", compare_hour=True)

    def test_sensitivity_to_proxy_soil_and_thresholds(self):
        rows = build_analysis(PILOT_RAIN.read_bytes(), PILOT_LAND.read_bytes(), "goteborg").records
        low, high = min(r["yukseklik_m"] for r in rows), max(r["yukseklik_m"] for r in rows)
        proxy = [r for r in rows if r["nokta_adi"] not in {"CML_10227", "CML_10330"}]
        for soil, count in (("tin", 54), ("kumlu_tin", 79)):
            changes = sum(evaluate(r["yagis_mm_saat"], dict(r, toprak_turu=soil), low, high)
                          ["risk_seviyesi"] != r["risk_seviyesi"] for r in proxy)
            self.assertEqual(changes, count)
        for threshold, expected in [(30, 363), (35, 166), (40, 32), (60, 3), (65, 3), (70, 2)]:
            self.assertEqual(sum(r["siniflandirma_puani"] >= threshold for r in rows), expected)
