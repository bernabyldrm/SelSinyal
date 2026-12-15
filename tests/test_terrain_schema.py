"""SelSinyal — Arazi tablosu CSV veri sözleşmesi ve istasyon uyumluluğu testleri."""

from __future__ import annotations

import csv
import math
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = REPO_ROOT / "data" / "processed"
KABA_CSV = PROCESSED_DIR / "arazi_tablosu_kaba.csv"
SON_CSV = PROCESSED_DIR / "arazi_tablosu_son.csv"
RAINFALL_KABA_CSV = PROCESSED_DIR / "yagis_cikti_kaba.csv"

EXPECTED_COLUMNS = [
    "nokta_adi",
    "enlem",
    "boylam",
    "yukseklik_m",
    "egim_yuzde",
    "toprak_turu",
    "arazi_ortusu",
]

ALLOWED_SOIL_TYPES = {"kil", "killi_tin", "tin", "siltli_tin", "kumlu_tin", "kum"}
ALLOWED_LAND_COVERS = {"kentsel", "orman", "tarim", "otlak", "su", "ciplak_arazi"}


def _read_csv_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    raw_lines = path.read_text(encoding="utf-8").splitlines()
    if not raw_lines:
        return [], []
    header = raw_lines[0].split(",")
    with path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    return header, rows


class TestAraziTablosuSchema(unittest.TestCase):
    """docs/technical/VERI_FORMATLARI.md Bölüm 3.2 sözleşme doğrulaması."""

    def _assert_valid_terrain_csv(self, path: Path, expected_count: int) -> list[dict[str, str]]:
        self.assertTrue(path.exists(), f"Beklenen dosya bulunamadı: {path}")

        header, rows = _read_csv_rows(path)
        self.assertEqual(header, EXPECTED_COLUMNS, f"Sütun sırası veya ayırıcı hatalı: {path.name}")
        self.assertEqual(len(rows), expected_count, f"{path.name} satır sayısı {expected_count} olmalı")

        seen_ids: set[str] = set()
        for row in rows:
            for col in EXPECTED_COLUMNS:
                val = row[col].strip()
                self.assertNotEqual(val, "", f"{path.name} içinde boş hücre var: {row}")

            nokta_adi = row["nokta_adi"]
            self.assertNotIn(nokta_adi, seen_ids, f"Tekrarlanan nokta_adi: {nokta_adi}")
            seen_ids.add(nokta_adi)

            lat = float(row["enlem"])
            lon = float(row["boylam"])
            elev = float(row["yukseklik_m"])
            slope = float(row["egim_yuzde"])

            for num in (lat, lon, elev, slope):
                self.assertTrue(math.isfinite(num), f"Geçersiz sayısal değer: {row}")

            # Göteborg (OpenMRG) WGS 84 sınırları
            self.assertTrue(57.0 <= lat <= 58.5, f"Enlem Göteborg dışında: {lat}")
            self.assertTrue(11.0 <= lon <= 13.0, f"Boylam Göteborg dışında: {lon}")
            self.assertGreaterEqual(elev, -5.0, f"Yükseklik beklenmedik derecede düşük: {elev}")
            self.assertGreaterEqual(slope, 0.0, f"Eğim negatif olamaz: {slope}")

            self.assertIn(row["toprak_turu"], ALLOWED_SOIL_TYPES, f"Geçersiz toprak_turu: {row['toprak_turu']}")
            self.assertIn(row["arazi_ortusu"], ALLOWED_LAND_COVERS, f"Geçersiz arazi_ortusu: {row['arazi_ortusu']}")

        return rows

    def test_kaba_csv_schema(self) -> None:
        self._assert_valid_terrain_csv(KABA_CSV, expected_count=5)

    def test_son_csv_schema(self) -> None:
        self._assert_valid_terrain_csv(SON_CSV, expected_count=10)

    def test_son_csv_matches_rainfall_stations_and_coordinates(self) -> None:
        """arazi_tablosu_son.csv istasyon adları ve koordinatları yağış çıktısıyla birebir eşleşmeli."""
        self.assertTrue(RAINFALL_KABA_CSV.exists(), f"Yağış dosyası bulunamadı: {RAINFALL_KABA_CSV}")

        _, terrain_rows = _read_csv_rows(SON_CSV)
        terrain_map = {
            r["nokta_adi"]: (float(r["enlem"]), float(r["boylam"]))
            for r in terrain_rows
        }

        rainfall_map: dict[str, tuple[float, float]] = {}
        with RAINFALL_KABA_CSV.open("r", encoding="utf-8", newline="") as handle:
            for r in csv.DictReader(handle):
                rainfall_map[r["istasyon_adi"]] = (float(r["enlem"]), float(r["boylam"]))

        self.assertEqual(
            set(terrain_map.keys()),
            set(rainfall_map.keys()),
            "Arazi noktaları yağış istasyonlarıyla birebir aynı olmalı",
        )

        for station_id, (r_lat, r_lon) in rainfall_map.items():
            t_lat, t_lon = terrain_map[station_id]
            self.assertAlmostEqual(t_lat, r_lat, places=5, msg=f"{station_id} enlem uyuşmuyor")
            self.assertAlmostEqual(t_lon, r_lon, places=5, msg=f"{station_id} boylam uyuşmuyor")


if __name__ == "__main__":
    unittest.main()
