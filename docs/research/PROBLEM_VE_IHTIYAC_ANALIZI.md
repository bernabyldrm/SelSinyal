# SelSinyal — Problem Tanımı, Mevcut Sistem Analizi ve İhtiyaç Analizi

> **Sorumlu:** 1. Kişi (Araştırma, Veri ve Başvuru Sorumlusu) | **Tarih:** 2026-12-15  
> **Proje Planı Referansı:** [PROJE_PLANI_VE_KURALLAR.md](../PROJE_PLANI_VE_KURALLAR.md) | **Veri Sözleşmesi:** [VERI_FORMATLARI.md](../technical/VERI_FORMATLARI.md)

---

## 1. Problem Tanımı ve Türkiye'de Sel Gerçeği

Türkiye'de iklim değişikliği ve hızlı kentleşmenin birleşik etkisiyle ani şiddetli yağışlar ve yerel sel/su baskınları en sık karşılaşılan meteorolojik afet türü haline gelmiştir. Meteoroloji Genel Müdürlüğü'nün (MGM) resmî **Meteorolojik Afetler Değerlendirmesi** raporları bu tablonun boyutunu açıkça ortaya koymaktadır:

- **2024 verileri:** Türkiye genelinde kaydedilen toplam **1.257** meteorolojik afetin **%35'i şiddetli yağış ve sel** olup tüm meteorolojik afetler içinde **1. sırada** yer almıştır.
- **2023 verileri:** Şiddetli yağış ve sel **%39,6** payla yine ilk sırada yer almış; 2023 yılı, 1940'tan bu yana Türkiye'de en fazla sel afetinin kaydedildiği yıl olmuştur.
- **Konvektif (ani ve yerel) yoğunlaşma:** 2024 yılındaki şiddetli yağış ve sel olaylarının aylara göre dağılımı ağırlıklı olarak bahar ve yaz dönemlerindeki kısa süreli, dar alanlı sağanaklara işaret etmektedir (**Temmuz %25,6**, **Mayıs %16,6**, **Eylül %12,4**, **Ağustos %8,1**, **Nisan %7,8**, **Haziran %6,7**).

### Temel Sorun Neden Kaynaklanıyor?
Ani sel ve su baskınlarında hasarı büyüten temel etken, **yağışın çok dar bir alanda (mahalle, cadde veya küçük vadi ölçeğinde) dakikalar içinde şiddetlenmesi** ve bu yağışın yerel zemin koşullarıyla (düşük kot, yüksek eğim, geçirimsiz kentsel asfalt/beton, düşük geçirgenlikli toprak) birleşerek hızla yüzey akışına dönüşmesidir.

Mevcut ulusal sistemler genel hava tahmininde ve büyük havza izlemede güçlü olsa da **iki kritik boşluk** sürmektedir:
1. **Mekânsal çözünürlük ve ölçüm maliyeti boşluğu:** Geleneksel yağmur ölçer istasyonları arasındaki boşluklarda veya dağlık alanlarda radar ışınının araziye takıldığı (*kör nokta / beam blockage*) bölgelerde yerel sağanaklar geç veya eksik yakalanabilmektedir. Her mahalleye ve küçük dereye yeni fiziksel sensör kurup bakımını yapmak ise yüksek donanım ve işletme maliyeti gerektirir.
2. **Yağıştan yerel sel riskine dönüşüm boşluğu:** Aynı miktarda yağmur, ormanlık geçirgen bir arazide tehlike oluşturmazken; betonlaşmış, çukur veya dik yamaçlı bir kent noktasında dakikalar içinde sel doğurabilir. Operasyonel ekiplerin yalnızca "ilçede kuvvetli yağış bekleniyor" uyarısına değil, **yağış şiddetini yerel arazi özellikleriyle birleştiren konum bazlı risk seviyelerine** ihtiyacı vardır.

---

## 2. Türkiye'deki Mevcut Sistemlerin Analizi

Türkiye'de sel ve taşkın yönetiminde görev yapan üç ana kamu altyapısı incelenmiştir:

| Kurum / Sistem | Ne Yapar? | Güçlü Yönleri | Mevcut Sınırlılıklar (SelSinyal'in Tamamlayacağı Boşluk) |
| :--- | :--- | :--- | :--- |
| **MGM** *(OMGİ, Radar Ağı, MeteoUyarı)* | Ülke genelinde **1.700'ün üzerinde OMGİ** (Otomatik Meteoroloji Gözlem İstasyonu) ve **~20 meteoroloji radarı** ile ölçüm yapar; EUMETNET/MeteoAlarm uyumlu **MeteoUyarı** sistemiyle (Yeşil, Sarı, Turuncu, Kırmızı) il ve ilçe bazlı uyarı yayınlar. | Ulusal kapsam, resmî meteoroloji yetkisi, 7/24 kesintisiz izleme ve standart renk kodlu uyarı dili. | İstasyonlar noktasaldır; geniş coğrafyada iki istasyon arasındaki ani yerel sağanakları yakalamakta boşluklar kalabilir. Dağlık bölgelerde radar kör noktaları oluşabilir. Uyarılar il/ilçe ölçeğindedir; yerel toprak/eğim/arazi örtüsüyle birleştirilmiş nokta bazlı sel riski skoru üretmez. |
| **DSİ** *(TEUS — Taşkın Erken Uyarı Sistemi)* | Kritik akarsu ve dere yataklarına kurulan radarlı su seviyesi/debi sensörleri ve kamera destekli izleme istasyonlarıyla eşik aşımında alarm üretir. | Doğrudan akarsu/dere su seviyesini gerçek zamanlı ve yüksek doğrulukla ölçer. | Yalnızca fiziksel sensör kurulmuş belirli havza ve dere kesitlerini kapsar. Her yan dereye, kentsel alt geçide veya kırsal vadiye yeni donanım kurup işletmek yüksek yatırım ve bakım maliyeti doğurur. |
| **AFAD** *(AYDES & Hayati Uyarı Bildirimi)* | CBS tabanlı **AYDES** yazılımı ile kurumlar arası afet müdahalesini koordine eder; tehlike anında **Hayati Uyarı Bildirimi** (hücresel yayın / *Cell Broadcast*) ile bölgedeki vatandaşların telefonlarına acil uyarı gönderir. | Güçlü kurumlar arası koordinasyon, TAMP uyumu ve milyonlarca vatandaşa saniyeler içinde ulaşabilen uyarı dağıtım kanalı. | Esasen karar destek ve uyarı **dağıtım** katmanıdır; nokta atışı yerel uyarı üretebilmesi, alttan gelen yerel yağış ve zemin riski verisinin mekânsal detayına bağlıdır. |

---

## 3. SelSinyal'in Tamamlayıcı Rolü ve 15 Ocak Kapsam Sınırı

> **Konumlandırma İlkesi:** SelSinyal, MGM, AFAD veya DSİ'nin **yerine geçmeye çalışan bir rakip değildir**; bu kurumların mevcut altyapısını **ek fiziksel sensör maliyeti olmadan** güçlendiren **tamamlayıcı bir yerel yağış ve sel riski analiz katmanıdır**.

### Önerilen Yaklaşım
- **Fırsatçı yağış sensörü olarak mevcut telekom şebekesi:** Hücresel baz istasyonları arasındaki ticari mikrodalga bağlantılarının (*Commercial Microwave Link — CML*) yağmur sırasında yaşadığı sinyal zayıflamasından yağış şiddeti (`mm/saat`) hesaplanır.
- **Yerel zemin faktörleriyle birleştirme:** Hesaplanan yağış şiddeti; her noktanın yükseklik, eğim, toprak türü ve arazi örtüsü verileriyle birleştirilerek konum bazlı sel riski (`düşük` / `orta` / `yüksek`) üretilir ve harita tabanlı bir panelde yüksek risk uyarılarıyla görselleştirilir.

### 15 Ocak Prototipi Kapsamı ve Dürüstlük Sınırı
[PROJE_PLANI_VE_KURALLAR.md](../PROJE_PLANI_VE_KURALLAR.md) doğrultusunda:
- **15 Ocak'ta kanıtlanan kısım:** Yöntem, açık bilimsel **OpenMRG** (Göteborg, İsveç) mikrodalga verisi ve aynı bölgenin açık coğrafi verileriyle (EU-DEM 25m, SoilGrids v2.0, Sentinel-2 10m) uçtan uca çalışan bir gösterim prototipi olarak doğrulanmaktadır. Yağış modülü 10 belediye yağmur ölçeriyle karşılaştırıldığında ortalama mutlak hata `MAE = 0.32 mm/saat` ve korelasyon `r = 0.83` (birleşik `r = 0.88`) elde etmiştir ([YAGIS_MODULU_TEKNIK_RAPORU.md](../technical/YAGIS_MODULU_TEKNIK_RAPORU.md)).
- **Yol haritasında bırakılanlar (15 Ocak'ta mevcut olmayanlar):** Turkcell'in gerçek baz istasyonu verilerine erişim, Türkiye geneli gerçek zamanlı çalışan ulusal sistem, AFAD/belediye canlı sistem entegrasyonu, gerçek kullanıcılara SMS/mobil bildirim gönderimi ve gerçek baz istasyonu kesinti tahmini ([KESINTI_TAHMINI_VERI_YETERLILIGI.md](../technical/KESINTI_TAHMINI_VERI_YETERLILIGI.md)).

---

## 4. Hedef Kullanıcılar ve İhtiyaç Analizi

SelSinyal'in değer üreteceği paydaşlar **birincil operasyonel kullanıcılar**, **uzun vadeli kamu paydaşları** ve **şebeke/son kullanıcı katmanı** olarak üç grupta analiz edilmiştir:

| Kullanıcı Grubu | Örnek Paydaşlar | Temel Problem / Acı Noktası | SelSinyal'den Beklenen Değer (İhtiyaç) | Kullanım Senaryosu |
| :--- | :--- | :--- | :--- | :--- |
| **1. Birincil Kurumsal Kullanıcılar (Yerel Yönetimler)** | Büyükşehir Belediyeleri, AKOM (Afet Koordinasyon Merkezleri), Su ve Kanalizasyon İdareleri (İSKİ, ASKİ, İZSU vb.) | İlçe bazlı genel hava uyarısı geldiğinde hangi alt geçidin, dere kenarının veya mahallenin öncelikli risk altında olduğunu anlık ayırt etmekte zorlanma; saha ekiplerinin (vidanjör, itfaiye, zabıta) sınırlı kaynakla geç yönlendirilmesi. | Yağış şiddeti + yerel zemin özelliklerini birleştiren, `düşük`/`orta`/`yüksek` renk kodlu harita paneli ve yüksek risk eşiğinde konum bazlı önceliklendirme uyarısı. | Şiddetli yağış sırasında AKOM ekranında yüksek riskli noktaları görüp müdahale ekiplerini kriz büyümeden riskli kavşak/dere kesitlerine sevk etmek. |
| **2. Ulusal Afet, Meteoroloji ve Su Kurumları (Yol Haritası Entegrasyonu)** | AFAD, MGM, DSİ | İstasyon yoğunluğunun düşük olduğu kırsal/dağlık alanlarda radar kör noktaları; yeni fiziksel yağmur/seviye sensörü kurulumunun ve bakımının yüksek maliyeti. | Yeni donanım yatırımı gerektirmeden mevcut haberleşme kulelerinden tamamlayıcı yağış tahmini ve yerel risk katmanı beslemesi (AYDES/TEUS uyumlu standart veri çıktısı). | Mevcut radar ve OMGİ verilerinin yanına ek veri katmanı olarak entegre edilip erken uyarı hassasiyetini artırmak. |
| **3. Telekom Operatörü (Veri Sağlayıcı & Stratejik Ortak)** | Turkcell | Halihazırda şebeke yönetim sistemlerinde (NMS) oluşan sinyal zayıflama kayıtlarının afet yönetiminde değerlendirilmemesi; şiddetli yağış kaynaklı şebeke erişim risklerinin proaktif izlenmesi ihtiyacı. | Kişisel kullanıcı verisi işlemeden yalnızca şebeke düzeyi (CML) metriklerinden kamu yararı ve B2G (kamuya yönelik) veri/analitik servisi üretimi; uzun vadede şebeke kesinti riski erken görünürlüğü. | Kurumlarla paylaşılan anonimleştirilmiş/toplulaştırılmış bölgesel risk paneli servisi sunmak. |
| **4. Dolaylı Son Kullanıcılar (Vatandaşlar — Yol Haritası)** | Sel riski yüksek bölgelerde yaşayan vatandaşlar, sürücüler, esnaf | Geniş kapsamlı uyarılarda "benim mahallemde risk var mı?" belirsizliği (uyarı yorgunluğu) veya ani su baskınına hazırlıksız yakalanma. | Yalnızca kendi bulunduğu bölgede gerçekten yüksek risk oluştuğunda anlaşılır, konum odaklı erken uyarı almak *(15 Ocak prototipinde yalnızca ekranda uyarı demosu gösterilir)*. | Yetkili kamu kanalları üzerinden konum bazlı tahliye/tedbir uyarısı alarak can ve mal kaybını azaltmak. |

### Temel Kullanıcı İhtiyaçlarının Prototip Çıktılarına Eşlenmesi
- **İhtiyaç 1 — Ek sensör kurmadan yerel yağış ölçümü:** `src/rainfall/` (CML sinyal zayıflamasından `mm/saat` hesabı + yağmur ölçer doğrulaması).
- **İhtiyaç 2 — Zemin duyarlı yerel risk ayrımı:** `data/processed/arazi_tablosu_son.csv` + `src/flood_risk/` (yağış + yükseklik + eğim + toprak + arazi örtüsü → `düşük`/`orta`/`yüksek`).
- **İhtiyaç 3 — Operatörlerin hızlı karar alması:** `src/dashboard/` (harita üzerinde renk kodlu risk görünümü + `yüksek` risk durumunda konum ve uyarı metni demosu).

---

## 5. Kaynakça

1. **Meteoroloji Genel Müdürlüğü (MGM):** *2024 Yılı Meteorolojik Afetler Değerlendirmesi* ve *2023 Yılı Meteorolojik Afetler Değerlendirmesi*, `mgm.gov.tr`.
2. **Meteoroloji Genel Müdürlüğü (MGM):** *Gözlem Sistemleri (OMGİ ve Meteoroloji Radarları)* ve *MeteoUyarı Sistemi (EUMETNET / MeteoAlarm renk kodları)*, `mgm.gov.tr`.
3. **Devlet Su İşleri (DSİ):** *Taşkın Erken Uyarı Sistemi (TEUS)* bilgilendirme dokümanları.
4. **Afet ve Acil Durum Yönetimi Başkanlığı (AFAD):** *AYDES (Afet Yönetim ve Karar Destek Sistemi)* ve *Hayati Uyarı Bildirimi*, `afad.gov.tr`.
5. **SelSinyal Proje İçi Teknik Belgeler:** [PROJE_PLANI_VE_KURALLAR.md](../PROJE_PLANI_VE_KURALLAR.md), [YAGIS_MODULU_TEKNIK_RAPORU.md](../technical/YAGIS_MODULU_TEKNIK_RAPORU.md), [KESINTI_TAHMINI_VERI_YETERLILIGI.md](../technical/KESINTI_TAHMINI_VERI_YETERLILIGI.md).
