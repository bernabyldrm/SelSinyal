"""ITU-R P.838-3 yağmur özgül zayıflama modeli (k-R güç yasası).

Bağıntı:
    gamma_R = k * R^alpha   (dB/km)
    R = (gamma_R / k)^(1 / alpha)   (mm/saat)

Referans:
    Recommendation ITU-R P.838-3 (03/2005),
    "Specific attenuation model for rain for use in prediction methods",
    1 GHz – 1000 GHz aralığı, Yatay (H) ve Dikey (V) polarizasyon.
"""

from __future__ import annotations

import numpy as np

# Table 1: k_H katsayıları
_A_KH = np.array([-5.33980, -0.35351, -0.23789, -0.94158], dtype=float)
_B_KH = np.array([-0.10008, 1.26970, 0.86036, 0.64552], dtype=float)
_C_KH = np.array([1.13098, 0.45400, 0.15354, 0.16817], dtype=float)
_M_KH = -0.18961
_C_KH_CONST = 0.71147

# Table 2: k_V katsayıları
_A_KV = np.array([-3.80595, -3.44965, -0.39902, 0.50167], dtype=float)
_B_KV = np.array([0.56934, -0.22911, 0.73042, 1.07319], dtype=float)
_C_KV = np.array([0.81061, 0.51059, 0.11899, 0.27195], dtype=float)
_M_KV = -0.16398
_C_KV_CONST = 0.63297

# Table 3: alpha_H katsayıları
_A_AH = np.array([-0.14318, 0.29591, 0.32177, -5.37610, 16.1721], dtype=float)
_B_AH = np.array([1.82442, 0.77564, 0.63773, -0.96230, -3.29980], dtype=float)
_C_AH = np.array([-0.55187, 0.19822, 0.13164, 1.47828, 3.43990], dtype=float)
_M_AH = 0.67849
_C_AH_CONST = -1.95537

# Table 4: alpha_V katsayıları
_A_AV = np.array([-0.07771, 0.56727, -0.20238, -48.2991, 48.5833], dtype=float)
_B_AV = np.array([2.33840, 0.95545, 1.14520, 0.791669, 0.791459], dtype=float)
_C_AV = np.array([-0.76284, 0.54039, 0.26809, 0.116226, 0.116479], dtype=float)
_M_AV = -0.053739
_C_AV_CONST = 0.83433


def k_alpha_coefficients(freq_ghz: float, polarization: str = "V") -> tuple[float, float]:
    """Verilen frekans (GHz) ve polarizasyon ('H' veya 'V') için ITU-R P.838-3 (k, alpha) döndürür."""
    if not (1.0 <= freq_ghz <= 1000.0):
        raise ValueError(f"Frekans 1–1000 GHz aralığında olmalıdır, gelen: {freq_ghz}")

    log_f = np.log10(float(freq_ghz))
    pol = str(polarization).strip().upper()

    if pol in {"H", "HORIZONTAL"}:
        log10_k = float(np.sum(_A_KH * np.exp(-(((log_f - _B_KH) / _C_KH) ** 2))) + _M_KH * log_f + _C_KH_CONST)
        alpha = float(np.sum(_A_AH * np.exp(-(((log_f - _B_AH) / _C_AH) ** 2))) + _M_AH * log_f + _C_AH_CONST)
    elif pol in {"V", "VERTICAL"}:
        log10_k = float(np.sum(_A_KV * np.exp(-(((log_f - _B_KV) / _C_KV) ** 2))) + _M_KV * log_f + _C_KV_CONST)
        alpha = float(np.sum(_A_AV * np.exp(-(((log_f - _B_AV) / _C_AV) ** 2))) + _M_AV * log_f + _C_AV_CONST)
    else:
        raise ValueError(f"Desteklenmeyen polarizasyon: {polarization!r} ('H' veya 'V' beklenir)")

    return float(10.0**log10_k), alpha


def specific_attenuation_to_rain_rate(
    gamma_db_per_km: np.ndarray | float,
    freq_ghz: float,
    polarization: str = "V",
) -> np.ndarray | float:
    """Özgül yağmur zayıflamasını (dB/km) yağış şiddetine (mm/saat) çevirir; NaN değerleri korur."""
    k, alpha = k_alpha_coefficients(freq_ghz, polarization)
    gamma = np.asarray(gamma_db_per_km, dtype=float)
    is_nan = np.isnan(gamma)
    safe_pos = np.where(is_nan, 0.0, np.maximum(gamma, 0.0))
    rain_rate = np.where(is_nan, np.nan, np.where(safe_pos > 0.0, (safe_pos / k) ** (1.0 / alpha), 0.0))
    if np.ndim(gamma_db_per_km) == 0:
        return float(rain_rate)
    return rain_rate
