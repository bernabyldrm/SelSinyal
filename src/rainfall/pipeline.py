"""SelSinyal — Hafta 2 Kalibreli Yağış Tahmin Boru Hattı (OpenMRG Göteborg).

Bu betik:
1. OpenMRG (Göteborg, İsveç) 8 günlük mikrodalga bağlantı (CML) NetCDF verisini okur.
2. Göteborg belediye yağmur ölçerlerine en yakın 10 yüksek kaliteli CML bağlantısını seçer.
3. Toplam sinyal zayıflamasını (TL = TSL - RSL) hesaplar, geriye dönük (nedensel) kuru/yağmurlu
   ayrımı, dinamik kuru referans (baseline) ve 28–38 GHz için kalibre edilmiş ıslak anten
   düzeltmesi (wet_antenna_max_db=3.2 dB, wet_antenna_tau_db=3.0 dB) uygular.
4. ITU-R P.838-3 güç yasası ile özgül zayıflamadan yağış şiddetini (mm/saat) hesaplar.
5. docs/technical/VERI_FORMATLARI.md sözleşmesine uygun `data/processed/yagis_cikti_son.csv`
   dosyasını ve 10 istasyon doğrulama grafiğini (`outputs/figures/yagis_dogrulama_karsilastirma.png`)
   üretir.

Not:
- Varsayılan mod `causal=True` (geriye dönük / gerçek zamanlı uyumlu) pencereler kullanır;
  gelecekteki ölçümlerden bilgi sızdırmaz. Çevrimdışı analiz kıyaslaması için `causal=False`
  seçeneği de desteklenir.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import xarray as xr

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.rainfall.itu_p838 import specific_attenuation_to_rain_rate

RAW_DIR = REPO_ROOT / "data" / "raw" / "openmrg"
CML_FILE = RAW_DIR / "openmrg_cml_8d.nc"
GAUGE_FILE = RAW_DIR / "openmrg_municp_gauge_8d.nc"
OUT_CSV = REPO_ROOT / "data" / "processed" / "yagis_cikti_son.csv"
OUT_CSV_KABA = REPO_ROOT / "data" / "processed" / "yagis_cikti_kaba.csv"
OUT_FIG = REPO_ROOT / "outputs" / "figures" / "ornek_baglanti_zayiflama.png"
OUT_VALIDATION_FIG = REPO_ROOT / "outputs" / "figures" / "yagis_dogrulama_karsilastirma.png"

# Göteborg belediye yağmur ölçerlerine en yakın 10 yüksek kaliteli CML bağlantısı
# (cml_id, en yakın yağmur ölçer id, bölge adı)
SELECTED_LINKS: list[tuple[int, str, str]] = [
    (10064, "Jarn", "Järnbrottsmotet"),
    (10099, "Torp", "Torpagatan"),
    (10044, "Bergsj", "Bergsjön"),
    (10227, "Torsl", "Torslanda"),
    (10116, "Chalm", "Chalmers"),
    (10050, "Tole", "Tolered"),
    (10010, "Barl", "Barlastplatsen"),
    (10354, "Drakeg", "Drakegatan"),
    (10014, "Lbom", "Lilla Bommen"),
    (10330, "Askim", "Askim"),
]

# 48 saatlik ana yağış olayı penceresi (kuru + yoğun yağış dönemleri dahil)
WINDOW_START = "2015-07-25T00:00:00"
WINDOW_END = "2015-07-26T23:45:00"


@dataclass
class LinkResult:
    cml_id: int
    station_name: str
    gauge_id: str
    area_name: str
    lat: float
    lon: float
    length_km: float
    freq_ghz: float
    polarization: str
    df_1min: pd.DataFrame
    df_15min: pd.DataFrame


def estimate_sublink_rainfall(
    tsl: pd.Series,
    rsl: pd.Series,
    length_km: float,
    freq_ghz: float,
    polarization: str,
    std_window_min: int = 60,
    std_threshold_db: float = 0.50,
    excess_threshold_db: float = 1.5,
    wet_antenna_max_db: float = 3.2,
    wet_antenna_tau_db: float = 3.0,
    causal: bool = True,
) -> pd.DataFrame:
    """Tek bir alt bağlantı için 1 dakikalık TL, kuru referans, yağmurlu maske ve R (mm/saat) hesaplar.

    Parametreler:
    - `causal=True` (varsayılan): Geriye dönük (gerçek zamanlı uyumlu) pencereler kullanır;
      gelecekteki ölçümlerden bilgi sızdırmaz. Yağmurlu dönemde son bilinen kuru referans ileri taşınır.
    - `causal=False`: Çevrimdışı analiz için merkezli (`center=True`) pencereler ve zaman enterpolasyonu kullanır.
    - Eksik (NaN) dakikalar 0.0'a çevrilmeden NaN olarak korunur; böylece çift yönlü ortalama
      alınırken kopuk bir alt bağlantı diğer alt bağlantının yağış değerini düşürmez.
    """
    valid = (rsl > -90.0) & (tsl > -50.0) & (tsl < 50.0)
    tl_raw = (tsl - rsl).where(valid)

    # 10 saniyelik veriyi 1 dakikalık ortalamaya indirge; nedensel modda yalnızca ileri taşıma (ffill) kullan
    tl_1min = tl_raw.resample("1min").mean()
    if causal:
        tl = tl_1min.ffill(limit=5)
    else:
        tl = tl_1min.interpolate(limit=5)
    tl_missing = tl.isna()

    if causal:
        # Gerçek zamanlı uyumlu (nedensel) kaba kuru referans: son 24 saatin 15. yüzdeliği
        # İlk 59 dakikalık ısınma penceresinde gelecek sızıntısı olmaması için expanding() kullanılır
        coarse_base = tl.rolling(window=24 * 60, min_periods=60, center=False).quantile(0.15)
        coarse_base = coarse_base.ffill().fillna(tl.expanding(min_periods=1).quantile(0.15))

        # Kuru / yağmurlu ayrımı: geriye dönük yuvarlanan standart sapma + taban üstü zayıflama
        rolling_std = tl.rolling(window=std_window_min, min_periods=10, center=False).std()
        excess = tl - coarse_base
        is_wet = ((rolling_std > std_threshold_db) | (excess > excess_threshold_db)).fillna(False)

        # Dinamik kuru referans: yalnızca kuru dakikalardan geriye dönük medyan, yağmurlu dönemde ileri taşıma
        dry_tl = tl.where(~is_wet)
        baseline = dry_tl.rolling(window=12 * 60, min_periods=15, center=False).median().ffill()
        baseline = baseline.fillna(coarse_base)
    else:
        # Çevrimdışı kaba kuru referans: 24 saatlik merkezli 15. yüzdelik
        coarse_base = tl.rolling(window=24 * 60, min_periods=60, center=True).quantile(0.15)
        coarse_base = coarse_base.bfill().ffill()

        rolling_std = tl.rolling(window=std_window_min, min_periods=10, center=True).std()
        excess = tl - coarse_base
        is_wet = ((rolling_std > std_threshold_db) | (excess > excess_threshold_db)).fillna(False)

        dry_tl = tl.where(~is_wet)
        baseline = dry_tl.rolling(window=12 * 60, min_periods=15, center=True).median()
        baseline = baseline.interpolate(method="time").bfill().ffill()
        baseline = baseline.fillna(coarse_base)

    # Toplam yağmur kaynaklı zayıflama ve 28–38 GHz kalibreli ıslak anten düzeltmesi (NaN korunur)
    raw_atten = (tl - baseline).clip(lower=0.0)
    wet_antenna = wet_antenna_max_db * (1.0 - np.exp(-raw_atten / wet_antenna_tau_db))
    rain_atten = (raw_atten - wet_antenna).clip(lower=0.0)
    rain_atten = rain_atten.where(is_wet, 0.0).mask(tl_missing)

    # Özgül zayıflama (dB/km) -> Yağış şiddeti (mm/saat)
    gamma = rain_atten / length_km
    rain_rate = specific_attenuation_to_rain_rate(gamma.to_numpy(), freq_ghz, polarization)

    return pd.DataFrame(
        {
            "tl_db": tl,
            "baseline_db": baseline,
            "is_wet": is_wet.astype(bool),
            "rain_atten_db": rain_atten,
            "rain_mm_h": np.asarray(rain_rate, dtype=float),
        },
        index=tl.index,
    )


def process_link(
    ds: xr.Dataset,
    cml_id: int,
    gauge_id: str,
    area_name: str,
    *,
    causal: bool = True,
    std_threshold_db: float = 0.50,
    excess_threshold_db: float = 1.5,
    wet_antenna_max_db: float = 3.2,
    wet_antenna_tau_db: float = 3.0,
) -> LinkResult:
    """Çift yönlü (sublink_1 & sublink_2) CML bağlantısını işler ve geçerli alt bağlantıların ortalamasını alır."""
    link = ds.sel(cml_id=cml_id)
    mid_lat = float(0.5 * (link["site_0_lat"].item() + link["site_1_lat"].item()))
    mid_lon = float(0.5 * (link["site_0_lon"].item() + link["site_1_lon"].item()))
    length_km = float(link["length"].item()) / 1000.0

    time_index = pd.to_datetime(ds["time"].values)
    sub_dfs: list[pd.DataFrame] = []
    freqs: list[float] = []
    pols: list[str] = []

    for sub_id in ds["sublink_id"].values:
        sub = link.sel(sublink_id=sub_id)
        freq_ghz = float(sub["frequency"].item()) / 1000.0
        pol = str(sub["polarization"].item()).upper()
        freqs.append(freq_ghz)
        pols.append(pol)

        tsl = pd.Series(sub["tsl"].values, index=time_index)
        rsl = pd.Series(sub["rsl"].values, index=time_index)
        sub_dfs.append(
            estimate_sublink_rainfall(
                tsl,
                rsl,
                length_km,
                freq_ghz,
                pol,
                std_threshold_db=std_threshold_db,
                excess_threshold_db=excess_threshold_db,
                wet_antenna_max_db=wet_antenna_max_db,
                wet_antenna_tau_db=wet_antenna_tau_db,
                causal=causal,
            )
        )

    # İki alt bağlantının yağış şiddeti ortalaması; tümü NaN ise 0.0'a düşmeden önce korunur
    stacked = np.vstack([d["rain_mm_h"].to_numpy() for d in sub_dfs])
    all_nan = np.all(np.isnan(stacked), axis=0)
    mean_rain = np.where(all_nan, np.nan, np.nanmean(np.where(all_nan, 0.0, stacked), axis=0))

    df_1min = sub_dfs[0].copy()
    df_1min["rain_mm_h"] = pd.Series(mean_rain, index=df_1min.index).clip(lower=0.0)
    df_1min["is_wet"] = np.logical_or.reduce([d["is_wet"].to_numpy() for d in sub_dfs])

    # 15 dakikalık ortalama yağış (mm/saat) — 48 saatlik pencere
    df_15min = df_1min[["rain_mm_h"]].resample("15min").mean().loc[WINDOW_START:WINDOW_END]
    df_15min["rain_mm_h"] = df_15min["rain_mm_h"].fillna(0.0).clip(lower=0.0)

    return LinkResult(
        cml_id=cml_id,
        station_name=f"CML_{cml_id}",
        gauge_id=gauge_id,
        area_name=area_name,
        lat=mid_lat,
        lon=mid_lon,
        length_km=length_km,
        freq_ghz=freqs[0],
        polarization=pols[0],
        df_1min=df_1min,
        df_15min=df_15min,
    )


def plot_sample_link(res: LinkResult, gauge_ds: xr.Dataset, out_path: Path) -> None:
    """Örnek bir bağlantı için sinyal zayıflaması + kuru/yağmurlu ayrımı + yağış grafiği çizer."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plot_start = "2015-07-25T06:00:00"
    plot_end = "2015-07-26T18:00:00"

    sub = res.df_1min.loc[plot_start:plot_end]

    # Önce tam 15 dakikalık kutularda topla/ortala, sonra pencereye dilimle (son kutu kesilmesin)
    cml_15min = res.df_1min["rain_mm_h"].resample("15min").mean().loc[plot_start:plot_end]
    g_raw = gauge_ds.sel(id=res.gauge_id)["rainfall_amount"]
    g_series = pd.Series(g_raw.values, index=pd.to_datetime(gauge_ds["time"].values))
    g_15min = (g_series.resample("15min").sum(min_count=1) * 4.0).loc[plot_start:plot_end]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 6.8), sharex=True, gridspec_kw={"height_ratios": [1.1, 1.0]})

    # Üst panel: Sinyal zayıflaması ve kuru referans
    ax1.plot(sub.index, sub["tl_db"], color="#1f77b4", lw=1.0, label="Toplam Zayıflama TL = TSL − RSL (dB)")
    ax1.plot(sub.index, sub["baseline_db"], color="#ff7f0e", lw=1.4, ls="--", label="Kuru Referans Çizgisi (dB)")

    wet = sub["is_wet"].to_numpy()
    ax1.fill_between(
        sub.index,
        sub["tl_db"].min() - 0.5,
        sub["tl_db"].max() + 0.5,
        where=wet,
        color="#aec7e8",
        alpha=0.35,
        label="Yağmurlu Dönem (Otomatik Ayrım)",
    )
    ax1.set_ylabel("Zayıflama (dB)")
    ax1.set_title(
        f"SelSinyal — Örnek Mikrodalga Bağlantısı Sinyal Zayıflaması ve Kaba Yağış Tahmini\n"
        f"{res.station_name} ({res.area_name}, Göteborg | L={res.length_km:.2f} km, f={res.freq_ghz:.1f} GHz, {res.polarization})"
    )
    ax1.legend(loc="upper right", fontsize=8.5, framealpha=0.9)
    ax1.grid(True, alpha=0.3)

    # Alt panel: Kaba yağış tahmini vs en yakın yağmur ölçer
    ax2.plot(cml_15min.index, cml_15min.values, color="#2ca02c", lw=1.6, label="CML Kaba Yağış Tahmini (15 dk ort.)")
    ax2.plot(
        g_15min.index,
        g_15min.values,
        color="#d62728",
        lw=1.3,
        ls="--",
        alpha=0.9,
        label=f"En Yakın Yağmur Ölçer: {res.gauge_id} ({res.area_name})",
    )
    ax2.set_ylabel("Yağış Şiddeti (mm/saat)")
    ax2.set_xlabel("Zaman (UTC, 2015)")
    ax2.legend(loc="upper right", fontsize=8.5, framealpha=0.9)
    ax2.grid(True, alpha=0.3)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m\n%H:%M"))

    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_validation_comparison(
    v2_results: list[LinkResult],
    v1_results: list[LinkResult],
    gauge_ds: xr.Dataset,
    out_path: Path,
) -> None:
    """10 Göteborg istasyonu için v1 (kaba) vs v2 (kalibreli nedensel) doğrulama grafiği çizer."""
    out_path.parent.mkdir(parents=True, exist_ok=True)

    labels: list[str] = []
    v1_ratios: list[float] = []
    v2_ratios: list[float] = []
    all_cml_v2: list[np.ndarray] = []
    all_gauge: list[np.ndarray] = []

    for r2, r1 in zip(v2_results, v1_results):
        g_raw = gauge_ds.sel(id=r2.gauge_id)["rainfall_amount"]
        g_series = pd.Series(g_raw.values, index=pd.to_datetime(gauge_ds["time"].values))
        g_15 = (g_series.resample("15min").sum(min_count=1) * 4.0).loc[WINDOW_START:WINDOW_END]

        a1 = pd.concat([r1.df_15min["rain_mm_h"].rename("cml"), g_15.rename("gauge")], axis=1).dropna()
        a2 = pd.concat([r2.df_15min["rain_mm_h"].rename("cml"), g_15.rename("gauge")], axis=1).dropna()

        g_tot = float(a2["gauge"].sum() * 0.25)
        v1_ratios.append(float(a1["cml"].sum() * 0.25) / g_tot if g_tot > 0 else np.nan)
        v2_ratios.append(float(a2["cml"].sum() * 0.25) / g_tot if g_tot > 0 else np.nan)
        labels.append(f"{r2.station_name} ({r2.length_km:.1f} km)")
        all_cml_v2.append(a2["cml"].to_numpy())
        all_gauge.append(a2["gauge"].to_numpy())

    x_all = np.concatenate(all_gauge)
    y_all = np.concatenate(all_cml_v2)
    pooled_r = float(np.corrcoef(x_all, y_all)[0, 1])
    pooled_mae = float(np.mean(np.abs(y_all - x_all)))

    fig = plt.figure(figsize=(13, 8.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.05, 1.0], hspace=0.38, wspace=0.25)

    # Panel 1 (Sol Üst): 10 istasyonda v1 vs v2 toplam yağış oranı (CML / Ölçer)
    ax1 = fig.add_subplot(gs[0, 0])
    x = np.arange(len(labels))
    w = 0.38
    ax1.bar(x - w / 2, v1_ratios, width=w, color="#ff9896", edgecolor="#d62728", label="v1 Kaba (WA=1.5 dB, merkezli)")
    ax1.bar(x + w / 2, v2_ratios, width=w, color="#2ca02c", alpha=0.85, label="v2 Son (WA=3.2 dB, nedensel)")
    ax1.axhline(1.0, color="#333333", ls="--", lw=1.2, label="İdeal Oran (1.0x)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=7.2, rotation=38, ha="right")
    ax1.set_ylim(0, max(v1_ratios) * 1.18)
    ax1.set_ylabel("Toplam Yağış Oranı (CML / Ölçer)")
    ax1.set_title("A) Kısa Link Kalibrasyonu: Toplam Yağış Oranı (48 saat)")
    ax1.legend(loc="upper right", fontsize=8)
    ax1.grid(True, axis="y", alpha=0.3)

    # Panel 2 (Sağ Üst): 10 istasyon birleşik 15 dk saçılım grafiği (v2 vs Ölçer)
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.scatter(x_all, y_all, s=14, alpha=0.45, color="#1f77b4", edgecolors="none")
    lim = max(float(np.max(x_all)), float(np.max(y_all))) * 1.05
    ax2.plot([0, lim], [0, lim], color="#d62728", ls="--", lw=1.2, label="y = x (İdeal)")
    ax2.set_xlim(0, lim)
    ax2.set_ylim(0, lim)
    ax2.set_xlabel("Belediye Yağmur Ölçeri (mm/saat, 15 dk)")
    ax2.set_ylabel("CML v2 Nedensel Tahmin (mm/saat, 15 dk)")
    ax2.set_title("B) 10 İstasyon Birleşik Doğrulama (N=1920, 15 dk)")
    ax2.text(
        0.04,
        0.92,
        f"Birleşik r = {pooled_r:.2f}\nBirleşik MAE = {pooled_mae:.2f} mm/saat",
        transform=ax2.transAxes,
        va="top",
        fontsize=9,
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "white", "edgecolor": "#cccccc", "alpha": 0.9},
    )
    ax2.legend(loc="lower right", fontsize=8)
    ax2.grid(True, alpha=0.3)

    # Panel 3 (Alt tam genişlik): Örnek kısa link (CML_10099, L=0.42 km) v1 vs v2 vs Ölçer zaman serisi
    ax3 = fig.add_subplot(gs[1, :])
    idx_short = next(i for i, r in enumerate(v2_results) if r.cml_id == 10099)
    r2_short = v2_results[idx_short]
    r1_short = v1_results[idx_short]
    plot_start = "2015-07-25T10:00:00"
    plot_end = "2015-07-26T16:00:00"

    g_raw = gauge_ds.sel(id=r2_short.gauge_id)["rainfall_amount"]
    g_series = pd.Series(g_raw.values, index=pd.to_datetime(gauge_ds["time"].values))
    g_15 = (g_series.resample("15min").sum(min_count=1) * 4.0).loc[plot_start:plot_end]
    s1 = r1_short.df_15min["rain_mm_h"].loc[plot_start:plot_end]
    s2 = r2_short.df_15min["rain_mm_h"].loc[plot_start:plot_end]

    ax3.plot(
        s1.index,
        s1.values,
        color="#ff7f0e",
        lw=1.2,
        ls=":",
        alpha=0.85,
        label=f"v1 Kaba (merkezli, {v1_ratios[idx_short]:.2f}x)",
    )
    ax3.plot(
        s2.index,
        s2.values,
        color="#2ca02c",
        lw=1.7,
        label=f"v2 Son (nedensel, {v2_ratios[idx_short]:.2f}x)",
    )
    ax3.plot(g_15.index, g_15.values, color="#d62728", lw=1.4, ls="--", label="Ölçer: Torp (Torpagatan)")
    ax3.set_ylabel("Yağış Şiddeti (mm/saat)")
    ax3.set_xlabel("Zaman (UTC, 2015)")
    ax3.set_title(
        f"C) Kısa Bağlantı Düzeltme Etkisi — {r2_short.station_name} "
        f"({r2_short.area_name} | L={r2_short.length_km:.2f} km, f={r2_short.freq_ghz:.1f} GHz)"
    )
    ax3.legend(loc="upper right", fontsize=8.5)
    ax3.grid(True, alpha=0.3)
    ax3.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m %H:%M"))

    fig.suptitle(
        "SelSinyal — Hafta 2 Yağış Modülü Doğrulama ve Kısa Bağlantı Kalibrasyonu (OpenMRG Göteborg)",
        fontsize=12,
        fontweight="bold",
        y=0.98,
    )
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def run_pipeline() -> None:
    for required_file in (CML_FILE, GAUGE_FILE):
        if not required_file.exists():
            raise FileNotFoundError(
                f"Ham veri bulunamadı: {required_file}. Önce `python src/rainfall/download_openmrg.py` çalıştırın."
            )

    ds = xr.open_dataset(CML_FILE)
    gauge_ds = xr.open_dataset(GAUGE_FILE)

    results_v2: list[LinkResult] = []
    results_v1: list[LinkResult] = []
    rows: list[pd.DataFrame] = []

    print("=== SelSinyal Yağış Modülü (Hafta 2 — Kalibreli Nedensel Sürüm) ===")
    print(f"Veri: OpenMRG (Göteborg, İsveç) | Çıktı penceresi: {WINDOW_START}Z .. {WINDOW_END}Z")
    print("Parametreler: causal=True, wet_antenna_max_db=3.2 dB, wet_antenna_tau_db=3.0 dB, std_thr=0.50 dB, exc_thr=1.5 dB\n")

    corrs: list[float] = []
    maes: list[float] = []
    rmses: list[float] = []
    cml_tots: list[float] = []
    gauge_tots: list[float] = []

    for cml_id, gauge_id, area_name in SELECTED_LINKS:
        res = process_link(ds, cml_id, gauge_id, area_name, causal=True)
        results_v2.append(res)

        # Kıyaslama grafiği için Hafta 1 (v1) kaba parametreleriyle de hesapla
        res_v1 = process_link(
            ds,
            cml_id,
            gauge_id,
            area_name,
            causal=False,
            std_threshold_db=0.45,
            excess_threshold_db=1.2,
            wet_antenna_max_db=1.5,
            wet_antenna_tau_db=2.0,
        )
        results_v1.append(res_v1)

        # Doğrulama: 15 dakikalık yağmur ölçer ile korelasyon, MAE, RMSE ve toplam yağış oranı
        g_raw = gauge_ds.sel(id=gauge_id)["rainfall_amount"]
        g_series = pd.Series(g_raw.values, index=pd.to_datetime(gauge_ds["time"].values))
        g_15 = (g_series.resample("15min").sum(min_count=1) * 4.0).loc[WINDOW_START:WINDOW_END]
        aligned = pd.concat([res.df_15min["rain_mm_h"].rename("cml"), g_15.rename("gauge")], axis=1).dropna()
        r_val = float(aligned["cml"].corr(aligned["gauge"]))
        mae_val = float((aligned["cml"] - aligned["gauge"]).abs().mean())
        rmse_val = float(np.sqrt(((aligned["cml"] - aligned["gauge"]) ** 2).mean()))
        cml_tot = float(aligned["cml"].sum() * 0.25)
        g_tot = float(aligned["gauge"].sum() * 0.25)
        ratio = cml_tot / g_tot if g_tot > 0 else float("nan")

        corrs.append(r_val)
        maes.append(mae_val)
        rmses.append(rmse_val)
        cml_tots.append(cml_tot)
        gauge_tots.append(g_tot)

        print(
            f"{res.station_name} | {area_name:16s} | L={res.length_km:.2f} km | "
            f"CML={cml_tot:5.1f} mm vs G={g_tot:4.1f} mm ({ratio:.2f}x) | "
            f"r={r_val:.2f}, MAE={mae_val:.2f}, RMSE={rmse_val:.2f}"
        )

        frame = pd.DataFrame(
            {
                "istasyon_adi": res.station_name,
                "enlem": round(res.lat, 5),
                "boylam": round(res.lon, 5),
                "zaman": res.df_15min.index.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "yagis_mm_saat": res.df_15min["rain_mm_h"].round(2).to_numpy(),
            }
        )
        rows.append(frame)

    out_df = pd.concat(rows, ignore_index=True)
    out_df = out_df.sort_values(["istasyon_adi", "zaman"]).reset_index(drop=True)

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(OUT_CSV, index=False, encoding="utf-8")

    # 10 istasyon doğrulama ve v1 vs v2 karşılaştırma grafiği
    plot_validation_comparison(results_v2, results_v1, gauge_ds, OUT_VALIDATION_FIG)

    tot_ratio = sum(cml_tots) / sum(gauge_tots)
    print("\n--- Özet (Hafta 2 Son Sürüm) ---")
    print(f"CSV kaydedildi   : {OUT_CSV} ({len(out_df)} satır, {out_df['istasyon_adi'].nunique()} istasyon)")
    print(f"Kuru / Yağmurlu  : {(out_df['yagis_mm_saat'] == 0).sum()} kuru / {(out_df['yagis_mm_saat'] > 0).sum()} yağmurlu")
    print(f"Ortalama r / MAE : r={np.mean(corrs):.3f}, MAE={np.mean(maes):.3f} mm/saat, RMSE={np.mean(rmses):.3f} mm/saat")
    print(f"Toplam Yağış Oran: {tot_ratio:.2f}x (CML={sum(cml_tots):.1f} mm vs Ölçer={sum(gauge_tots):.1f} mm)")
    print(f"Grafik kaydedildi: {OUT_VALIDATION_FIG}")
    print(
        f"Pilot bölge bbox : Enlem [{out_df['enlem'].min():.5f}, {out_df['enlem'].max():.5f}], "
        f"Boylam [{out_df['boylam'].min():.5f}, {out_df['boylam'].max():.5f}] (Göteborg, İsveç)"
    )

    ds.close()
    gauge_ds.close()


if __name__ == "__main__":
    run_pipeline()
