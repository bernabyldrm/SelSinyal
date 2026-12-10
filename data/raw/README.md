# Ham Veriler (`data/raw`)

Bu klasör, dış kaynaklardan indirilen ham veri setlerini barındırır:
- **Mikrodalga / Yağış:** OpenMRG (İsveç) veya Hollanda açık CML veri setleri *(2. Kişi)*
- **Coğrafi Veriler:** Copernicus DEM / OpenTopography (yükseklik & eğim), SoilGrids (toprak), ESA WorldCover (arazi örtüsü) *(1. Kişi)*

## Kurallar
- Ham veriler **doğrudan değiştirilmez**; tüm temizlenmiş çıktılar `data/processed/` altına yazılır.
- İndirilen her veri setinin kaynağı, lisansı ve indirme tarihi belgelenmelidir.
- Büyük boyutlu ham veri dosyaları gerekirse `.gitignore` üzerinden takip dışı bırakılır ve indirme bağlantısı dokümante edilir.
