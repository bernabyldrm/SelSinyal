# SelSinyal — Yağış Modülü Teknik Raporu ve Doğrulama Sonuçları

> **Modül:** `src/rainfall/` | **Sorumlu:** 2. Kişi (Yağış ve Sinyal Analizi) | **Veri Sözleşmesi:** [VERI_FORMATLARI.md](VERI_FORMATLARI.md)

---

## 1. Veri Kaynağı ve Pilot Bölge

- **Veri seti:** OpenMRG — *Open data from Microwave links, Radar, and Gauges* (Göteborg, İsveç; Andersson vd., 2022; Zenodo DOI: `10.5281/zenodo.7107689`, lisans: CC BY-SA 4.0). Kaynak kaydı: [KAYNAK.md](../../data/raw/openmrg/KAYNAK.md).
- **Kapsam:** 8 günlük mikrodalga bağlantı (CML) alt kümesi (`2015-07-22` – `2015-07-29`, 364 CML, 10 saniye örnekleme) ve 10 Göteborg belediye yağmur ölçeri (1 dakikalık yağış miktarı, mm).
- **Seçili 10 bağlantı:** 10 belediye yağmur ölçerine coğrafi olarak en yakın, eksiksiz verili 10 çift yönlü CML bağlantısı (`CML_10064`, `CML_10099`, `CML_10044`, `CML_10227`, `CML_10116`, `CML_10050`, `CML_10010`, `CML_10354`, `CML_10014`, `CML_10330`), uzunluk aralığı `0.42–3.90 km`, frekans aralığı `28.2–38.6 GHz`, dikey (`V`) polarizasyon.
- **Pilot bölge sınır kutusu (WGS 84):** Enlem `57.62978 – 57.75714`, Boylam `11.76859 – 12.06997`.
- **Çıktı dosyası:** [yagis_cikti_son.csv](../../data/processed/yagis_cikti_son.csv) — 48 saatlik ana yağış olayı penceresi (`2015-07-25T00:00:00Z` – `2015-07-26T23:45:00Z`), 15 dakikalık aralıklarla **1.920 satır** (10 istasyon × 192 zaman adımı; 1.380 kuru, 540 yağmurlu).

---

## 2. Yöntem ve Hafta 2 Kalibrasyonu

1. **Ön işleme:** Geçersiz alıcı/verici okumaları (`RSL <= -90 dBm` veya aralık dışı `TSL`) maskelenir; toplam zayıflama $TL = TSL - RSL$ hesaplanarak 1 dakikalık ortalamaya indirgenir (en fazla 5 dakikalık kısa kopukluklar enterpole edilir, uzun kopukluklar `NaN` olarak korunur).
2. **Nedensel (gerçek zamanlı uyumlu) kuru/yağmurlu ayrımı ve kuru referans:**
   - Gerçek zamanlı erken uyarı senaryosunda gelecekteki ölçümlerden bilgi sızdırmamak için tüm yuvarlanan pencereler geriye dönük (`center=False`) çalıştırılır.
   - Kaba kuru referans: son 24 saatin 15. yüzdeliği.
   - Yağmurlu dönem tespiti: son 60 dakikanın standart sapması `> 0.50 dB` **veya** kaba referans üstü zayıflama `> 1.5 dB`.
   - Dinamik kuru referans: yalnızca kuru dakikalardan son 12 saatin medyanı; yağmurlu aralıklarda son bilinen kuru referans ileri taşınır (`ffill`).
3. **28–38 GHz ıslak anten düzeltmesi (WAA):**
   - Hafta 1 kaba sürümünde (`wet_antenna_max_db = 1.5 dB`, `tau = 2.0 dB`), özellikle kısa bağlantılarda ($L < 1\text{ km}$) sabit radom su filmi zayıflamasının $1/L$ ile bölünmesi sonucu **2.15x–3.88x** aşırı yağış tahmini oluştuğu saptandı.
   - Hafta 2 kalibrasyonunda 28–38 GHz bandı için fiziksel literatürle (Leijnse vd., 2008; Pastorek vd., 2022) uyumlu tek bir küresel parametre seti (`wet_antenna_max_db = 3.2 dB`, `wet_antenna_tau_db = 3.0 dB`, `std_threshold_db = 0.50 dB`, `excess_threshold_db = 1.5 dB`) belirlendi. Bağlantı başına ayrı parametre uydurulmadı (aşırı uyumu önlemek için).
4. **ITU-R P.838-3 güç yasası:** Özgül zayıflama $\gamma = A_{\text{yağmur}} / L$ (dB/km) değerinden `src/rainfall/itu_p838.py` içindeki resmî ITU-R P.838-3 katsayılarıyla $R = (\gamma / k)^{1/\alpha}$ (mm/saat) hesaplanır; her bağlantıda iki yönlü alt bağlantının geçerli ortalaması alınıp 15 dakikalık ortalamaya indirgenir.

---

## 3. Doğrulama Sonuçları

### 3.1. Tek Doğrulama Metriği ve Sürüm Kıyaslaması

Başvuru ve teknik doğrulama için seçilen **birincil doğrulama metriği**: 10 Göteborg belediye yağmur ölçeriyle 15 dakikalık yağış şiddeti karşılaştırmasında elde edilen **Ortalama Mutlak Hata (`MAE = 0.32 mm/saat`)** ve destekleyici **Pearson korelasyonu** (istasyon ortalaması `r = 0.83`, 1.920 ölçüm birleşik `r = 0.88`).

| Sürüm / Mod | `WA_max / tau` | `std / exc` | 48s Ort. `r` | 48s Ort. `MAE` (mm/saat) | 48s Ort. `RMSE` (mm/saat) | 48s Toplam Oran (CML/Ölçer) | 7g Genelleme `r` / `MAE` (mm/saat) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **v1 Kaba (Merkezli)** | `1.5 / 2.0 dB` | `0.45 / 1.2 dB` | `0.872` | `0.686` | `1.857` | `2.24x` (`0.98–3.88`) | `0.868` / `0.446` |
| **v2 Kalibreli (Çevrimdışı Merkezli)** | `3.2 / 3.0 dB` | `0.50 / 1.5 dB` | `0.863` | `0.264` | `0.831` | `0.95x` (`0.51–1.64`) | `0.863` / `0.204` |
| **v2 Son (Gerçek Zamanlı Nedensel — `yagis_cikti_son.csv`)** | `3.2 / 3.0 dB` | `0.50 / 1.5 dB` | **`0.834`** | **`0.318`** | **`0.999`** | **`1.08x`** (`0.55–1.84`) | **`0.858` / `0.221`** |

**Temel bulgular:**
- Kısa link kalibrasyonuyla 48 saatlik ortalama `MAE` **%54 azaldı** (`0.686 → 0.318 mm/saat`), toplam yağış oranı **`2.24x → 1.08x`** düzeyine çekilerek 3. Kişinin sel riski eşiklerinde sahte `yüksek` alarm üretme riski giderildi.
- **Nedensel vs Merkezli kıyaslama:** Gerçek zamanlı nedensel pencereye geçildiğinde çevrimdışı merkezli moda kıyasla 48 saatte `MAE` yalnızca `+0.054 mm/saat` (`0.264 → 0.318`), 7 günlük genelleme penceresinde ise yalnızca `+0.017 mm/saat` (`0.204 → 0.221`) artmaktadır. Bu küçük bedel karşılığında gelecekten bilgi sızıntısı (data leakage) tamamen ortadan kaldırılmıştır.
- **7 günlük dış-pencere genellemesi (`2015-07-23` – `2015-07-29`):** Kalibrasyon dışındaki günler dahil edildiğinde de performans korunmaktadır (`r = 0.858`, `MAE = 0.221 mm/saat`, toplam oran `1.18x`).

### 3.2. İstasyon Bazlı Doğrulama Tablosu (v2 Son — 48 Saat)

| İstasyon | Bölge (Ölçer) | Uzunluk (km) | Frekans (GHz) | CML Toplam (mm) | Ölçer Toplam (mm) | Oran | `r` | `MAE` (mm/saat) | `RMSE` (mm/saat) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `CML_10064` | Järnbrottsmotet (`Jarn`) | 3.90 | 28.2 | 9.3 | 16.9 | 0.55x | 0.60 | 0.27 | 0.81 |
| `CML_10099` | Torpagatan (`Torp`) | 0.42 | 38.6 | 30.1 | 29.9 | 1.01x | 0.93 | 0.44 | 1.48 |
| `CML_10044` | Bergsjön (`Bergsj`) | 0.49 | 28.2 | 48.1 | 26.2 | 1.84x | 0.84 | 0.61 | 1.81 |
| `CML_10227` | Torslanda (`Torsl`) | 1.79 | 28.2 | 12.1 | 16.1 | 0.75x | 0.70 | 0.21 | 0.63 |
| `CML_10116` | Chalmers (`Chalm`) | 0.95 | 29.3 | 32.3 | 36.4 | 0.89x | 0.94 | 0.37 | 1.18 |
| `CML_10050` | Tolered (`Tole`) | 1.21 | 38.5 | 19.3 | 11.0 | 1.75x | 0.81 | 0.23 | 0.97 |
| `CML_10010` | Barlastplatsen (`Barl`) | 1.26 | 32.4 | 20.2 | 22.3 | 0.90x | 0.97 | 0.20 | 0.65 |
| `CML_10354` | Drakegatan (`Drakeg`) | 1.07 | 37.3 | 26.3 | 24.2 | 1.09x | 0.97 | 0.22 | 0.58 |
| `CML_10014` | Lilla Bommen (`Lbom`) | 0.53 | 37.3 | 30.0 | 24.8 | 1.21x | 0.82 | 0.38 | 1.17 |
| `CML_10330` | Askim (`Askim`) | 1.06 | 29.2 | 15.2 | 17.8 | 0.85x | 0.75 | 0.26 | 0.71 |
| **Ortalama / Toplam** | **10 İstasyon** | **1.27** | **32.9** | **242.8** | **225.6** | **1.08x** | **0.834** | **0.318** | **0.999** |

Doğrulama ve kalibrasyon karşılaştırma grafiği: [yagis_dogrulama_karsilastirma.png](../../outputs/figures/yagis_dogrulama_karsilastirma.png).

---

## 4. Sınırlılıklar

1. **Hat ortalaması vs noktasal ölçüm:** CML yağışı iki baz istasyonu arasındaki hat boyunca ortalama alırken belediye yağmur ölçeri tek bir noktayı ölçer; konvektif yağış hücrelerinde mekânsal fark kaçınılmazdır (ör. `CML_10064` 3.90 km uzun hat).
2. **Küresel ıslak anten parametresi:** Aşırı uyumu önlemek için tüm 10 bağlantıda tek bir `(3.2 dB, 3.0 dB)` çifti kullanılmıştır. Bu nedenle çok kısa (`CML_10044`, 0.49 km) ve çok uzun (`CML_10064`, 3.90 km) uç bağlantılarda artık sapma kalmaktadır.
3. **İklim ve mevsim kapsamı:** Doğrulama yalnızca İsveç (Göteborg) yaz yağışı (sıvı yağmur) üzerindedir; kar/dolu veya Türkiye'deki farklı frekans bantları (ör. 7–23 GHz) için yerel kalibrasyon gerekecektir.
4. **Başlangıç ısınma penceresi:** Nedensel 24 saatlik kaba referans, sistem ilk kez başlatıldığında kararlı kuru referans için ~24 saatlik geçmiş veri gerektirir.
