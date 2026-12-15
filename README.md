# SelSinyal

**Veri Odaklı Sel Riski İzleme ve Erken Uyarı Prototipi**

SelSinyal, hücresel baz istasyonları arasındaki mikrodalga sinyal zayıflamasından (*microwave link attenuation*) yağış şiddetini tahmin etmeyi, bu yağış bilgisini coğrafi faktörlerle (yükseklik, eğim, toprak türü, arazi örtüsü) birleştirerek yerel sel riskini değerlendirmeyi ve harita tabanlı bir panel üzerinden konum bazlı uyarılar göstermeyi hedefleyen bir öğrenci prototip projesidir (*Turkcell Yarının Teknoloji Liderleri* kapsamında geliştirilmektedir).

---

## 20 Aralık için hazırlanan sürüm

[Teslim özeti](docs/TESLIM_20_ARALIK.md) · [Ekran görüntüleri](outputs/screenshots/README.md) · [Sistem şeması](docs/architecture/README.md) · [Başvuru bölümü 5](docs/application/BOLUM_5.txt)

Harita, uyarı ve standart CSV aynı v1.1 sonuçlarını kullanır. Göteborg görünümünde **Puanın oluşumu** sekmesi son bir saatlik birikimi ayrı bir deney olarak gösterir. Deney alanları analiz ZIP’inde bulunur. İlk üç aralıkta yeterli geçmiş yoktur. Sol üstten veri kaynağı değiştirilebilir.

## Yerel prototipi çalıştırma

Depo kökünde Python 3.13 ile kurulum ve test

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python -m streamlit run app.py
```

- **Göteborg · Risk ve yağış** son yağış v2 ve 10 noktalı arazi tablosuyla açılır. 26 Temmuz 2015 03.15 UTC’deki en yüksek yağış tahmini seçilidir. Gösterim puanı saha verisiyle kalibre edilmedi.
- **Göteborg · Kaba yağış** karşılaştırma için yalnızca ilk yağış tahminlerini gösterir.
- **Örnek simülasyon** beş temsili İstanbul noktası içerir.
- **CSV yükle** aynı kimlik ve koordinatları taşıyan iki tablo bekler.

Göteborg çıktısını ve analiz paketini aşağıdaki komutla yeniden üretebilirsin. Harita altlığı için internet gerekir. Risk hesabı ekip CSV’lerinden çalışır.

```bash
python -m src.integration.pipeline --goteborg --bundle outputs/analyses/goteborg_analiz.zip
```

Komutu seçenek vermeden çalıştırırsan yalnızca örnek simülasyon CSV’si üretilir. Paket orijinal girdileri içerir. [Entegrasyon raporu](docs/technical/SEL_RISKI_VE_SISTEM.md) · [3. kişi yol haritası](docs/ROADMAP_3_KISI.md) · [Puanlama yöntemi](docs/technical/DEMO_YONTEMI.md)

## Proje Hedefleri ve Kapsamı

Gösterim prototipi için **5 temel çıktı**:
1. **Yağış Modülü (`src/rainfall/`):** Açık mikrodalga bağlantı verisinden yağış şiddeti (`mm/saat`) hesabı ve yağmur ölçer ile tek bir doğrulama metriği.
2. **Sel Riski Modülü (`src/flood_risk/`):** Yağış verisini arazi/coğrafi değişkenlerle birleştirerek `düşük`, `orta` veya `yüksek` risk seviyesi hesabı.
3. **Harita ve Panel (`src/dashboard/`):** Pilot bölgedeki yağış ve risk seviyelerinin harita üzerinde renklerle görselleştirilmesi.
4. **Uyarı Demosu:** Risk seviyesi `yüksek` olduğunda konum bilgisi ve örnek uyarı metninin ekranda gösterilmesi.
5. **Teknik Kanıt (`docs/`, `outputs/`):** Veri kaynakları, yöntem, doğrulama metriği, sınırlılıklar, sistem mimarisi şeması ve ekran görüntüleri.

> **Pilot Bölge İlkesi:** Coğrafi tutarlılık için açık mikrodalga yağış verisi hangi bölgeye aitse (örn. OpenMRG / İsveç veya Hollanda) arazi verisi de aynı bölgeden hazırlanır; Türkiye ve Turkcell şebeke verisi entegrasyonu yol haritasında konumlandırılır.

---

## Göteborg prototipinin veri kaynakları ve yazılımı

- **Dil & Veri İşleme:** Python (`pandas`, `numpy`, `xarray`)
- **Açık Mikrodalga & Yağış Verisi:** OpenMRG (Göteborg, İsveç)
- **Coğrafi Veriler:** Copernicus EU-DEM (yükseklik ve eğim), SoilGrids (toprak), Sentinel-2 (arazi örtüsü) (`WGS 84 / EPSG:4326`)
- **Harita ve Arayüz:** Streamlit + Folium

---

## Depo Yapısı ve Temel Dokümanlar

- Görev dağılımı ve takvim için [PROJE_PLANI_VE_KURALLAR.md](docs/PROJE_PLANI_VE_KURALLAR.md) dosyasına bakın.
- **[Ortak Veri Formatları ve Teslim Standartları](docs/technical/VERI_FORMATLARI.md)** — Değişmez 3 CSV şeması ve standart teslim dosya adları
- **[Sistem Mimarisi](docs/architecture/README.md)** — Girdi–işlem–çıktı akışı ve `draw.io` şeması

```text
SelSinyal/
├── data/
│   ├── raw/            # İndirilen ham veriler (değiştirilmez)
│   ├── processed/      # Temizlenmiş ve standart teslim CSV dosyaları
│   └── sample/         # Geliştirme ve test için sahte/örnek veriler
├── src/
│   ├── rainfall/       # Mikrodalga verisinden yağış tahmini
│   ├── flood_risk/     # Yağış + arazi verisiyle sel riski hesabı
│   ├── dashboard/      # Harita arayüzü ve uyarı demosu
│   └── integration/    # Modüller arası uçtan uca entegrasyon
├── docs/
│   ├── PROJE_PLANI_VE_KURALLAR.md
│   ├── architecture/   # Sistem mimarisi ve akış şemaları
│   ├── research/       # Araştırma, pazar/rakip, KVKK ve görüşme notları
│   └── technical/      # Veri formatları sözleşmesi ve teknik raporlar
├── outputs/
│   ├── figures/        # Grafikler ve doğrulama görselleri
│   └── screenshots/    # Prototip ve uyarı demosu ekran görüntüleri
└── tests/              # Format doğrulama ve modül testleri
```

---

## Geliştirme Durumu ve Kurallar

- **Durum:** Aktif prototip geliştirme aşamasında (3 kişilik öğrenci geliştirme ekibi).
- **Katkı ve Çalışma Kuralları:** Tüm teslimatlar standart dosya adları ve dondurulmuş CSV şemalarıyla yapılır. Görev dağılımı ve takvim için [PROJE_PLANI_VE_KURALLAR.md](docs/PROJE_PLANI_VE_KURALLAR.md) dosyasına bakın.

## Sorumluluk Reddi (Disclaimer)

Bu prototip yalnızca araştırma ve gösterim amaçlıdır. Ürettiği çıktılar resmî meteoroloji tahmini, sel öngörüsü veya acil durum uyarısı yerine geçmez.
