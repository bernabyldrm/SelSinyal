# SelSinyal — Baz İstasyonu Kesinti Tahmini: Veri Yeterliliği Teknik Notu

> **Soru:** Açık OpenMRG mikrodalga bağlantı verisiyle baz istasyonu kesinti (outage) tahmini modeli eğitilip doğrulanabilir mi?  
> **Kısa Yanıt:** **Hayır.** OpenMRG 8 günlük veri seti, yağış kaynaklı sinyal zayıflaması tahmini için yüksek kalitede olmakla birlikte, baz istasyonu kesinti tahmini modeli eğitmek için gerekli gerçek kesinti olaylarını ve etiketlerini içermemektedir.

---

## 1. İncelenen Veri Kapsamı

- **Dosya:** `data/raw/openmrg/openmrg_cml_8d.nc` (OpenMRG, Göteborg, İsveç, `2015-07-22` – `2015-07-29`, 8 gün).
- **Ölçek:** 364 ticari mikrodalga bağlantısı × 2 alt bağlantı (728 alt bağlantı) × 69.120 zaman adımı (10 sn örnekleme) = **50.319.360** `RSL` (Alınan Sinyal Seviyesi) ölçümü.

---

## 2. Eksik Veri ve Eşik Altı Sinyal (Kopma Adayı) Bulguları

| Ölçüt | Tüm 364 CML (50.319.360 ölçüm) | Pilot 10 CML (1.382.400 ölçüm) | Yorum |
| :--- | :---: | :---: | :--- |
| Eksik (`NaN`) kayıt | `1.118.526` (`%2.223`) | `200` (`%0.014`) | Tamamına yakını 14/728 alt bağlantının tüm 8 gün boyunca (>%99) tamamen boş olmasından kaynaklanır. |
| Kuru dönem (`22–24 Tem`) `NaN` oranı | `%2.178` | — | Yağış dönemiyle özdeş; `NaN` kayıtları yağmur kaynaklı kopmayı değil veri toplama eksikliğini gösterir. |
| Yağış dönemi (`25–26 Tem`) `NaN` oranı | `%2.177` | — | Yağış şiddeti arttığında `NaN` oranında artış gözlenmemiştir. |
| `RSL <= -90 dBm` (alıcı eşiği altı) | `248` (`%0.0005`) | **`0`** (`%0.0000`) | 50.3 milyon örnekte ihmal edilebilir düzeyde; sınıflandırıcı eğitimi için yetersiz. |
| `RSL <= -85 dBm` (derin zayıflama) | `1.050` (`%0.0021`) | `5` (`%0.0004`) | 56/728 alt bağlantıda gözlenmiş; yağış döneminde `187`, kuru dönemde `29` kayıt (`<= -80 dBm` pilot 10 CML'de `7`, `%0.0005`). |
| En düşük geçerli `RSL` (`> -90 dBm`) | — | `-87.10 dBm` | Seçili 10 yüksek kaliteli bağlantıda tam sinyal kopması (link outage) yaşanmamıştır. |

---

## 3. Teknik Değerlendirme ve Karar

1. **Yetersiz pozitif olay sayısı:** Derin zayıflama (`RSL <= -85 dBm`) yağış döneminde kuru döneme göre ~6.4 kat fazla görülse de (`187` vs `29` kayıt), bu fiziksel eğilim toplam 50.3 milyon ölçüm içinde yalnızca **%0.0021** oranındadır ve gerçek şebeke kesintisine dönüşen olay sayısı istatistiksel modelleme için yetersizdir.
2. **Gerçek kesinti etiketi (ground truth) yokluğu:** OpenMRG veri seti yalnızca radyo linki `TSL/RSL` seviyelerini içerir; baz istasyonu enerji kesintisi, backhaul kopması, hücre servis dışı (cell outage) veya donanım alarm etiketlerini barındırmaz.
3. **15 Ocak Prototipi Kararı ve Yol Haritası:**
   - [PROJE_PLANI_VE_KURALLAR.md](../PROJE_PLANI_VE_KURALLAR.md) doğrultusunda **baz istasyonu kesinti tahmini 15 Ocak prototipinde kapsam dışında tutulur** ve bu teknik notla belgelenir.
   - **Yol haritası:** Turkcell şebeke verilerine (RSL + fade margin + gerçek şebeke alarm/KPI kayıtları) erişim sağlandığında, derin zayıflama eşiği ve yağış artış hızı birleştirilerek kesinti erken uyarı modülü eklenebilir.
