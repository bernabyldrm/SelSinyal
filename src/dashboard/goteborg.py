"""Göteborg bağlantılarının tarihsel yağış tahminleri."""

import folium
import streamlit as st
from streamlit_folium import st_folium

from src.integration.pipeline import ROOT, read_csv


def show_rain():
    path = ROOT / "data/processed/yagis_cikti_kaba.csv"
    rows = read_csv(path.read_text(encoding="utf-8-sig"), "rain")
    times = sorted({r["zaman"] for r in rows})
    peak = max(rows, key=lambda r: r["yagis_mm_saat"])
    st.subheader("Göteborg · İlk yağış tahminleri")
    st.info("Karşılaştırma için yalnızca v1 yağış verileri gösteriliyor. Bu görünümde risk hesaplanmıyor.")
    st.caption("15 dakikalık ortalama şiddet (mm/saat). Boş aralıklar işleme sırasında "
               "sıfıra çevrilebildiğinden her sıfır kuru hava anlamına gelmez.")
    selected = st.select_slider("Ölçüm zamanı (UTC)", times, value=peak["zaman"]) if len(times) > 1 else times[0]
    current = sorted((r for r in rows if r["zaman"] == selected),
                     key=lambda r: r["yagis_mm_saat"], reverse=True)
    st.metric("Seçili anda en yüksek yağış", f"{current[0]['yagis_mm_saat']:.2f} mm/saat")
    st.caption(f"{selected} · {len(current)} bağlantı · Daire büyüklüğü yağış şiddetini gösterir.")
    view = folium.Map(tiles="OpenStreetMap")
    positions = []
    for row in current:
        position = [row["enlem"], row["boylam"]]
        positions.append(position)
        rain = row["yagis_mm_saat"]
        folium.CircleMarker(position, radius=5 + 2 * rain ** 0.5, color="#1261a0",
                            fill=True, fill_opacity=0.65,
                            tooltip=f"{row['istasyon_adi']} · {rain:g} mm/saat").add_to(view)
    view.fit_bounds(positions, padding=(30, 30), max_zoom=14)
    st_folium(view, height=420, use_container_width=True, returned_objects=[])
    st.dataframe(current, hide_index=True, width="stretch")
