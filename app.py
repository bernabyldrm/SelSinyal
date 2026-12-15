"""Çalıştırma: streamlit run app.py"""

import folium
import streamlit as st
from streamlit_folium import st_folium

from src.flood_risk.model import FACTOR_LABELS, METHOD_VERSION, MEDIUM_THRESHOLD, HIGH_THRESHOLD
from src.integration.pipeline import DataError, ROOT, PILOT_LAND, PILOT_RAIN
from src.integration.reporting import build_analysis
from src.dashboard.goteborg import show_rain
from src.dashboard.presentation import title, readings, fmt, compare

st.set_page_config(page_title="SelSinyal | Yağış ve sel riski", page_icon="🌧️", layout="wide",
                   initial_sidebar_state="collapsed")
title()

with st.sidebar:
    st.header("Veri kaynağı")
    source = st.radio("Çalışma modu", ["Göteborg · Risk ve yağış", "Göteborg · Kaba yağış", "Örnek simülasyon", "CSV yükle"])
    rain_file = land_file = None
    if source == "CSV yükle":
        rain_file = st.file_uploader("Yağış CSV", type="csv", key="rain")
        land_file = st.file_uploader("Arazi CSV", type="csv", key="land")
    st.divider()
    st.caption("Bağlantılar kimlik ve orta nokta koordinatlarıyla eşleştirilir. Zamanlar UTC olarak gösterilir.")

if source == "Göteborg · Kaba yağış":
    try:
        show_rain()
    except (DataError, UnicodeError, OSError) as exc:
        st.error(f"Yağış verisi okunamadı. {exc}")
    st.stop()

st.warning(("SİMÜLASYON / " if source == "Örnek simülasyon" else "") + "Deneysel gösterim · Sel sınıfları saha verisiyle doğrulanmadı. Resmî uyarı gönderilmez.")

try:
    if source == "Göteborg · Risk ve yağış":
        kind = "goteborg"
        rain_bytes = PILOT_RAIN.read_bytes()
        land_bytes = PILOT_LAND.read_bytes()
        st.markdown("**Göteborg, İsveç**　/　25–26 Temmuz 2015　·　OpenMRG v2　·　15 dakikalık ortalama　·　Risk v1.1")
    elif source == "Örnek simülasyon":
        kind = "simulation"
        rain_bytes = (ROOT / "data/sample/yagis_sahte.csv").read_bytes()
        land_bytes = (ROOT / "data/sample/arazi_sahte.csv").read_bytes()
        st.info("5 temsili nokta, 3 zaman adımı. Koordinatlar sadece harita yerleşimi içindir; yağış ve arazi değerleri uydurmadır. Bu konumlar pilot bölge seçimi değildir.")
    else:
        kind = "uploaded_unverified"
        if rain_file is None or land_file is None:
            st.info("Devam etmek için yağış ve arazi CSV dosyalarını birlikte yükleyin.")
            st.stop()
        st.caption("Yüklenen CSV · Kaynak doğrulanmadı · Risk v1.1")
        rain_bytes = rain_file.getvalue()
        land_bytes = land_file.getvalue()
    analysis = build_analysis(rain_bytes, land_bytes, kind)
    records = analysis.records
except (DataError, UnicodeError, OSError) as exc:
    st.error(f"Veri işlenemedi: {exc}")
    st.stop()

times = sorted({row["zaman"] for row in records})
if len(times) == 1:
    selected_time = times[0]
    st.caption(f"Tek zaman adımı (UTC): {selected_time}")
else:
    initial = max(records, key=lambda r: r["yagis_mm_saat"])["zaman"] if kind == "goteborg" else times[-1]
    selected_time = st.select_slider("Aralık başlangıcı (UTC)", options=times, value=initial,
                                     format_func=lambda t: t[:16].replace("T", " ") if kind == "goteborg" else t)
current = [row for row in records if row["zaman"] == selected_time]
colors = {"düşük": "#17835b", "orta": "#d38a09", "yüksek": "#d84040"}
columns = st.columns(4)
columns[0].metric("Nokta", len(current))
for column, level in zip(columns[1:], colors):
    column.metric(level.capitalize(), sum(row["risk_seviyesi"] == level for row in current))

overview, detail, series, download = st.tabs(["Risk haritası", "Puanın oluşumu", "Zaman serisi", "Veri ve yöntem"])
with overview:
    map_column, alert_column = st.columns([2, 1])
    with map_column:
        st.subheader("Bağlantı orta noktaları")
        map_view = folium.Map(location=[current[0]["enlem"], current[0]["boylam"]], tiles="OpenStreetMap", zoom_start=12)
        for row in sorted(current, key=lambda r: r["siniflandirma_puani"]):
            # Kimlikler doğrulayıcı tarafından ASCII harf/rakam/_/- ile sınırlandırılır.
            label = f"{row['nokta_adi']} | {row['risk_seviyesi']} | {row['yagis_mm_saat']:g} mm/saat"
            folium.CircleMarker(
                location=[row["enlem"], row["boylam"]], radius=8 + min(row["yagis_mm_saat"], 50) / 5,
                color=colors[row["risk_seviyesi"]], fill=True, fill_opacity=0.83, weight=2,
                tooltip=label, popup=label,
            ).add_to(map_view)
        if len(current) > 1:
            map_view.fit_bounds([[row["enlem"], row["boylam"]] for row in current], padding=(30, 30), max_zoom=14)
        st_folium(map_view, height=382, use_container_width=True, returned_objects=[])
        st.caption("Yeşil: düşük · Turuncu: orta · Kırmızı: yüksek. Daire büyüklüğü yağış şiddetini gösterir. Harita altlığı için internet gerekir.")

    with alert_column:
        st.subheader("Uyarı ekranı")
        high = [row for row in current if row["risk_seviyesi"] == "yüksek"]
        if not high:
            st.info("Seçili anda demo kurallarına göre yüksek riskli nokta yok.")
        for row in high:
            st.error(f"ÖRNEK UYARI · {row['nokta_adi']} · Yüksek")
            readings([("Yağış şiddeti", fmt(row["yagis_mm_saat"]) + " mm/saat"),
                      ("Puan / eşik", f"{fmt(row['demo_puani'])} / {HIGH_THRESHOLD}"),
                      ("Başlangıç", row["zaman"][11:19] + " UTC"),
                      ("Enlem, boylam", f"{row['enlem']:.5f}, {row['boylam']:.5f}")])

        st.caption("Sadece demo. Operatörün veriyi ve yerel koşulları ayrıca incelemesi gerekir.")

    with st.expander("Tüm noktalar ve arazi özellikleri"):
        display_columns = ["nokta_adi", "zaman", "yagis_mm_saat", "risk_seviyesi", "demo_puani", "yukseklik_m", "egim_yuzde", "toprak_turu", "arazi_ortusu"]
        st.dataframe([{key: row[key] for key in display_columns} for row in current], hide_index=True, width="stretch")


with detail:
    st.subheader("Bağlantı seçimi · zaman serisine de uygulanır")
    points = sorted({row["nokta_adi"] for row in current})
    default_point = max(records, key=lambda r: r["demo_puani"])["nokta_adi"] if kind == "goteborg" else points[0]
    selected_point = st.selectbox("İncelenecek nokta", points, index=points.index(default_point), key=f"detail_{kind}")
    point = next(row for row in current if row["nokta_adi"] == selected_point)
    st.markdown(f"**{selected_point}**　·　{selected_time[:16].replace('T',' ')} UTC　·　{point['risk_seviyesi'].capitalize()} risk")
    left, right = st.columns([1.3, 1])
    with left:
        st.subheader("Harita puanı · " + fmt(point["demo_puani"]))
        st.caption(f"Yağış {fmt(point['yagis_mm_saat'])} mm/saat　·　Orta ≥ {MEDIUM_THRESHOLD}　·　Yüksek ≥ {HIGH_THRESHOLD}")
        factor_rows = [{"Bileşen": label, "Puan": point[key]} for key, label in FACTOR_LABELS.items()]
        st.bar_chart(factor_rows, x="Bileşen", y="Puan", horizontal=True, sort=False, height=252, color="#087c80")
        st.caption(point["aciklama"] + " Puan olasılık veya yüzde değildir.")
    with right:
        if "birikim_deneyi" in analysis.metadata:
            compare(point)
        st.caption(f"Eğim %{fmt(point['egim_yuzde'])} · Rakım {fmt(point['yukseklik_m'])} m · "
                   f"{point['arazi_ortusu']} · {point['toprak_turu']}")
        if kind == "goteborg":
            st.caption("Yağış hat ortalamasıdır. 10 konumun 8’inde toprak bilgisi 400–1.400 m uzaktan alındı.")
    with st.expander("Hesabın sayısal dökümü"):
        st.dataframe(factor_rows + [{"Bileşen": "Son puan (yuvarlanmamış)", "Puan": point["siniflandirma_puani"]}], hide_index=True, width="stretch")
        st.caption("Yağışsız senaryoda negatif düzeltme arazi katkılarını kaldırır. Satırlar yuvarlanmadan toplanır.")

with series:
    st.markdown(f"**{selected_point}** · Noktayı Puanın oluşumu sekmesinden değiştirebilirsiniz.")
    st.subheader("Seçili noktanın zaman içindeki değişimi")
    history = [{"zaman_utc": row["zaman"], "yagis_mm_saat": row["yagis_mm_saat"], "demo_puani": row["demo_puani"], "risk_seviyesi": row["risk_seviyesi"]} for row in records if row["nokta_adi"] == selected_point]
    if len(history) > 1:
        rainfall_chart, score_chart = st.columns(2)
        with rainfall_chart:
            st.caption("Yağış şiddeti (mm/saat)")
            st.line_chart(history, x="zaman_utc", y="yagis_mm_saat", height=240)
        with score_chart:
            st.caption("Demo puanı (olasılık değildir)")
            st.line_chart(history, x="zaman_utc", y="demo_puani", height=240)
    if "birikim_deneyi" in analysis.metadata:
        for record, row in zip(history, (r for r in records if r["nokta_adi"] == selected_point)):
            record["birikim_60dk_mm"] = row["birikim_60dk_mm"]
            record["sinif_v2"] = row["sinif_v2"]
    st.dataframe(history, hide_index=True, width="stretch")
    st.caption("Grafikler dosyadaki zamanları gösterir. İleriye dönük tahmin yapılmaz.")

with download:
    st.subheader("Sonuçları ve kullanılan verileri indir")
    st.caption("İndirmeler tüm noktaları ve zamanları içerir. ZIP paketi, orijinal girdileri, ayrıntılı hesabı, yöntem sürümünü ve yeniden çalıştırılabilir Python çekirdeğini birlikte saklar.")
    output_names = {"goteborg": "risk_cikti_son.csv", "simulation": "risk_cikti_sahte.csv", "uploaded_unverified": "risk_cikti_deneysel.csv"}
    st.download_button("Tüm zamanların risk CSV dosyasını indir", analysis.files["risk_cikti.csv"], file_name=output_names[kind], mime="text/csv")
    st.download_button("Analiz paketini indir (ZIP)", analysis.zip_bytes(), file_name="selsinyal_analiz_deneysel.zip", mime="application/zip")
    with st.expander("Veri kaynağı ve analiz kapsamı"):
        summary = analysis.metadata["ozet"]
        st.write(analysis.metadata["veri_aciklamasi"])
        st.write(f"{summary['nokta_sayisi']} nokta · {summary['zaman_sayisi']} zaman · {summary['kayit_sayisi']} kayıt. Yöntem: {METHOD_VERSION}.")
        st.caption("CSV biçimi, kimlikler, koordinat eşitliği ve zaman kapsamı kontrol edildi. Bu kontroller veri kaynağını veya fiziksel doğruluğu doğrulamaz.")
        st.json({"girdiler": analysis.metadata["girdiler"], "yukseklik_referansi_m": summary["yukseklik_referansi_m"]})
    with st.expander("Demo puanı nasıl hesaplanıyor?"):
        st.write("Yağış en fazla 60, toprak 10, arazi örtüsü 15, düşük eğim 10, tablo içindeki göreli düşük yükseklik 5 puan getirir. Toplam 35 altında düşük, 35 dahil 65 altında orta, 65 ve üzerinde yüksek sınıf üretilir. Yağış sıfırsa demo puanı sıfırdır.")
        st.write("Katsayılar gösterim amaçlıdır. Yağış süresi, önceki yağış, havza ve drenaj modellenmez. Sel sınıfları gözlenmiş taşkınlarla doğrulanmadı.")
