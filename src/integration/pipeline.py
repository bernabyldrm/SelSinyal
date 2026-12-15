"""Bağımlılıksız CSV doğrulama, kimlikle eşleştirme ve risk çıktısı."""

import argparse
import csv
import io
import math
import re
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

from src.flood_risk.model import COVER_POINTS, SOIL_POINTS, evaluate

ROOT = Path(__file__).resolve().parents[2]
RAIN_COLUMNS = ["istasyon_adi", "enlem", "boylam", "zaman", "yagis_mm_saat"]
LAND_COLUMNS = ["nokta_adi", "enlem", "boylam", "yukseklik_m", "egim_yuzde", "toprak_turu", "arazi_ortusu"]
RISK_COLUMNS = ["nokta_adi", "zaman", "yagis_mm_saat", "risk_seviyesi"]
PILOT_RAIN = ROOT / "data/processed/yagis_cikti_son.csv"
PILOT_LAND = ROOT / "data/processed/arazi_tablosu_son.csv"
PILOT_IDS = {"CML_10010", "CML_10014", "CML_10044", "CML_10050", "CML_10064",
             "CML_10099", "CML_10116", "CML_10227", "CML_10330", "CML_10354"}
SOILS = {"kil", "killi_tin", "tin", "siltli_tin", "kumlu_tin", "kum"}
COVERS = {"kentsel", "orman", "tarim", "otlak", "su", "ciplak_arazi"}


class DataError(ValueError):
    """Kullanıcıya gösterilebilir veri doğrulama hatası."""


def read_csv(text: str, kind: str) -> list[dict]:
    columns = RAIN_COLUMNS if kind == "rain" else LAND_COLUMNS
    reader = csv.DictReader(io.StringIO(text.lstrip("\ufeff")))
    if not reader.fieldnames or len(reader.fieldnames) != len(columns) or set(reader.fieldnames) != set(columns):
        raise DataError(f"Beklenen sütunlar: {', '.join(columns)}")
    records, seen = [], set()
    for line, raw in enumerate(reader, start=2):
        if None in raw or any(value is None or not value.strip() for value in raw.values()):
            raise DataError(f"Satır {line}: boş alan veya hatalı sütun sayısı.")
        row = {key: value.strip() for key, value in raw.items()}
        identifier = row["istasyon_adi" if kind == "rain" else "nokta_adi"]
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", identifier):
            raise DataError(f"Satır {line}: kimlik yalnızca harf, rakam, alt çizgi ve tire içermeli.")
        numeric = ["enlem", "boylam", "yagis_mm_saat"] if kind == "rain" else ["enlem", "boylam", "yukseklik_m", "egim_yuzde"]
        for key in numeric:
            try:
                value = float(row[key])
            except ValueError as exc:
                raise DataError(f"Satır {line}: {key} sayı olmalı; ondalık ayırıcı noktadır.") from exc
            if not math.isfinite(value):
                raise DataError(f"Satır {line}: {key} sonlu bir sayı olmalı.")
            row[key] = value
        if not -90 <= row["enlem"] <= 90 or not -180 <= row["boylam"] <= 180:
            raise DataError(f"Satır {line}: koordinat WGS 84 aralığı dışında.")
        if kind == "rain":
            if row["yagis_mm_saat"] < 0:
                raise DataError(f"Satır {line}: yağış negatif olamaz.")
            try:
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", row["zaman"]):
                    raise ValueError()
                datetime.strptime(row["zaman"], "%Y-%m-%dT%H:%M:%SZ")
            except ValueError as exc:
                raise DataError(f"Satır {line}: zaman UTC YYYY-MM-DDTHH:MM:SSZ biçiminde olmalı.") from exc
            key = (identifier, row["zaman"])
        else:
            if row["egim_yuzde"] < 0:
                raise DataError(f"Satır {line}: eğim negatif olamaz.")
            for field, allowed in [("toprak_turu", SOILS), ("arazi_ortusu", COVERS)]:
                if row[field] not in allowed:
                    raise DataError(f"Satır {line}: {field} için kabul edilen değerler: {', '.join(allowed)}")
            key = identifier
        if key in seen:
            raise DataError(f"Satır {line}: tekrarlanan kayıt: {key}")
        seen.add(key)
        records.append(row)
    if not records:
        raise DataError("CSV en az bir veri satırı içermeli.")
    return records


def check_pilot(ids: set[str], times: set[str]) -> None:
    """Tüm bağlantılarda aynı anda kaybolan aralıkları da yakala."""
    if ids != PILOT_IDS:
        raise DataError("Göteborg pilotunda beklenen 10 CML kimliği bulunmalı.")
    start = datetime(2015, 7, 25)
    expected = {(start + timedelta(minutes=15 * i)).strftime("%Y-%m-%dT%H:%M:%SZ")
                for i in range(192)}
    if times != expected:
        first = min(times ^ expected)
        raise DataError(f"Göteborg zaman çizelgesi uyuşmuyor. İlk eksik veya fazladan aralık {first}.")


def run_pipeline(rain_text: str, land_text: str, *, goteborg: bool = False) -> list[dict]:
    rain = read_csv(rain_text, "rain")
    land = read_csv(land_text, "land")
    by_id = {row["nokta_adi"]: row for row in land}
    rain_ids = {row["istasyon_adi"] for row in rain}
    if rain_ids != set(by_id):
        raise DataError(
            "Kimlikler eşleşmiyor. Arazi kaydı olmayan: "
            f"{', '.join(sorted(rain_ids - set(by_id))) or '-'}; "
            f"yağış kaydı olmayan: {', '.join(sorted(set(by_id) - rain_ids)) or '-'}"
        )
    # Okuyucu (kimlik, zaman) tekrarlarını reddettiği için her kimlik bir kez sayılır.
    counts = Counter(row["zaman"] for row in rain)
    if goteborg:
        check_pilot(rain_ids, set(counts))
    for time, count in counts.items():
        if count != len(by_id):
            raise DataError(f"{time}: bazı noktaların ölçümü eksik; tüm noktalar aynı zamanlarda bulunmalı.")
    for row in land:
        for key, weights in (("toprak_turu", SOIL_POINTS), ("arazi_ortusu", COVER_POINTS)):
            if row[key] not in weights:
                raise DataError(f"{row['nokta_adi']} için {row[key]} geçerli bir sınıf ancak demo puanı tanımlı değil.")
    heights = [row["yukseklik_m"] for row in land]
    low, high = min(heights), max(heights)
    result = []
    for measurement in sorted(rain, key=lambda row: (row["zaman"], row["istasyon_adi"])):
        terrain = by_id[measurement["istasyon_adi"]]
        if any(measurement[key] != terrain[key] for key in ("enlem", "boylam")):
            raise DataError(f"{terrain['nokta_adi']} için yağış ve arazi koordinatları eşleşmiyor.")
        result.append({
            **terrain,
            "zaman": measurement["zaman"],
            "yagis_mm_saat": measurement["yagis_mm_saat"],
            **evaluate(measurement["yagis_mm_saat"], terrain, low, high),
        })
    return result


def risk_csv(records: list[dict]) -> str:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=RISK_COLUMNS, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(records)
    return stream.getvalue()


def main() -> None:
    parser = argparse.ArgumentParser(description="SelSinyal deneysel risk demosu; doğrulanmış tahmin değildir.")
    parser.add_argument("--goteborg", action="store_true", help="Son Göteborg tablolarını 48 saatlik pilot takvimiyle işle.")
    parser.add_argument("--compare-hour", action="store_true", help="Analiz paketinde 15 dakikalık seri için birikim deneyini de üret.")
    parser.add_argument("--rain", type=Path)
    parser.add_argument("--land", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--bundle", type=Path, help="İsteğe bağlı, girdileri ve kaynak kodunu içeren analiz ZIP dosyası.")
    args = parser.parse_args()
    if args.compare_hour and not (args.bundle and args.rain and args.land):
        parser.error("--compare-hour için --rain, --land ve --bundle gereklidir. Göteborg paketinde karşılaştırma otomatiktir.")
    if args.goteborg and (args.rain or args.land):
        parser.error("--goteborg kendi girdi dosyalarını kullanır.")
    if args.goteborg:
        args.rain, args.land = PILOT_RAIN, PILOT_LAND
        args.output = args.output or ROOT / "data/processed/risk_cikti_son.csv"
    else:
        custom = args.rain or args.land
        args.rain = args.rain or ROOT / "data/sample/yagis_sahte.csv"
        args.land = args.land or ROOT / "data/sample/arazi_sahte.csv"
        args.output = args.output or ROOT / ("outputs/risk_cikti_deneysel.csv" if custom else "data/sample/risk_cikti_sahte.csv")
    outputs = [args.output] + ([args.bundle] if args.bundle else [])
    if any(path.resolve() in {args.rain.resolve(), args.land.resolve()} for path in outputs):
        parser.error("Çıktı yolu girdi dosyasının üzerine yazamaz.")
    if len({path.resolve() for path in outputs}) != len(outputs):
        parser.error("CSV ve ZIP çıktıları farklı dosyalar olmalı.")
    try:
        # Yerel import reporting modülünün pipeline bağımlılığıyla döngü oluşturmaz.
        from src.integration.reporting import build_analysis

        rain_bytes, land_bytes = args.rain.read_bytes(), args.land.read_bytes()
        sample_rain = ROOT / "data/sample/yagis_sahte.csv"
        sample_land = ROOT / "data/sample/arazi_sahte.csv"
        is_sample = (
            args.rain.resolve() == sample_rain.resolve()
            and args.land.resolve() == sample_land.resolve()
        )
        source = "simulation" if is_sample else "uploaded_unverified"
        if (args.rain.resolve(), args.land.resolve()) == (PILOT_RAIN.resolve(), PILOT_LAND.resolve()):
            source = "goteborg"
        analysis = build_analysis(rain_bytes, land_bytes, source, compare_hour=args.compare_hour)
        result = analysis.records
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(analysis.files["risk_cikti.csv"])
        if args.bundle:
            args.bundle.parent.mkdir(parents=True, exist_ok=True)
            args.bundle.write_bytes(analysis.zip_bytes())
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Veri işlenemedi: {exc}\n")
    print(f"DEMO: {len(result)} kayıt üretildi: {args.output}")
    if args.bundle:
        print(f"Analiz paketi: {args.bundle}")


if __name__ == "__main__":
    main()
