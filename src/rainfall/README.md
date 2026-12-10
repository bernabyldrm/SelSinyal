# Yağış Tahmin Modülü (`src/rainfall`)

**Sorumlu:** 2. Kişi (Yağış ve Sinyal Analizi Sorumlusu)

## Kapsam
- OpenMRG (İsveç) / Hollanda açık mikrodalga bağlantı verilerinin okunması ve temizlenmesi (`pycomlink` / Python)
- Kuru/yağmurlu dönem ayrımı ve sinyal zayıflamasından yağış şiddeti (`mm/saat`) hesabı
- Yağmur ölçer verisiyle karşılaştırma ve **tek doğrulama metriği** (korelasyon veya ortalama hata)
- Kesinti tahmini için veri yeterliliği değerlendirmesi

## Standart Çıktı
- `data/processed/yagis_cikti_kaba.csv` (13 Aralık)
- `data/processed/yagis_cikti_son.csv` (**16 Aralık**)
- Şema: `istasyon_adi, enlem, boylam, zaman, yagis_mm_saat` ([VERI_FORMATLARI.md](../../docs/technical/VERI_FORMATLARI.md))

> **Ekstra Özellik Kapısı:** 30–60 dk yağış tahmini yalnızca 16 Aralık'ta ana çıktı ve doğrulama metriği tamamlandıysa denenir.
