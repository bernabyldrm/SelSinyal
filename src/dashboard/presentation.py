"""Paneldeki statik başlıklar ve seçili kaydın kısa özeti."""

import streamlit as st


def title():
    st.html("""
    <style>
    .block-container { padding: 3.7rem 3.5vw 3rem; max-width: 1450px; }
    [data-testid=stMetric] {padding: .55rem 1rem; border:1px solid #849cad44;
      border-radius:12px; background:#83a3bf0a; font-variant-numeric:tabular-nums}
    [data-testid=stMetricValue] {font-weight:650; font-size:1.65rem}
    [data-testid=stHeading] h3 {font-size:1.15rem; padding-top:.25rem}
    .ss-brand {display:flex;align-items:center;gap:13px;border-bottom:1px solid #7894ab55;
      padding-bottom:14px;margin-bottom:3px}
    .ss-brand strong {font-size:27px;letter-spacing:-1px;line-height:1}
    .ss-brand small {margin-left:auto;font-weight:600;letter-spacing:1.5px;font-size:11px}
    .ss-sign {background:#087c80;color:white;border-radius:11px;padding:7px 10px;
      font: bold 20px monospace}
    .ss-line {padding:8px 0; border-bottom:1px solid #7894ab33; font-size:15px;
      display:flex; justify-content:space-between; gap:10px; flex-wrap:wrap}
    .ss-line b {font-variant-numeric:tabular-nums}
    @media (max-width:650px){.ss-brand small {display:none}}
    </style>
    <div class="ss-brand"><span class="ss-sign">≋</span><strong>SelSinyal</strong>
    <small>YAĞIŞ VE SEL RİSKİ &nbsp; / &nbsp; ARAŞTIRMA PANELİ</small></div>
    """)


def fmt(number, digits=2):
    return f"{number:.{digits}f}".replace(".", ",")


def readings(pairs):
    from html import escape
    st.html("".join(f'<div class="ss-line"><span>{escape(key)}</span><b>{escape(value)}</b></div>'
                    for key, value in pairs))


def compare(point):
    st.subheader("Son bir saat · deney v2")
    if point["birikim_60dk_mm"] is None:
        st.info("Birikim için aynı noktada dört ardışık 15 dakika gerekli. Eksik geçmişte puan hesaplanmaz.")
        return
    readings([
        ("Yağış birikimi", fmt(point["birikim_60dk_mm"], 4) + " mm"),
        ("Arazi çarpanı", fmt(point["arazi_carpani_v2"], 4)),
        ("Deney puanı", fmt(point["puan_v2"]) + " · " + point["sinif_v2"]),
    ])
    st.caption("Dört aralığın toplamı arttıkça arazi katkısı artar. 12,5 mm’de tam katkıya ulaşır. "
               "Bu varsayım saha verisiyle sınanmadı. Harita ve uyarı v1.1 kullanır.")
