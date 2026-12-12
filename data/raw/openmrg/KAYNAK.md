# OpenMRG Ham Veri Kaynağı ve Lisans Kaydı

- **Veri seti:** OpenMRG (*Open data from Microwave links, Radar, and Gauges for rainfall quantification in Gothenburg, Sweden*)
- **Bölge:** Göteborg, İsveç
- **Orijinal kaynak & DOI:** Andersson, J. C. M., Olsson, J., van de Beek, R., Hansryd, J., Andersson, H., & Persson, J. (2022). *Earth System Science Data*, Zenodo DOI: `10.5281/zenodo.7107689` (NetCDF üst verisi v1.1 DOI: `10.5281/zenodo.6673750`)
- **Kullanılan 8 günlük açık alt küme:** OpenSense Action `opensense_example_data` deposu (https://github.com/OpenSenseAction/opensense_example_data/tree/main/OpenMRG), zaman aralığı: `2015-07-22` – `2015-07-29`
- **Lisans:** CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0)
- **İndirme tarihi:** 2026-12-11
- **İndirme betiği:** `python src/rainfall/download_openmrg.py`
- **Dosyalar (`.gitignore` ile takip dışı):**
  - `openmrg_cml_8d.nc` (~25.6 MB — 8 günlük ticari mikrodalga bağlantı verisi)
  - `openmrg_municp_gauge_8d.nc` (~0.12 MB — Göteborg belediye yağmur ölçer verisi)
  - `openmrg_smhi_gauge_8d.nc` (~0.02 MB — SMHI yağmur ölçer verisi)
