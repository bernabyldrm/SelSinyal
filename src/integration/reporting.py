"""Aynı girdilerle yeniden üretilebilen, kaynakları kayıtlı analiz paketi."""

import csv
import hashlib
import io
import json
import zipfile
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone

from src.flood_risk.accumulation import FIELDS, REFERENCE_MM, add_comparison
from src.flood_risk.model import FACTOR_LABELS, method_spec
from src.integration.pipeline import ROOT, RISK_COLUMNS, run_pipeline, risk_csv

DETAIL_COLUMNS = [
    *RISK_COLUMNS, "enlem", "boylam", "yukseklik_m", "egim_yuzde",
    "toprak_turu", "arazi_ortusu", *FACTOR_LABELS,
    "ham_puan", "siniflandirma_puani", "demo_puani", "aciklama",
]
SOURCE_LABELS = {
    "goteborg": "Göteborg, İsveç · OpenMRG v2 yağış tahminleri ve 10 bağlantının arazi tablosu",
    "simulation": "Örnek simülasyon; yağış ve arazi değerleri uydurmadır.",
    "uploaded_unverified": "Kullanıcının yüklediği CSV; kaynağı ve gerçekliği doğrulanmadı.",
}
CORE_FILES = [
    "src/__init__.py", "src/flood_risk/__init__.py", "src/flood_risk/model.py",
    "src/flood_risk/accumulation.py",
    "src/integration/__init__.py", "src/integration/pipeline.py", "src/integration/reporting.py",
]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def json_bytes(value: dict) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")


def detailed_csv(records: list[dict]) -> str:
    stream = io.StringIO(newline="")
    fields = DETAIL_COLUMNS + (FIELDS if records and "sinif_v2" in records[0] else [])
    writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(records)
    return stream.getvalue()


@dataclass
class Analysis:
    records: list[dict]
    metadata: dict
    files: dict[str, bytes]

    def zip_bytes(self) -> bytes:
        """Sabit göreli yollar; yüklenen dosya adları ZIP yolu olarak kullanılmaz."""
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name, content in self.files.items():
                archive.writestr(name, content)
        return stream.getvalue()


def build_analysis(rain_bytes: bytes, land_bytes: bytes, source_kind: str, *, compare_hour: bool = False) -> Analysis:
    if source_kind not in SOURCE_LABELS:
        raise ValueError("Bilinmeyen veri kaynağı.")
    pilot = source_kind == "goteborg"
    records = run_pipeline(rain_bytes.decode("utf-8-sig"), land_bytes.decode("utf-8-sig"), goteborg=pilot)
    method = method_spec()
    sources = {name: (ROOT / name).read_bytes() for name in CORE_FILES}
    times = sorted({row["zaman"] for row in records})
    metadata = {
        "paket_semasi": "1.1",
        "olusturulma_utc": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "veri_turu": source_kind,
        "veri_aciklamasi": SOURCE_LABELS[source_kind],
        "pilot_bolge": "Göteborg, İsveç" if pilot else None,
        "model_dogrulandi": False,
        "yontem": method,
        "girdiler": {
            "yagis": {"dosya": "girdiler/yagis.csv", "sha256": sha256(rain_bytes), "bayt": len(rain_bytes)},
            "arazi": {"dosya": "girdiler/arazi.csv", "sha256": sha256(land_bytes), "bayt": len(land_bytes)},
        },
        "kod_sha256": {name: sha256(content) for name, content in sources.items()},
        "ozet": {
            "nokta_sayisi": len({row["nokta_adi"] for row in records}),
            "zaman_sayisi": len(times), "kayit_sayisi": len(records),
            "baslangic_utc": times[0], "bitis_utc": times[-1],
            "risk_kayit_sayilari": dict(Counter(row["risk_seviyesi"] for row in records)),
            "yukseklik_referansi_m": {
                "min": min(row["yukseklik_m"] for row in records),
                "max": max(row["yukseklik_m"] for row in records),
            },
        },
        "sinirlar": [
            "Eşikler ve ağırlıklar test amaçlıdır; doğrulanmış sel modeli değildir.",
            "Sıfır yağışta düşük sınıf, sel olmayacağı anlamına gelmez.",
            "Göreli yükseklik girdi tablosundaki noktalar değişince değişebilir.",
            "Ana sınıf önceki yağışı kullanmaz. Havza ve drenaj modellenmez.",
            "Veri kontrolünün geçmesi fiziksel doğruluk veya saha doğrulaması değildir.",
        ],
    }
    references = {}
    if pilot or compare_hour:
        if compare_hour and any(int(t[14:16]) % 15 or t[17:19] != "00" for t in times):
            raise ValueError("Deney için her UTC zamanı çeyrek saat başına denk gelmeli.")
        add_comparison(records)
        metadata["birikim_deneyi"] = {
            "surum": "deney-v2", "aralik_dk": 15, "pencere_dk": 60,
            "zaman": "Son 15 dakikalık aralığın başlangıcı. Sonuç aralığın sonunda kullanılabilir.",
            "arazi_doygunluk_mm": REFERENCE_MM,
            "eksik_gecmis": "Boş alan",
            "uyari_uretir": False,
            "formul": "yağış puanı + arazi bileşenleri toplamı × min(1, birikim / arazi_doygunluk_mm)",
            "siniflar": dict(Counter(row["sinif_v2"] or "eksik" for row in records)),
        }
    if pilot:
        for name in ("data/raw/openmrg/KAYNAK.md", "data/raw/terrain/KAYNAK.md"):
            references[name] = (ROOT / name).read_bytes()
        metadata["kaynak_belgeleri"] = list(references)
        metadata["sinirlar"].extend([
            "Yağış tahmini hat ortalamasıdır. Arazi özellikleri orta nokta üzerinden eşleştirilir.",
            "On konumun tamamı kentsel. Sekizinde toprak bilgisi komşu piksellerden alınmıştır.",
            "Yağmur ölçer karşılaştırması yalnızca yağış tahminini değerlendirir.",
        ])
    summary = metadata["ozet"]
    extra_args = " --compare-hour --bundle tekrar.zip" if pilot or compare_hour else ""
    report = f"""# SelSinyal deneysel analiz paketi

Bu paket tüm nokta ve zamanları içerir; panelde seçili noktayla sınırlı değildir.
Veri: {SOURCE_LABELS[source_kind]}
Sel sınıfları deneysel kurallarla hesaplandı. Gerçek alarm gönderilmedi.
{"Kaynaklar data/raw klasöründe. Ayrıntılı CSV sonunda bir saatlik deney var. Eksik geçmişte deney alanları boş." if pilot else ""}

{summary['nokta_sayisi']} nokta, {summary['zaman_sayisi']} zaman adımı ve {summary['kayit_sayisi']} kayıt.
Zaman aralığı: {times[0]} – {times[-1]} (UTC).
Yöntem sürümü: {method['surum']}. Bütün sayısal katsayılar analiz.json içindedir.

## Dosyalar

- girdiler/: Hesapta kullanılan CSV dosyalarının orijinal baytları.
- risk_cikti.csv: Ekip sözleşmesindeki dört sütun; biçimi değiştirilmedi.
- risk_ayrintilari.csv: Girdiler, bileşen puanları, yağışsız düzeltme ve sınıf gerekçesi.
- analiz.json: Veri türü, yöntem katsayıları, UTC zamanları, özet ve kaynak/kod SHA-256 değerleri.
- manifest.json: Diğer tüm dosyaların SHA-256 değerleri; bozulma kontrolü içindir, imza veya kaynağın doğruluk kanıtı değildir.
- src/: Sonuçları üreten Python çekirdeğinin kopyası.

## Yeniden üretme

ZIP'i boş bir klasöre çıkarın. O klasörde Python 3.13 ile aşağıdaki komutu çalıştırın.
Ek paket ve internet gerekmez. Kaynak kodunu çalıştırmadan önce inceleyebilirsiniz.

```bash
python3 -m src.integration.pipeline --rain girdiler/yagis.csv --land girdiler/arazi.csv --output yeniden_risk.csv{extra_args}
```

Üretilen yeniden_risk.csv dosyası risk_cikti.csv ile aynı olmalıdır.
Risk seviyeleri gösterim amaçlıdır; bilimsel doğruluk iddiası taşımaz.
Yağışsız senaryoda arazi katkıları negatif bir düzeltmeyle kaldırılır.
Görünen iki ondalıklı puan yerine yuvarlanmamış siniflandirma_puani sınıflandırmada kullanılır.
"""
    files = {
        "girdiler/yagis.csv": rain_bytes,
        "girdiler/arazi.csv": land_bytes,
        "risk_cikti.csv": risk_csv(records).encode("utf-8"),
        "risk_ayrintilari.csv": detailed_csv(records).encode("utf-8"),
        "analiz.json": json_bytes(metadata),
        "README.md": report.encode("utf-8"),
        **references,
        **sources,
    }
    files["manifest.json"] = json_bytes({"algoritma": "SHA-256", "dosyalar": {name: sha256(content) for name, content in files.items()}})
    return Analysis(records, metadata, files)
