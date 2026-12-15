import importlib.util
import unittest

from src.integration.pipeline import ROOT


@unittest.skipUnless(importlib.util.find_spec("streamlit"), "Panel testleri için requirements.txt kurulmalı.")
class DashboardTests(unittest.TestCase):
    def test_goteborg_alert_tracks_time_and_selected_link(self):
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=30)
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "10")
        self.assertEqual(app.select_slider[0].value, "2015-07-26T03:15:00Z")
        self.assertEqual(app.selectbox[0].value, "CML_10116")
        self.assertIn("CML_10116", app.error[0].value)
        self.assertEqual(len(app.dataframe[2].value), 192)
        point_history = app.dataframe[2].value
        peak = point_history.loc[point_history["zaman_utc"] == app.select_slider[0].value].iloc[0]
        self.assertAlmostEqual(peak["birikim_60dk_mm"], 13.8525)
        self.assertEqual(peak["sinif_v2"], "yüksek")
        app.select_slider[0].set_value("2015-07-26T03:30:00Z").run(timeout=30)
        self.assertFalse(app.exception)
        self.assertIn("CML_10010", app.error[0].value)
        self.assertEqual(app.selectbox[0].value, "CML_10116")
        app.select_slider[0].set_value("2015-07-25T00:00:00Z").run(timeout=30)
        self.assertFalse(app.exception)
        self.assertFalse(app.error)
        self.assertTrue(any("Eksik geçmiş" in e.value for e in app.info))

    def test_mismatch_never_displays_a_stale_map(self):
        from unittest.mock import patch
        from streamlit.testing.v1 import AppTest
        from src.integration.pipeline import DataError

        app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=30)
        with patch("src.integration.reporting.build_analysis", side_effect=DataError("Eksik zaman")):
            app.select_slider[0].set_value("2015-07-26T03:45:00Z").run(timeout=30)
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric), 0)
        self.assertEqual([e.value for e in app.error], ["Veri işlenemedi: Eksik zaman"])

    def test_openmrg_preview_is_rain_only(self):
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=30)
        app.radio[0].set_value("Göteborg · Kaba yağış").run(timeout=30)
        self.assertFalse(app.exception)
        self.assertFalse(app.error)
        self.assertEqual(len(app.dataframe), 1)
        frame = app.dataframe[0].value
        self.assertEqual(frame["istasyon_adi"].nunique(), 10)
        self.assertNotIn("risk_seviyesi", frame)
        self.assertEqual(frame["zaman"].unique().tolist(), [app.select_slider[0].value])
        self.assertIn("hesaplanmıyor", app.info[0].value)

    def test_time_selection_and_upload_empty_state(self):
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=30)
        app.radio[0].set_value("Örnek simülasyon").run(timeout=30)
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "5")
        self.assertEqual(len(app.error), 2)
        self.assertIn("SİMÜLASYON", app.warning[0].value)
        self.assertEqual(app.selectbox[0].value, "DEMO_01")
        # Tablo 0 tüm noktalar, tablo 1 katkılar, tablo 2 seçili noktanın geçmişi.
        history = app.dataframe[2].value
        self.assertEqual(list(history["yagis_mm_saat"]), [0, 20, 45])
        app.selectbox[0].set_value("DEMO_05").run(timeout=30)
        self.assertFalse(app.exception)
        self.assertEqual(list(app.dataframe[2].value["yagis_mm_saat"]), [0, 5, 15])

        app.select_slider[0].set_value("2026-12-11T09:00:00Z").run(timeout=30)
        self.assertFalse(app.exception)
        self.assertEqual(len(app.error), 0)
        self.assertEqual(app.metric[1].value, "5")
        factors = app.dataframe[1].value
        self.assertAlmostEqual(factors["Puan"].sum(), 0)

        app.radio[0].set_value("CSV yükle").run(timeout=30)
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric), 0)
        self.assertTrue(any("birlikte yükleyin" in element.value for element in app.info))

    def test_single_timestamp_input_renders_without_slider_error(self):
        from unittest.mock import patch
        from streamlit.testing.v1 import AppTest
        from src.integration.reporting import build_analysis

        rain = (ROOT / "data/sample/yagis_sahte.csv").read_bytes()
        land = (ROOT / "data/sample/arazi_sahte.csv").read_bytes()
        single = b"\n".join(rain.splitlines()[:6])
        analysis = build_analysis(single, land, "uploaded_unverified")
        with patch("src.integration.reporting.build_analysis", return_value=analysis):
            app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=30)
            self.assertFalse(app.exception)
            app.radio[0].set_value("Örnek simülasyon").run(timeout=30)
        self.assertFalse(app.exception)
        self.assertEqual(len(app.select_slider), 0)
        self.assertEqual(app.metric[0].value, "5")
