# Coğrafi / Arazi Verileri Kaynak, Lisans ve İşleme Kaydı

Bu belge, `data/processed/arazi_tablosu_kaba.csv` (5 nokta) ve `data/processed/arazi_tablosu_son.csv` (10 nokta) dosyalarının üretildiği açık bilimsel veri kaynaklarını, lisanslarını, erişim tarihini ve dönüşüm yöntemlerini kaydeder.

- **Pilot bölge:** Göteborg, İsveç (`WGS 84 / EPSG:4326`, enlem `57.62978 – 57.75714`, boylam `11.76859 – 12.06997`)
- **Nokta seçimi:** 2. Kişinin OpenMRG yağış çıktısındaki (`yagis_cikti_kaba.csv` / `yagis_cikti_son.csv`) 10 ticari mikrodalga bağlantısının (`CML_10010` – `CML_10354`) birebir aynı orta nokta koordinatları kullanılmıştır.
- **Veri çekim tarihi:** `2026-12-15`
- **Sorumlu:** 1. Kişi (Araştırma, Veri ve Başvuru Sorumlusu)

---

## 1. Kullanılan Açık Veri Kaynakları ve Lisanslar

### 1.1. Yükseklik ve Eğim (`yukseklik_m`, `egim_yuzde`)
- **Veri seti:** Copernicus EU-DEM v1.1 (Avrupa Çevre Ajansı / Copernicus Kara İzleme Servisi, 25 m mekânsal çözünürlük)
- **Erişim servisi:** OpenTopoData açık API (`https://api.opentopodata.org/v1/eudem25m`)
- **Lisans:** Copernicus açık ve ücretsiz tam erişim politikası (EEA / EU-DEM; ticari/akademik açık kullanım, kaynak gösterimi ile)
- **Eğim hesaplama yöntemi:** Her noktanın tam koordinatı ($z_C$) ile 50 m kuzey ($z_K$), güney ($z_G$), doğu ($z_D$) ve batı ($z_B$) komşu noktalarının yükseklikleri çekilerek merkezi sonlu fark yöntemiyle yüzde eğim hesaplanmıştır:
  $$\frac{\partial z}{\partial y} = \frac{z_K - z_G}{100\text{ m}}, \quad \frac{\partial z}{\partial x} = \frac{z_D - z_B}{100\text{ m}}, \quad \text{eğim (\%)} = \sqrt{\left(\frac{\partial z}{\partial x}\right)^2 + \left(\frac{\partial z}{\partial y}\right)^2} \times 100$$

### 1.2. Toprak Türü (`toprak_turu`)
- **Veri seti:** ISRIC SoilGrids v2.0 (250 m küresel çözünürlük; `clay`, `sand`, `silt` katmanları)
- **Erişim servisi:** ISRIC REST API (`https://rest.isric.org/soilgrids/v2.0/properties/query`)
- **Lisans:** CC BY 4.0 (`https://creativecommons.org/licenses/by/4.0/`)
- **Derinlik birleştirme:** Üst toprak profilini (0–30 cm) temsil etmek üzere `0–5 cm` (ağırlık 5), `5–15 cm` (ağırlık 10) ve `15–30 cm` (ağırlık 15) ortalama değerlerinin kalınlık ağırlıklı ortalaması alınmış ve `g/kg` değerleri 10'a bölünerek yüzdeye (`%`) çevrilmiştir.
- **Kentsel maske notu (Şeffaflık):** SoilGrids v2.0, yoğun kentsel/yapılaşmış pikselleri (asfalt/bina altı) bilinçli olarak `null` maskeler. `CML_10227` (Torslanda) ve `CML_10330` (Askim) doğrudan kendi koordinatından değer döndürmüştür. Şehir içinde maskeli kalan diğer 8 nokta için aynı mahalledeki **en yakın maskelenmemiş doğal toprak pikseli** (7 noktada 400 m, rıhtım kıyısındaki `CML_10010` noktasında 1400 m mesafeden) sorgulanmıştır.
- **USDA Toprak Dokusu Dönüşümü:**
  - `7 <= kil < 27`, `28 <= silt < 50`, `kum <= 52` → `tin` *(İng. Loam)*
  - `kil < 20` ve `kum > 52` (ve `silt + 2*kil >= 30`) → `kumlu_tin` *(İng. Sandy Loam)*

### 1.3. Arazi Örtüsü (`arazi_ortusu`)
- **Veri seti:** Sentinel-2 10m Land Use/Land Cover (Impact Observatory, Microsoft ve Esri ortak üretimi; 10 m mekânsal çözünürlük)
- **Erişim servisi:** ArcGIS ImageServer açık `identify` uç noktası (`https://ic.imagery1.arcgis.com/arcgis/rest/services/Sentinel2_10m_LandCover/ImageServer/identify`)
- **Lisans:** CC BY 4.0 (`https://creativecommons.org/licenses/by/4.0/`)
- **Sınıf dönüşümü:** Sentinel-2 10m sınıf kodları [VERI_FORMATLARI.md](../../../docs/technical/VERI_FORMATLARI.md) sabit Türkçe kategorilerine eşlenmiştir (`1/4 -> su`, `2 -> orman`, `5 -> tarim`, `7 -> kentsel`, `8 -> ciplak_arazi`, `11 -> otlak`). Pilot 10 istasyon Göteborg belediye yağmur ölçerlerine en yakın kentsel/yarı-kentsel baz istasyonları olduğundan tümünde uydu sınıfı `7 (Built Area)` → `kentsel` olarak okunmuştur.
- **Not:** İlk aşamada planlanan Terrascope ESA WorldCover WMS ve EEA CORINE REST uç noktaları `2026-12-15` tarihinde erişim/503 hatası verdiği için aynı 10 m Sentinel-2 uydu tabanlı açık CC BY 4.0 veri seti kullanılmıştır.

---

## 2. Nokta Bazlı Ham Ölçüm ve Dönüşüm Özeti

| `nokta_adi` | Bölge (OpenMRG) | Enlem | Boylam | Yükseklik (m) | Eğim (%) | SoilGrids Mesafe | Kil / Kum / Silt (%) | `toprak_turu` | S2-10m Kod | `arazi_ortusu` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `CML_10010` | Barlastplatsen | 57.70140 | 11.94678 | 2.38 | 4.56 | 1400 m K | 17.0 / 48.0 / 34.8 | `tin` | 7 | `kentsel` |
| `CML_10014` | Lilla Bommen | 57.72205 | 11.96848 | 3.93 | 0.96 | 400 m G | 13.6 / 52.6 / 33.8 | `kumlu_tin` | 7 | `kentsel` |
| `CML_10044` | Bergsjön | 57.75714 | 12.06997 | 86.29 | 5.92 | 400 m D | 12.8 / 61.0 / 26.2 | `kumlu_tin` | 7 | `kentsel` |
| `CML_10050` | Tolered | 57.72910 | 11.92542 | 16.28 | 1.29 | 400 m K | 17.6 / 52.0 / 30.4 | `tin` | 7 | `kentsel` |
| `CML_10064` | Järnbrottsmotet | 57.64498 | 11.95584 | 6.83 | 0.89 | 400 m D | 20.1 / 48.6 / 31.3 | `tin` | 7 | `kentsel` |
| `CML_10099` | Torpagatan | 57.72071 | 12.03277 | 36.58 | 3.23 | 400 m G | 14.4 / 59.5 / 26.0 | `kumlu_tin` | 7 | `kentsel` |
| `CML_10116` | Chalmers | 57.68231 | 11.98526 | 54.54 | 0.68 | 400 m G | 14.5 / 55.6 / 30.0 | `kumlu_tin` | 7 | `kentsel` |
| `CML_10227` | Torslanda | 57.70889 | 11.76859 | 4.17 | 2.79 | 0 m (nokta) | 20.5 / 50.1 / 29.4 | `tin` | 7 | `kentsel` |
| `CML_10330` | Askim | 57.62978 | 11.94229 | 30.44 | 18.59 | 0 m (nokta) | 16.6 / 55.5 / 28.0 | `kumlu_tin` | 7 | `kentsel` |
| `CML_10354` | Drakegatan | 57.70746 | 11.99966 | 43.68 | 8.29 | 400 m G | 17.3 / 48.5 / 34.2 | `tin` | 7 | `kentsel` |
