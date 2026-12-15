import csv
import io
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from src.flood_risk.model import FACTOR_LABELS, evaluate
from src.integration.pipeline import ROOT, RISK_COLUMNS
from src.integration.reporting import build_analysis, sha256


class ReportingTests(unittest.TestCase):
    def setUp(self):
        self.rain = (ROOT / "data/sample/yagis_sahte.csv").read_bytes()
        self.land = (ROOT / "data/sample/arazi_sahte.csv").read_bytes()

    def test_factor_sum_explains_final_score_including_dry_override(self):
        analysis = build_analysis(self.rain, self.land, "simulation")
        for row in analysis.records:
            self.assertAlmostEqual(sum(row[key] for key in FACTOR_LABELS), row["siniflandirma_puani"])
            self.assertEqual(round(row["siniflandirma_puani"], 2), row["demo_puani"])
            if row["yagis_mm_saat"] == 0:
                self.assertEqual(row["yagissiz_duzeltme"], -row["ham_puan"])
                self.assertIn("sıfır", row["aciklama"])

    def test_thresholds_use_unrounded_score(self):
        terrain = {"yukseklik_m": 0, "egim_yuzde": 20, "toprak_turu": "kum", "arazi_ortusu": "orman"}
        below = evaluate(24.9999, terrain, 0, 100)
        boundary = evaluate(25, terrain, 0, 100)
        high = evaluate(50, terrain, 0, 100)
        self.assertEqual(below["demo_puani"], boundary["demo_puani"])
        self.assertEqual(below["risk_seviyesi"], "düşük")
        self.assertEqual(boundary["risk_seviyesi"], "orta")
        self.assertEqual(high["risk_seviyesi"], "yüksek")

    def test_manifest_and_input_hashes_match_archived_bytes(self):
        # BOM ve CRLF baytları normalize edilmeden pakette korunmalı.
        original = b"\xef\xbb\xbf" + self.rain.replace(b"\n", b"\r\n")
        analysis = build_analysis(original, self.land, "uploaded_unverified")
        with zipfile.ZipFile(io.BytesIO(analysis.zip_bytes())) as archive:
            metadata = json.loads(archive.read("analiz.json"))
            manifest = json.loads(archive.read("manifest.json"))["dosyalar"]
            self.assertEqual(set(manifest), set(archive.namelist()) - {"manifest.json"})
            self.assertEqual(archive.read("girdiler/yagis.csv"), original)
            self.assertEqual(metadata["girdiler"]["yagis"]["sha256"], sha256(original))
            for name, digest in manifest.items():
                self.assertEqual(sha256(archive.read(name)), digest)
            for name, digest in metadata["kod_sha256"].items():
                self.assertEqual(sha256(archive.read(name)), digest)

    def test_zip_preserves_contract_and_can_reproduce_without_app_dependencies(self):
        analysis = build_analysis(self.rain, self.land, "simulation")
        with tempfile.TemporaryDirectory() as folder:
            with zipfile.ZipFile(io.BytesIO(analysis.zip_bytes())) as archive:
                archive.extractall(folder)
            output = Path(folder) / "again.csv"
            result = subprocess.run(
                [sys.executable, "-S", "-m", "src.integration.pipeline", "--rain", "girdiler/yagis.csv", "--land", "girdiler/arazi.csv", "--output", str(output)],
                cwd=folder, capture_output=True, text=True, timeout=20,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(output.read_bytes(), analysis.files["risk_cikti.csv"])
            reader = csv.DictReader(io.StringIO(output.read_text()))
            self.assertEqual(reader.fieldnames, RISK_COLUMNS)

    def test_uploaded_source_never_claims_verification(self):
        metadata = build_analysis(self.rain, self.land, "uploaded_unverified").metadata
        self.assertFalse(metadata["model_dogrulandi"])
        self.assertIsNone(metadata["pilot_bolge"])
        self.assertEqual(metadata["veri_turu"], "uploaded_unverified")
        self.assertEqual(metadata["ozet"]["kayit_sayisi"], 15)
        with self.assertRaises(ValueError):
            build_analysis(self.rain, self.land, "verified")

    def test_changed_input_changes_digest_and_result(self):
        first = build_analysis(self.rain, self.land, "simulation")
        second = build_analysis(self.rain.replace(b"Z,45", b"Z,5"), self.land, "simulation")
        self.assertNotEqual(first.metadata["girdiler"]["yagis"]["sha256"], second.metadata["girdiler"]["yagis"]["sha256"])
        self.assertNotEqual(first.files["risk_cikti.csv"], second.files["risk_cikti.csv"])

    def test_cli_bundle_collision_does_not_overwrite_inputs(self):
        with tempfile.TemporaryDirectory() as folder:
            rain, land, output = [Path(folder) / name for name in ("rain.csv", "land.csv", "out.csv")]
            rain.write_bytes(self.rain)
            land.write_bytes(self.land)
            for bundle in (rain, land, output):
                with self.subTest(bundle=bundle):
                    command = [sys.executable, "-m", "src.integration.pipeline", "--rain", str(rain), "--land", str(land), "--output", str(output), "--bundle", str(bundle)]
                    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=20)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertFalse(output.exists())
                    self.assertEqual(rain.read_bytes(), self.rain)
                    self.assertEqual(land.read_bytes(), self.land)

    def test_cli_invalid_input_has_readable_error_without_traceback(self):
        with tempfile.TemporaryDirectory() as folder:
            rain = Path(folder) / "bad.csv"
            rain.write_text("wrong\n1\n")
            result = subprocess.run(
                [sys.executable, "-m", "src.integration.pipeline", "--rain", str(rain), "--output", str(Path(folder) / "out.csv")],
                cwd=ROOT, capture_output=True, text=True, timeout=20,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("Beklenen sütunlar", result.stderr)
            self.assertNotIn("Traceback", result.stderr)
