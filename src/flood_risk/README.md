# Sel Riski Değerlendirme Modülü (`src/flood_risk`)

**Sorumlu:** 3. Kişi (Sel Riski, Harita ve Sistem Sorumlusu)

## Kapsam
- Arazi tablosundaki coğrafi değişkenler (`yukseklik_m`, `egim_yuzde`, `toprak_turu`, `arazi_ortusu`) ile yağış şiddetini (`yagis_mm_saat`) birleştirerek yerel sel riskini hesaplar.
- Hafta 1'de basit kural tablosu (`v1`) ile sahte veri üzerinde çalışır; Hafta 2'de gerçek verilerle bağlanır.

## Girdi ve Çıktı
- **Girdiler:** `data/processed/arazi_tablosu_son.csv` + `data/processed/yagis_cikti_son.csv`
- **Çıktı:** `risk_cikti_sahte.csv` (`data/sample/`) / `risk_cikti_son.csv` (`data/processed/`)
- **Şema:** `nokta_adi, zaman, yagis_mm_saat, risk_seviyesi` (`düşük`, `orta`, `yüksek`) — ayrıntılar: [VERI_FORMATLARI.md](../../docs/technical/VERI_FORMATLARI.md)
