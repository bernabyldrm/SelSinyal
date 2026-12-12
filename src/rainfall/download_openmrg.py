"""OpenMRG (Göteborg, İsveç) 8 günlük açık mikrodalga ve yağmur ölçer alt kümesini indirir.

Kaynak:
- Orijinal veri seti: Andersson et al. (2022), OpenMRG, Zenodo DOI: 10.5281/zenodo.7107689
- OpenSense sıkıştırılmış 8 günlük alt küme:
  https://github.com/OpenSenseAction/opensense_example_data/tree/main/OpenMRG
"""

from __future__ import annotations

import shutil
import urllib.request
from pathlib import Path

BASE_URL = "https://raw.githubusercontent.com/OpenSenseAction/opensense_example_data/main/OpenMRG"
TIMEOUT_SECONDS = 120

FILES = [
    ("openmrg_cml_8d.nc", "openmrg_cml_8d.nc"),
    ("openmrg_municp_gauge_8d.nc", "openmrg_municp_gauge_8d.nc"),
    ("openmrg_smhi_gauge_8d.nc", "openmrg_smhi_gauge_8d.nc"),
]


def _download_atomic(url: str, dest: Path, timeout: int = TIMEOUT_SECONDS) -> None:
    """Dosyayı geçici .part dosyasına indirir ve tamamlanınca atomik olarak hedefe taşır."""
    tmp = dest.with_suffix(dest.suffix + ".part")
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp, tmp.open("wb") as out:
            shutil.copyfileobj(resp, out, length=1024 * 256)
        tmp.replace(dest)
    except Exception:
        if tmp.exists():
            tmp.unlink()
        raise


def download_openmrg(target_dir: Path | None = None, force: bool = False) -> Path:
    repo_root = Path(__file__).resolve().parents[2]
    out_dir = target_dir or (repo_root / "data" / "raw" / "openmrg")
    out_dir.mkdir(parents=True, exist_ok=True)

    for remote_name, local_name in FILES:
        dest = out_dir / local_name
        if dest.exists() and dest.stat().st_size > 0 and not force:
            size_mb = dest.stat().st_size / (1024 * 1024)
            print(f"[MEVCUT] {dest.name} ({size_mb:.2f} MB)")
            continue
        url = f"{BASE_URL}/{remote_name}"
        print(f"[İNDİRİLİYOR] {url} -> {dest}")
        _download_atomic(url, dest)
        size_mb = dest.stat().st_size / (1024 * 1024)
        print(f"[TAMAM] {dest.name} ({size_mb:.2f} MB)")

    return out_dir


if __name__ == "__main__":
    download_openmrg()
