"""SelSinyal — Yağış modülü (ITU-R P.838-3), boru hattı ve CSV veri sözleşmesi testleri."""

from __future__ import annotations

import math
import re
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.rainfall.itu_p838 import k_alpha_coefficients, specific_attenuation_to_rain_rate
from src.rainfall.pipeline import estimate_sublink_rainfall

CSV_KABA_PATH = REPO_ROOT / "data" / "processed" / "yagis_cikti_kaba.csv"
CSV_SON_PATH = REPO_ROOT / "data" / "processed" / "yagis_cikti_son.csv"
EXPECTED_COLUMNS = ["istasyon_adi", "enlem", "boylam", "zaman", "yagis_mm_saat"]
ISO_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


class TestItuP838(unittest.TestCase):
    """ITU-R P.838-3 Table 5 resmî referans değerleri ve sınır durum testleri."""

    def test_reference_coefficients_10ghz(self) -> None:
        k_h, a_h = k_alpha_coefficients(10.0, "H")
        k_v, a_v = k_alpha_coefficients(10.0, "V")
        self.assertAlmostEqual(k_h, 0.01217, places=4)
        self.assertAlmostEqual(a_h, 1.2571, places=3)
        self.assertAlmostEqual(k_v, 0.01129, places=4)
        self.assertAlmostEqual(a_v, 1.2156, places=3)

    def test_reference_coefficients_30ghz(self) -> None:
        k_h, a_h = k_alpha_coefficients(30.0, "H")
        k_v, a_v = k_alpha_coefficients(30.0, "V")
        self.assertAlmostEqual(k_h, 0.2403, places=3)
        self.assertAlmostEqual(a_h, 0.9485, places=3)
        self.assertAlmostEqual(k_v, 0.2291, places=3)
        self.assertAlmostEqual(a_v, 0.9129, places=3)

    def test_roundtrip_rain_rate(self) -> None:
        k_v, a_v = k_alpha_coefficients(28.0, "V")
        expected_r = 25.0
        gamma = k_v * (expected_r**a_v)
        computed_r = specific_attenuation_to_rain_rate(gamma, 28.0, "V")
        self.assertAlmostEqual(computed_r, expected_r, places=6)

    def test_zero_negative_and_nan_preservation(self) -> None:
        self.assertEqual(specific_attenuation_to_rain_rate(0.0, 28.0, "V"), 0.0)
        self.assertEqual(specific_attenuation_to_rain_rate(-2.5, 28.0, "V"), 0.0)
        self.assertTrue(math.isnan(specific_attenuation_to_rain_rate(float("nan"), 28.0, "V")))

        arr = np.array([-1.0, 0.0, np.nan, 2.0])
        res = specific_attenuation_to_rain_rate(arr, 28.0, "V")
        self.assertEqual(res[0], 0.0)
        self.assertEqual(res[1], 0.0)
        self.assertTrue(np.isnan(res[2]))
        self.assertGreater(res[3], 0.0)

    def test_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            k_alpha_coefficients(0.5, "V")
        with self.assertRaises(ValueError):
            k_alpha_coefficients(1200.0, "H")
        with self.assertRaises(ValueError):
            k_alpha_coefficients(28.0, "hello")


class TestEstimateSublinkRainfall(unittest.TestCase):
    """Sentetik sinyal üzerinde kuru/yağmurlu ayrımı ve NaN koruma birim testi."""

    def test_synthetic_storm_and_outage_nan(self) -> None:
        idx = pd.date_range("2025-01-01T00:00:00", periods=24 * 60, freq="1min")
        tsl = pd.Series(0.0, index=idx)
        rsl = pd.Series(-60.0, index=idx)
        # 6 saat sonra 2 saatlik belirgin yağış olayı (+8 dB zayıflama)
        rsl.iloc[6 * 60 : 8 * 60] = -68.0
        # 15 saat sonra 20 dakikalık gerçek sinyal kopması (rsl = -99 -> geçersiz)
        rsl.iloc[15 * 60 : 15 * 60 + 20] = -99.0

        res = estimate_sublink_rainfall(tsl, rsl, length_km=2.0, freq_ghz=28.0, polarization="V")

        # Kuru dönem ~ 0.0
        self.assertAlmostEqual(float(res["rain_mm_h"].iloc[60:180].mean()), 0.0, places=3)
        # Yağış dönemi > 0
        self.assertGreater(float(res["rain_mm_h"].iloc[6 * 60 + 30 : 7 * 60 + 30].mean()), 5.0)
        # Uzun kopma aralığı sessizce 0.0 yapılmamalı, NaN kalmalı
        self.assertTrue(res["rain_mm_h"].iloc[15 * 60 + 10 : 15 * 60 + 15].isna().all())

    def test_causal_mode_has_no_future_leakage(self) -> None:
        """Nedensel (causal=True) modda t >= T sonrası sinyal değişikliği t < T tahminini etkilememeli."""
        idx = pd.date_range("2025-01-01T00:00:00", periods=30 * 60, freq="1min")
        tsl = pd.Series(0.0, index=idx)
        rsl_a = pd.Series(-60.0, index=idx)
        # 18. saatte kısa yağış olayı + tam sınırda 2 dakikalık kopukluk
        rsl_a.iloc[18 * 60 : 19 * 60] = -68.0
        rsl_a.iloc[24 * 60 - 2 : 24 * 60] = -99.0

        rsl_b = rsl_a.copy()
        # 24. saatten sonra büyük bir fırtına ekle (gelecekteki olay)
        rsl_b.iloc[24 * 60 : 27 * 60] = -82.0

        res_a = estimate_sublink_rainfall(tsl, rsl_a, length_km=1.5, freq_ghz=32.0, polarization="V", causal=True)
        res_b = estimate_sublink_rainfall(tsl, rsl_b, length_km=1.5, freq_ghz=32.0, polarization="V", causal=True)

        # İlk 24 saat (kopukluk sınırları ve erken ısınma dönemi dahil) birebir eşit olmalı
        np.testing.assert_allclose(
            res_a["rain_mm_h"].iloc[: 24 * 60].to_numpy(),
            res_b["rain_mm_h"].iloc[: 24 * 60].to_numpy(),
            equal_nan=True,
        )


class TestYagisCiktiSchema(unittest.TestCase):
    """docs/technical/VERI_FORMATLARI.md sözleşmesine göre CSV doğrulaması (kaba ve son)."""

    def _assert_valid_csv(self, csv_path: Path) -> pd.DataFrame:
        self.assertTrue(csv_path.exists(), f"Beklenen dosya bulunamadı: {csv_path}")

        # UTF-8 ve virgül ayırıcı kontrolü
        raw_header = csv_path.read_text(encoding="utf-8").splitlines()[0]
        self.assertEqual(raw_header, ",".join(EXPECTED_COLUMNS))

        df = pd.read_csv(csv_path, encoding="utf-8")
        self.assertEqual(list(df.columns), EXPECTED_COLUMNS)
        self.assertGreater(len(df), 0, "CSV boş olmamalı")
        self.assertFalse(df.isna().any().any(), "CSV içinde eksik (NaN) değer bulunmamalı")
        self.assertTrue(np.isfinite(df[["enlem", "boylam", "yagis_mm_saat"]].to_numpy()).all())

        # Duplike (istasyon_adi, zaman) olmamalı
        self.assertFalse(df.duplicated(subset=["istasyon_adi", "zaman"]).any(), "Duplike (istasyon_adi, zaman) satırı var")

        # Her istasyonun koordinatı sabit ve 15 dk zaman ızgarası eksiksiz/monoton olmalı
        for station, grp in df.groupby("istasyon_adi"):
            self.assertEqual(grp["enlem"].nunique(), 1, f"{station} için birden fazla enlem var")
            self.assertEqual(grp["boylam"].nunique(), 1, f"{station} için birden fazla boylam var")
            ts = pd.to_datetime(grp["zaman"])
            self.assertTrue(ts.is_monotonic_increasing, f"{station} zaman sırası artan değil")
            diffs = ts.diff().dropna()
            self.assertTrue((diffs == pd.Timedelta(minutes=15)).all(), f"{station} 15 dk zaman adımında boşluk var")

        # Göteborg (OpenMRG) WGS 84 koordinat aralığı
        self.assertTrue(((df["enlem"] >= 57.0) & (df["enlem"] <= 58.5)).all())
        self.assertTrue(((df["boylam"] >= 11.0) & (df["boylam"] <= 13.0)).all())

        # ISO-8601 UTC zaman formatı
        self.assertTrue(
            df["zaman"].astype(str).apply(lambda s: bool(ISO_UTC_RE.match(s))).all(),
            "Tüm zaman değerleri YYYY-MM-DDTHH:MM:SSZ biçiminde olmalı",
        )

        # Yağış şiddeti: negatif olmamalı, hem kuru hem yağmurlu kayıt içermeli
        self.assertTrue((df["yagis_mm_saat"] >= 0.0).all())
        self.assertTrue((df["yagis_mm_saat"] == 0.0).any(), "Kuru dönem (0.0) kayıtları bulunmalı")
        self.assertTrue((df["yagis_mm_saat"] > 0.0).any(), "Yağmurlu (> 0.0) kayıtlar bulunmalı")
        return df

    def test_yagis_cikti_kaba_matches_contract(self) -> None:
        self._assert_valid_csv(CSV_KABA_PATH)

    def test_yagis_cikti_son_matches_contract(self) -> None:
        df_son = self._assert_valid_csv(CSV_SON_PATH)
        self.assertEqual(df_son["istasyon_adi"].nunique(), 10)
        self.assertEqual(len(df_son), 1920)
        # Kalibreli sürüm, kaba sürüme göre toplam aşırı tahmini belirgin biçimde azaltmış olmalı
        df_kaba = pd.read_csv(CSV_KABA_PATH, encoding="utf-8")
        self.assertLess(df_son["yagis_mm_saat"].mean(), df_kaba["yagis_mm_saat"].mean() * 0.7)


if __name__ == "__main__":
    unittest.main()
