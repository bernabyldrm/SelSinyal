import csv
import io
import unittest

from src.integration.pipeline import (
    DataError, PILOT_LAND, PILOT_RAIN, ROOT, read_csv, run_pipeline,
)
from src.integration.reporting import build_analysis


class GoteborgTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rain = PILOT_RAIN.read_text(encoding="utf-8")
        cls.land = PILOT_LAND.read_text(encoding="utf-8")

    def test_delivered_csv_matches_pilot_and_bundle(self):
        analysis = build_analysis(PILOT_RAIN.read_bytes(), PILOT_LAND.read_bytes(), "goteborg")
        self.assertEqual(analysis.metadata["pilot_bolge"], "Göteborg, İsveç")
        self.assertFalse(analysis.metadata["model_dogrulandi"])
        output = ROOT / "data/processed/risk_cikti_son.csv"
        self.assertEqual(analysis.files["risk_cikti.csv"], output.read_bytes())
        rows = list(csv.DictReader(io.StringIO(output.read_text(encoding="utf-8"))))
        self.assertEqual(len(rows), 1920)
        source = {(r["istasyon_adi"], r["zaman"]): r["yagis_mm_saat"]
                  for r in read_csv(self.rain, "rain")}
        self.assertEqual({(r["nokta_adi"], r["zaman"]): float(r["yagis_mm_saat"])
                          for r in rows}, source)

    def test_whole_missing_interval_is_detected(self):
        partial = "\n".join(line for line in self.rain.splitlines() if "2015-07-26T03:15:00Z" not in line)
        with self.assertRaisesRegex(DataError, "2015-07-26T03:15:00Z"):
            run_pipeline(partial, self.land, goteborg=True)

    def test_partial_terrain_cannot_be_silently_used_as_full_pilot(self):
        small = (ROOT / "data/processed/arazi_tablosu_kaba.csv").read_text(encoding="utf-8")
        with self.assertRaisesRegex(DataError, "Kimlikler"):
            run_pipeline(self.rain, small, goteborg=True)
        ids = {r["nokta_adi"] for r in read_csv(small, "land")}
        original = (ROOT / "data/processed/yagis_cikti_kaba.csv").read_text(encoding="utf-8")
        lines = original.splitlines()
        subset = "\n".join([lines[0]] + [line for line in lines[1:] if line.split(",")[0] in ids])
        self.assertEqual(len(run_pipeline(subset, small)), 960)
        with self.assertRaisesRegex(DataError, "10 CML"):
            run_pipeline(subset, small, goteborg=True)

    def test_unscored_classes_are_recognized_without_inventing_weights(self):
        for old, new in [(",tin,", ",killi_tin,"), (",tin,", ",siltli_tin,"),
                         ("kentsel", "su"), ("kentsel", "ciplak_arazi")]:
            with self.subTest(new=new), self.assertRaisesRegex(DataError, "puanı tanımlı değil"):
                run_pipeline(self.rain, self.land.replace(old, new), goteborg=True)
