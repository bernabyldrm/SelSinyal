# Sistem Entegrasyonu (`src/integration`)

**Sorumlu:** 3. Kişi (Sel Riski, Harita ve Sistem Sorumlusu)

## Kapsam
`src/rainfall/`, `src/flood_risk/` ve `src/dashboard/` bileşenlerini [VERI_FORMATLARI.md](../../docs/technical/VERI_FORMATLARI.md) içindeki dondurulmuş CSV sözleşmeleri üzerinden uçtan uca bağlayan akış ve yardımcı betikler burada yer alır.

## Kritik Bağlılık Zinciri (Hafta 2)
1. **15 Aralık:** `data/processed/arazi_tablosu_son.csv` (1. Kişi)
2. **16 Aralık:** `data/processed/yagis_cikti_son.csv` (2. Kişi)
3. **17–18 Aralık:** Uçtan uca entegrasyon ve `data/processed/risk_cikti_son.csv` üretimi (3. Kişi)
