# SelSinyal · 20 Aralık 2026 teslimi

**Eren Köse · Sel riski, harita ve sistem**

Hazırlık tarihi 15 Aralık 2026. Yerel sürüm adayı, PR #8’in `c4df750` kaydından ayrılan `codex/sel-riski-v2` dalında. Ekibin 20 Aralık’taki ortak dondurma kararı ve diğer bilgisayarlardaki kontroller bekleniyor.

## Teslim dosyaları

| Çıktı | Kontrol |
|---|---|
| [Risk CSV’si](../data/processed/risk_cikti_son.csv) | 1.920 tekil kayıt, 1.754 düşük, 163 orta, 3 yüksek. Dört sütunlu ekip formatı korundu. |
| [Panel ve senaryo](../outputs/screenshots/README.md) | Harita, uyarı, puan gerekçesi, zaman serisi ve yağışsız örnek dört görüntüyle belgelendi. |
| [Mimari kaynak](architecture/selsinyal.drawio) ve [PNG](architecture/selsinyal.png) | İki veri kaynağı, eşleştirme, puanlama, ekran ve dışa aktarım yer alıyor. |
| [Teknik rapor](technical/SEL_RISKI_VE_SISTEM.md) | 1.890 tam pencerede iki yöntem karşılaştırıldı. 30 eksik geçmiş ayrı tutuldu. |
| [Başvuru formu 5. bölüm](application/BOLUM_5.txt) | Sondaki satır sonu hariç 2.095 karakter. Kopyalanacak metin dosyanın tamamıdır. |
| [Testler](../tests/) | Python 3.13 ile 52 otomatik test. Bilimsel doğruluk ayrıca incelenmeli. |

## Bir dakikalık gösterim

1. Açılışta 26 Temmuz 2015 03.15 UTC kaydını gösterin. On bağlantıda tek kırmızı nokta CML_10116’dır. Ekranda 38,72 mm/saat yağış ve 76,02 puan görünür.
2. **Puanın oluşumu** sekmesinde yağış ile arazi etkilerini ayırın. 13,8525 mm, seçili aralık dahil son saatin toplamıdır.
3. Zamanı bir adım ileri alın. Harita CML_10010 için uyarı verir. Ayrıntıda CML_10010’u seçin. Aynı kayıt için gösterim modeli yüksek, deney orta sonuç üretir. Bu fark iki yöntemin değerlendirilmesi gerektiğini gösterir.
4. **Veri ve yöntem** sekmesinden ZIP’i indirin. Ekip CSV’si ile deneyin ayrıntılarını ayrı gösterin. Dış bildirim yoktur.

## Temiz kurulum ve tekrar denetimi

Python 3.13 ile depo kökünde aşağıdaki adımları uygulayın. Ayrı ortama kurulum için internet gerekir. Hazır CSV’ler varken ham NetCDF dosyalarını indirmeniz gerekmez. Görsel harita altlığı internet kullanır.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python -m src.integration.pipeline --goteborg --bundle outputs/analyses/goteborg_20_aralik.zip
python -m streamlit run app.py
```

Risk CSV’sinin SHA-256 özeti `0356811cdef032745d3214c36b0324c3a79f7e03da4b77949add06fd95e22787`. ZIP içindeki analiz zaman damgası her çalıştırmada değişir. Doğrulamada CSV’leri karşılaştırın. ZIP yerelde üretilir ve Git dışında kalır.

## Ekip taslaklarına inceleme notları

Berna’nın `docs/research-docs` dalındaki `4804add` sürümü incelendi. Bu notlar ortak metne işlenmeden önce bölüm sorumlularına aittir.

- **1. bölüm** Deneyim, danışman, açık yetkinlik ve haftalık süre alanları teyit bekliyor. Teknik teslim bu kişisel alanları doldurmaz.
- **2. bölüm** [X] için öneri metni şöyle olabilir. “Göteborg’da 10 bağlantının 1.920 yağış kaydını araziyle eşleştirdik. Yağmur ölçerlere göre ortalama mutlak hata 0,32 mm/saat oldu. Panelde konuma bağlı deneysel risk ve örnek uyarı gösteriliyor.” Ekibin tek metrik tercihine uygun olarak MAE yeterli.
- **3 ve 6. bölümler** Belediyeler hedef kullanıcıdır. Pilotun kullanıcıları arasında yerel belediye, Turkcell veya canlı entegrasyon bulunduğu iddia edilmemeli. Kullanıcı görüşmeleri ile ticari varsayımlar ayrı tutulmalı.
- **4 ve 7. bölümler** İncelenen dallarda Süleyman’ın form taslakları bulunmadı. Teslim alınca yağış birimlerini mm/saat, zaman dilimini UTC ve test sayısını son sürümle karşılaştırın. Mevcut yağış raporundaki mm/s başlıkları birim açısından teyit bekliyor.
- **5 ve 8. bölümler** Uyarı sadece ekranda. Türkiye uyarlaması, kişisel veri incelemesi, kesinti tahmini ve ileri yağış tahmini gelecek aşamalardır. Gerçek olay doğrulaması olmadan yanlış alarm azalması veya kesin erken uyarı süresi yazılmamalı.

## Ortak kapanışta kalan işler

- [ ] Eren, GitHub Desktop’ta yeni dalı yayımlar. PR #8’in durumuna göre karşılaştırma tabanını seçer. Önceki dal henüz ana dala girmediyse yalnız yeni farklar için o dalı kullanır. Ana dala girdiyse farkları main üzerinden kontrol eder.
- [ ] Başka bir ekip üyesi temiz kurulum, 52 test, ilk ekran ve çıktı özetini doğrular. Formdaki depo bağlantısını jüri erişimi açısından kontrol eder. Proje gizliliğini korur.
- [ ] Her bölüm sahibi diğer bölüm metinlerindeki sayı ve kapsamı karşılaştırır. Eksik bölümler geldiğinde 5. bölüm ile tutarlılık ve karakter sınırı tekrar kontrol edilir.
- [ ] 20 Aralık kapanışında 10 dakika canlı demo, 10 dakika metin kontrolü ve 10 dakika sürüm seçimi yapılır. Ekip üzerinde anlaştığı Git kaydını tutanağa geçirir.

21 Aralık–8 Ocak sınav arası. 9–10 Ocak üç bilgisayarda deneme, 11–12 Ocak yeni ekranlar ve form kontrolü, 13 Ocak hedef gönderim. Başvuruyu birinci kişi gönderir.
