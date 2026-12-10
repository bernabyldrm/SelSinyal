# Sistem Mimarisi

Bu klasör, SelSinyal prototipinin sistem mimarisi şemalarını, veri akış diyagramlarını ve teknik tasarım dokümanlarını içerir.

## Veri ve İşlem Akışı

```mermaid
flowchart LR
    A["Açık Mikrodalga Verisi<br/>(OpenMRG / Hollanda)"] --> B["src/rainfall<br/>(2. Kişi)"]
    B --> C["yagis_cikti_son.csv<br/>(data/processed)"]
    D["Coğrafi Veriler<br/>(DEM, SoilGrids, WorldCover)"] --> E["arazi_tablosu_son.csv<br/>(1. Kişi -> data/processed)"]
    C --> F["src/flood_risk & src/integration<br/>(3. Kişi)"]
    E --> F
    F --> G["risk_cikti_son.csv<br/>(düşük / orta / yüksek)"]
    G --> H["src/dashboard<br/>(Streamlit + Folium Harita)"]
    H --> I["Uyarı Demosu<br/>(Risk = yüksek -> Konum + Uyarı Metni)"]
```

## Teslimat Notu
- **Sorumlu:** 3. Kişi
- **Beklenen çıktı:** `draw.io` ile hazırlanmış nihai sistem mimarisi şeması (kaynak `.drawio` ve dışa aktarılmış `.png` dosyası) — **Hedef tarih:** 20 Aralık.
- Ortak veri şemaları için [VERI_FORMATLARI.md](../technical/VERI_FORMATLARI.md) belgesine bakın.
