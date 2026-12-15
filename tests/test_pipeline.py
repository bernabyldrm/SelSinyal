import csv
import io
import math
import unittest

from src.integration.pipeline import DataError, ROOT, RISK_COLUMNS, risk_csv, run_pipeline


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.rain = (ROOT / "data/sample/yagis_sahte.csv").read_text(encoding="utf-8")
        self.land = (ROOT / "data/sample/arazi_sahte.csv").read_text(encoding="utf-8")

    def test_full_demo_and_contract(self):
        records = run_pipeline(self.rain, self.land)
        self.assertEqual(len(records), 15)
        self.assertEqual({r["risk_seviyesi"] for r in records}, {"düşük", "orta", "yüksek"})
        reader = csv.DictReader(io.StringIO(risk_csv(records)))
        self.assertEqual(reader.fieldnames, RISK_COLUMNS)
        self.assertEqual(len(list(reader)), 15)
        self.assertTrue(all(math.isfinite(r["demo_puani"]) for r in records))

    def test_dry_period_has_no_demo_alert(self):
        dry = [r for r in run_pipeline(self.rain, self.land) if r["yagis_mm_saat"] == 0]
        self.assertEqual(len(dry), 5)
        self.assertTrue(all(r["risk_seviyesi"] == "düşük" for r in dry))

    def test_same_terrain_increasing_rain_does_not_lower_score(self):
        rows = run_pipeline(self.rain, self.land)
        for name in {r["nokta_adi"] for r in rows}:
            scores = [r["demo_puani"] for r in rows if r["nokta_adi"] == name]
            self.assertEqual(scores, sorted(scores))

    def test_invalid_rain_values(self):
        for value in ["-1", "nan", "inf", "abc", ""]:
            with self.subTest(value=value), self.assertRaises(DataError):
                run_pipeline(self.rain.replace("Z,45", f"Z,{value}"), self.land)

    def test_invalid_coordinates(self):
        for value in ["91", "nan", "inf"]:
            with self.subTest(value=value), self.assertRaises(DataError):
                run_pipeline(self.rain.replace("40.980", value), self.land)

    def test_wrong_and_invalid_dates(self):
        for value in ["2026-12-11T09:00:00+03:00", "2026-02-30T09:00:00Z", "yesterday"]:
            with self.subTest(value=value), self.assertRaises(DataError):
                run_pipeline(self.rain.replace("2026-12-11T09:00:00Z", value), self.land)

    def test_duplicate_rain(self):
        with self.assertRaisesRegex(DataError, "tekrarlanan"):
            run_pipeline(self.rain + self.rain.splitlines()[1] + "\n", self.land)

    def test_duplicate_terrain(self):
        with self.assertRaisesRegex(DataError, "tekrarlanan"):
            run_pipeline(self.rain, self.land + self.land.splitlines()[1] + "\n")

    def test_unknown_ids(self):
        with self.assertRaisesRegex(DataError, "Kimlikler eşleşmiyor"):
            run_pipeline(self.rain.replace("DEMO_01", "UNKNOWN"), self.land)

    def test_missing_measurement_is_not_zero_filled(self):
        with self.assertRaisesRegex(DataError, "ölçümü eksik"):
            run_pipeline("\n".join(self.rain.splitlines()[:-1]), self.land)

    def test_same_id_wrong_location(self):
        with self.assertRaisesRegex(DataError, "koordinatları eşleşmiyor"):
            run_pipeline(self.rain.replace("40.980", "40.98001"), self.land)

    def test_unknown_land_categories(self):
        for old, new in [("kil", "unknown"), ("orman", "unknown")]:
            with self.subTest(old=old), self.assertRaises(DataError):
                run_pipeline(self.rain, self.land.replace(old, new))

    def test_equal_heights_do_not_divide_by_zero(self):
        rows = list(csv.DictReader(io.StringIO(self.land)))
        stream = io.StringIO()
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows([{**row, "yukseklik_m": 10} for row in rows])
        result = run_pipeline(self.rain, stream.getvalue())
        self.assertTrue(all(r["yukseklik_puani"] == 0 for r in result))

    def test_bom_supported_and_row_order_irrelevant(self):
        lines = self.rain.splitlines()
        reordered = "\n".join([lines[0], *reversed(lines[1:])])
        self.assertEqual(run_pipeline(self.rain, self.land), run_pipeline("\ufeff" + reordered, self.land))

    def test_wrong_csv_shape_and_empty_input(self):
        invalids = ["", self.rain.splitlines()[0], self.rain.replace(",", ";"), self.rain.replace("Z,45", "Z,45,extra"), self.rain.replace("istasyon_adi", "station")]
        for invalid in invalids:
            with self.subTest(invalid=invalid[:50]), self.assertRaises(DataError):
                run_pipeline(invalid, self.land)

    def test_unsafe_ids_rejected(self):
        with self.assertRaises(DataError):
            run_pipeline(self.rain.replace("DEMO_01", "<script>"), self.land)


if __name__ == "__main__":
    unittest.main()
