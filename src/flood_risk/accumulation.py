"""Göteborg için bir saatlik birikim deneyi. Ana sınıf ve uyarılar değişmez."""

from collections import deque
from datetime import datetime, timedelta
from math import fsum

from src.flood_risk.model import HIGH_THRESHOLD, MEDIUM_THRESHOLD, RAIN_CAP

STEP = timedelta(minutes=15)
STEPS = 4
# Mevcut demo ölçeğinde bir çeyrek saatte alınabilecek referans derinlik.
INTERVAL_HOURS = STEP.total_seconds() / 3600
REFERENCE_MM = RAIN_CAP * INTERVAL_HOURS
FIELDS = ["birikim_60dk_mm", "arazi_carpani_v2", "puan_v2", "sinif_v2"]


def add_comparison(records: list[dict]) -> None:
    """Zamana göre sıralı, doğrulanmış 15 dk ortalamalarından geriye dönük hesap."""
    windows = {}
    for row in records:
        window = windows.setdefault(row["nokta_adi"], deque(maxlen=STEPS))
        start = datetime.fromisoformat(row["zaman"].replace("Z", "+00:00"))
        if window and start - window[-1][0] != STEP:
            window.clear()
        window.append((start, row["yagis_mm_saat"]))
        if len(window) < STEPS:
            row.update(dict.fromkeys(FIELDS))
            continue
        depth = fsum(rate * INTERVAL_HOURS for _, rate in window)
        factor = min(1.0, depth / REFERENCE_MM)
        terrain = sum(row[k] for k in ("toprak_puani", "arazi_puani", "egim_puani", "yukseklik_puani"))
        score = row["yagis_puani"] + terrain * factor
        level = "yüksek" if score >= HIGH_THRESHOLD else "orta" if score >= MEDIUM_THRESHOLD else "düşük"
        row.update(birikim_60dk_mm=round(depth, 4), arazi_carpani_v2=factor,
                   puan_v2=score, sinif_v2=level)
