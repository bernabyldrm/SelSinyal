# SelSinyal — Ortak Veri Formatları ve Teslim Standartları

Bu belge, modüller arası entegrasyonun bozulmaması için **dondurulmuş** CSV veri sözleşmelerini, pilot bölge kararını ve standart teslim dosya adlarını tanımlar.

---

## 1. Pilot Bölge Kararı

- **Temel Kural:** Açık mikrodalga yağış verisi (örn. OpenMRG / İsveç veya Hollanda veri seti) hangi coğrafi bölgeye aitse, arazi tablosu da **aynı bölgeden** çıkarılır.
- **Gerekçe:** Yağış verisinin bir ülkeden, arazi/eğim verisinin başka bir ülkeden alınması test sonuçlarını coğrafi olarak tutarsız kılar.
- **Türkiye / Turkcell Bağlantısı:** Başvuru formunda *"Yöntem açık veriyle doğrulandı; Türkiye'ye uyarlama ve Turkcell şebeke verisi entegrasyonu yol haritasında"* şeklinde konumlandırılır.

---

## 2. Genel CSV ve Koordinat Standartları

Tüm CSV dosyaları aşağıdaki teknik kurallara uymalıdır:
- **Karakter kodlaması:** `UTF-8`
- **Sütun ayırıcı:** Virgül (`,`)
- **Ondalık ayırıcı:** Nokta (`.`)
- **Koordinat sistemi:** `WGS 84 (EPSG:4326)` — enlem (`-90..90`), boylam (`-180..180`)
- **Zaman formatı:** ISO-8601 (`YYYY-MM-DDTHH:MM:SSZ`, örn. `2015-08-15T14:00:00Z`)
- **Risk seviyesi değerleri:** Küçük harf Türkçe — yalnızca `düşük`, `orta`, `yüksek`

---

## 3. Değişmez 3 CSV Şeması

### 3.1. Yağış Çıktısı (`yagis_cikti_kaba.csv`, `yagis_cikti_son.csv`)
- **Üreten:** 2. Kişi (`src/rainfall/`)
- **Hedef klasör:** `data/processed/`
- **Zorunlu sütunlar:**

| Sütun | Tip | Açıklama / Örnek |
| :--- | :--- | :--- |
| `istasyon_adi` | string | Mikrodalga bağlantısı veya istasyon kimliği (örn. `LINK_001`) |
| `enlem` | float | WGS 84 enlem (örn. `57.7089`) |
| `boylam` | float | WGS 84 boylam (örn. `11.9746`) |
| `zaman` | string (ISO-8601) | Ölçüm zamanı (örn. `2015-08-15T14:00:00Z`) |
| `yagis_mm_saat` | float | Hesaplanan yağış şiddeti, mm/saat (örn. `18.4`) |

> **Mikrodalga Bağlantı (CML) Geometrisi Notu:** OpenMRG gibi mikrodalga veri setleri iki uçlu hat (`lat_1, lon_1` – `lat_2, lon_2`) olarak gelir. `enlem` ve `boylam` sütunlarına bağlantının orta noktası yazılmalı; `istasyon_adi` ile `arazi_tablosu` içindeki `nokta_adi` eşleşmesinin ID üzerinden mi yoksa en yakın koordinat üzerinden mi yapılacağı 2. ve 3. Kişi arasında sabitlenmelidir.

---

### 3.2. Arazi Tablosu (`arazi_tablosu_kaba.csv`, `arazi_tablosu_son.csv`)
- **Üreten:** 1. Kişi (`data/raw/` kaynaklarından)
- **Hedef klasör:** `data/processed/`
- **Önerilen açık kaynaklar:** Copernicus DEM / OpenTopography (yükseklik & eğim), SoilGrids (toprak), ESA WorldCover (arazi örtüsü), QGIS ile hizalama.
- **Zorunlu sütunlar:**

| Sütun | Tip | Açıklama / Örnek |
| :--- | :--- | :--- |
| `nokta_adi` | string | Pilot bölgedeki analiz noktası kimliği (örn. `NOKTA_01`) |
| `enlem` | float | WGS 84 enlem |
| `boylam` | float | WGS 84 boylam |
| `yukseklik_m` | float | Deniz seviyesinden yükseklik, metre (örn. `42.5`) |
| `egim_yuzde` | float | Yüzde eğim (örn. `12.3`) |
| `toprak_turu` | string | Toprak sınıfı / geçirgenlik kategorisi (örn. `kil`, `kumlu_tin`) |
| `arazi_ortusu` | string | Arazi örtüsü sınıfı (örn. `kentsel`, `orman`, `tarim`) |

---

### 3.3. Sel Riski Çıktısı (`risk_cikti_sahte.csv`, `risk_cikti_son.csv`)
- **Üreten:** 3. Kişi (`src/flood_risk/` ve `src/integration/`)
- **Hedef klasör:** Sahte veri için `data/sample/`, gerçek entegrasyon çıktısı için `data/processed/`
- **Zorunlu sütunlar:**

| Sütun | Tip | Açıklama / Örnek |
| :--- | :--- | :--- |
| `nokta_adi` | string | `arazi_tablosu` ile eşleşen nokta kimliği |
| `zaman` | string (ISO-8601) | Değerlendirme zamanı |
| `yagis_mm_saat` | float | O noktaya karşılık gelen yağış şiddeti (mm/saat) |
| `risk_seviyesi` | enum | `düşük`, `orta` veya `yüksek` |

---

## 4. Standart Teslim Dosyaları Özeti

| Dosya Adı | Klasör | Sorumlu | Hedef Tarih |
| :--- | :--- | :--- | :--- |
| `arazi_tablosu_kaba.csv` (5 nokta) | `data/processed/` | 1. Kişi | 13 Aralık |
| `yagis_cikti_kaba.csv` | `data/processed/` | 2. Kişi | 13 Aralık |
| `risk_cikti_sahte.csv` | `data/sample/` | 3. Kişi | 13 Aralık |
| `arazi_tablosu_son.csv` (10 nokta) | `data/processed/` | 1. Kişi | **15 Aralık Salı** |
| `yagis_cikti_son.csv` | `data/processed/` | 2. Kişi | **16 Aralık Çarşamba** |
| `risk_cikti_son.csv` | `data/processed/` | 3. Kişi | **17–18 Aralık** |
| Prototip ekran görüntüleri | `outputs/screenshots/` | 3. Kişi | **19 Aralık** |
| Sistem mimarisi şeması (`draw.io`) | `docs/architecture/` | 3. Kişi | **20 Aralık** |
