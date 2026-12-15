"""Sadece entegrasyon demosu için açıklanabilir, kalibre edilmemiş kurallar."""

SOIL_POINTS = {"kum": 0, "kumlu_tin": 3, "tin": 6, "kil": 10}
COVER_POINTS = {"orman": 0, "otlak": 4, "tarim": 8, "kentsel": 15}
METHOD_VERSION = "demo-v1.1"
RAIN_CAP = 50
RAIN_WEIGHT = 60
SLOPE_CAP = 20
SLOPE_WEIGHT = 10
HEIGHT_WEIGHT = 5
MEDIUM_THRESHOLD = 35
HIGH_THRESHOLD = 65
FACTOR_LABELS = {
    "yagis_puani": "Yağış",
    "toprak_puani": "Toprak",
    "arazi_puani": "Arazi örtüsü",
    "egim_puani": "Eğim",
    "yukseklik_puani": "Göreli yükseklik",
    "yagissiz_duzeltme": "Yağışsız senaryo düzeltmesi",
}


def method_spec() -> dict:
    """Panel ve dışa aktarım için kullanılan gerçek katsayıların kopyası."""
    return {
        "surum": METHOD_VERSION,
        "durum": "yalnizca_demo_dogrulanmamis",
        "yagis": {"doygunluk_mm_saat": RAIN_CAP, "agirlik": RAIN_WEIGHT},
        "toprak_puanlari": dict(SOIL_POINTS),
        "arazi_puanlari": dict(COVER_POINTS),
        "egim": {"ust_sinir_yuzde": SLOPE_CAP, "agirlik": SLOPE_WEIGHT},
        "goreli_yukseklik": {"agirlik": HEIGHT_WEIGHT, "referans": "girdi_arazi_tablosu_min_max"},
        "esikler": {"orta_dahil": MEDIUM_THRESHOLD, "yuksek_dahil": HIGH_THRESHOLD},
        "yagissiz_kurali": "Yağış sıfırsa ham toplamın tamamı çıkarılır; son puan sıfırdır.",
        "siniflandirma": "Yuvarlanmamış son puan kullanılır; gösterim iki ondalığa yuvarlanır.",
    }


def evaluate(rain: float, terrain: dict, min_height: float, max_height: float) -> dict:
    """Puan ve gerekçeler döndürür. Girdiler integration tarafından doğrulanır."""
    span = max_height - min_height
    factors = {
        "yagis_puani": min(rain / RAIN_CAP, 1) * RAIN_WEIGHT,
        "toprak_puani": SOIL_POINTS[terrain["toprak_turu"]],
        "arazi_puani": COVER_POINTS[terrain["arazi_ortusu"]],
        "egim_puani": max(0, 1 - terrain["egim_yuzde"] / SLOPE_CAP) * SLOPE_WEIGHT,
        "yukseklik_puani": (
            (max_height - terrain["yukseklik_m"]) / span * HEIGHT_WEIGHT if span else 0
        ),
    }
    # Yağışsız gösterim anında arazi puanları tek başına alarm üretmez.
    raw_score = sum(factors.values())
    factors["yagissiz_duzeltme"] = -raw_score if rain == 0 else 0
    score = raw_score + factors["yagissiz_duzeltme"]
    level = "yüksek" if score >= HIGH_THRESHOLD else "orta" if score >= MEDIUM_THRESHOLD else "düşük"
    if rain == 0:
        reason = "Yağış sıfır olduğu için demo kuralı arazi katkılarını sıfırladı. Bu, gerçek dünyada sel olmayacağı anlamına gelmez."
    else:
        interval = f"puan < {MEDIUM_THRESHOLD}" if level == "düşük" else (
            f"{MEDIUM_THRESHOLD} ≤ puan < {HIGH_THRESHOLD}" if level == "orta" else f"puan ≥ {HIGH_THRESHOLD}"
        )
        reason = f"{level.capitalize()} sınıfı: {interval}. Sınıflandırmada yuvarlanmamış puan kullanıldı."
    return {
        "risk_seviyesi": level, "demo_puani": round(score, 2),
        "siniflandirma_puani": score, "ham_puan": raw_score,
        "aciklama": reason, **factors,
    }
