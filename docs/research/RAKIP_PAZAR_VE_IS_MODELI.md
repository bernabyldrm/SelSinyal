# SelSinyal — Rakip Analizi, Pazar Değerlendirmesi ve İş Modeli

> **Sorumlu:** 1. Kişi (Araştırma, Veri ve Başvuru Sorumlusu) | **Tarih:** 2026-12-15  
> **İlişkili Belgeler:** [PROBLEM_VE_IHTIYAC_ANALIZI.md](PROBLEM_VE_IHTIYAC_ANALIZI.md) | [PROJE_PLANI_VE_KURALLAR.md](../PROJE_PLANI_VE_KURALLAR.md)

---

## 1. Rakip ve Benzer Çözüm Analizi

SelSinyal'in yer aldığı alan (telekom sinyallerinden yağış tahmini ve yerel sel riski erken uyarısı), hem küresel teknoloji platformları hem de Türkiye'deki kamu ve özel sektör donanım çözümleriyle kesişmektedir. Aşağıda doğrulanan dört temel çözüm grubu ve SelSinyal ile farkları özetlenmiştir:

| Oyuncu / Çözüm | Türü ve Kapsamı | Nasıl Çalışır? | Güçlü Yönleri | Sınırlılıkları / SelSinyal'den Farkı |
| :--- | :--- | :--- | :--- | :--- |
| **Google Flood Hub** | Küresel yapay zekâ sel tahmin platformu (150+ ülke, **Türkiye dahil**) | Hidroloji ve taşkın derinliği yapay zekâ modelleriyle nehir taşkınlarını 7 güne, kentsel ani selleri 24 saate kadar tahmin eder; açık API sunar. | Küresel ölçek, ücretsiz erişim, Google Haritalar ve Android entegrasyonu. | Küresel açık hidroloji/uydu verilerine dayanır; Türkiye'deki yerel telekom mikrodalga (CML) ağını kullanmaz ve belediye AKOM operasyonlarına özel yerel şebeke tabanlı mikro-yağış katmanı sunmaz. |
| **Tomorrow.io** *(eski adıyla ClimaCell)* | Küresel ticari B2B hava istihbaratı şirketi | Kuruluşunda doğrudan ticari mikrodalga bağlantılarından (CML) yağış tahmini yaparak ticari geçerlilik kazandı; sonrasında kendi hava uyduları ve radar takımyıldızına genişledi. | CML yaklaşımının ticari ölçekte çalıştığını dünyada kanıtlamış olması, yüksek çözünürlüklü kurumsal tahmin. | Yabancı, yüksek lisans maliyetli küresel kurumsal üründür; Türkiye'nin yerel arazi verisi, belediye afet akışı ve Turkcell altyapısına yerelleştirilmiş bir sel riski aracı değildir. |
| **Ericsson (MINI-LINK) & AB OpenSense Ağı** | Telekom altyapı üreticisi Ar-Ge çalışmaları & Avrupa Birliği bilimsel iş birliği ağı | Baz istasyonu radyo linklerindeki zayıflama desenlerinden yağış haritalama ve şebeke sağlığı analizi üzerine bilimsel yöntemler ve açık veri setleri (örn. OpenMRG) geliştirir. | Güçlü akademik ve telekom mühendisliği standardizasyonu. | Araştırma ve ekipman odaklıdır; yağış tahminini doğrudan yerel eğim/toprak/arazi örtüsüyle birleştirip belediye operatörüne sade bir sel riski ve uyarı arayüzü sunan son kullanıcı ürünü değildir. |
| **Yerli IoT Sensör Girişimleri & Kamu Sistemleri** *(DSİ TEUS / TATUS, yerli sensör firmaları)* | Türkiye içi saha donanımı ve havza modelleri | Dere yataklarına, köprülere ve alt geçitlere radarlı su seviye sensörleri, kameralar ve LoRaWAN/GPRS IoT cihazları kurarak eşik aşımında alarm üretir. | Fiziksel olarak kurulu oldukları noktada doğrudan su seviyesini ölçerler; kurumlarla (DSİ/belediyeler) entegre çalışabilirler. | Her yeni izleme noktası için cihaz alımı, enerji, montaj ve saha bakım maliyeti doğurur. SelSinyal ise **ek saha sensörü kurmadan** mevcut baz istasyonu haberleşmesini yazılımla değerlendirerek bu donanım sistemlerini düşük maliyetle tamamlar. |

---

## 2. SelSinyal'in Rekabet Avantajları ve Farklılaşma Noktaları

1. **Sıfır ek saha donanımı (Fırsatçı sensör yaklaşımı):** Mevcut hücresel şebekenin mikrodalga bağlantıları kullanıldığı için her mahalleye veya dereye yeni fiziksel sensör kurma ve bakım maliyeti ortadan kalkar.
2. **Yağış + Yerel Arazi Birleşimi:** Yalnızca "ne kadar yağmur yağıyor?" sorusuna değil, bu yağışın yerel yükseklik, eğim, toprak geçirgenliği ve kentsel/doğal arazi örtüsüyle birleştiğinde hangi noktada `düşük`, `orta` veya `yüksek` sel riski doğurduğuna odaklanır.
3. **Mevcut kamu sistemlerini tamamlayıcı yapı:** MGM, AFAD ve DSİ'nin yerine geçmeye çalışmak yerine, onların seyrek kaldığı veya radar kör noktası oluşan alanları düşük maliyetli ek veri katmanıyla destekler.
4. **Şeffaf ve tekrarlanabilir teknik temel:** Açık OpenMRG verisi üzerinde doğrulanmış fiziksel ITU-R P.838-3 modeli (`MAE = 0.32 mm/saat`, `r = 0.83`), standart CSV veri sözleşmeleri ve modüler yazılım mimarisiyle kurum sistemlerine entegre edilmeye elverişlidir.

---

## 3. Pazar Değerlendirmesi (Türkiye)

> **Dürüstlük Notu:** Bu bölümde kaynaksız parasal pazar büyüklüğü tahminleri yerine, **İçişleri Bakanlığı 2024 resmî idari verilerine** dayanan somut kurumsal hedef müşteri havuzu sunulmuştur.

### 3.1. Birincil Kamu Pazarı (B2G — Yerel Yönetimler ve Merkezi Kurumlar)
İçişleri Bakanlığı 2024 yerel yönetim verilerine göre Türkiye'deki toplam kurumsal belediye havuzu **1.393 belediyeden** oluşmaktadır:
- **30 Büyükşehir Belediyesi** *(AKOM — Afet Koordinasyon Merkezleri ve 30 Büyükşehir Su ve Kanalizasyon İdaresi: İSKİ, ASKİ, İZSU vb.)*
- **51 İl Belediyesi** *(Büyükşehir statüsünde olmayan iller)*
- **519 Büyükşehir İlçe Belediyesi** ve **403 İlçe Belediyesi**
- **390 Belde Belediyesi**
- **Merkezi Kamu Kurumları:** AFAD, MGM ve DSİ (uzun vadeli ulusal veri entegrasyonu paydaşları).

### 3.2. Kademeli Pazar Giriş Stratejisi (Planlanan Yol Haritası)
1. **1. Aşama — Pilot ve Öncelikli İlk Pazar (İlk Odak):** Sel sıklığı ve kentsel altyapı yoğunluğu yüksek **30 Büyükşehir Belediyesi (AKOM'lar ve Su İdareleri)** ile Karadeniz, Marmara ve Akdeniz havzalarındaki riskli il belediyeleri. Bu kurumlar hem operasyonel aciliyete hem de akıllı şehir / afet bilişimi bütçesine sahiptir.
2. **2. Aşama — Ulusal Kamu Yaygınlaşması:** Pilot doğrulama ve Türkiye şebeke kalibrasyonu sonrasında AFAD (AYDES), MGM ve DSİ (TEUS/TATUS) sistemlerine tamamlayıcı veri katmanı (API) olarak entegrasyon.
3. **3. Aşama — İkincil Özel Sektör Pazarı (B2B):** Sel hasarlarını azaltmak ve bölgesel risk fiyatlaması yapmak isteyen **sigorta şirketleri**, selden etkilenebilecek **Organize Sanayi Bölgeleri (OSB)**, lojistik filoları ve enerji/altyapı işletmecileri.

---

## 4. İş Modeli Taslağı

### 4.1. Neden B2G / B2B SaaS? (B2C Yerine Bilinçli Tercih)
- **Seçilen Model (B2G / B2B SaaS — Bulut Yazılım Aboneliği ve API):** SelSinyal, Turkcell iş birliğiyle belediyelere, su idarelerine ve kurumsal müşterilere harita tabanlı web paneli ve veri API'si olarak sunulur.
- **Neden B2C (Vatandaşa Ücretli Uygulama) Seçilmedi?** Afet erken uyarısında vatandaşlardan abonelik ücreti istemek veya reklam göstermek toplumsal güven ve etik açısından uygun değildir. Ayrıca AFAD (Hayati Uyarı Bildirimi) ve MGM (MeteoUyarı) halka ücretsiz resmî uyarı sağlamaktadır. Vatandaşa ulaşım, ücretli bireysel uygulama yerine yetkili kamu kurumları (belediye/AFAD) üzerinden dolaylı ve ücretsiz olmalıdır.

### 4.2. İş Modeli Bileşenleri (Yol Haritası Taslağı)

| Bileşen | SelSinyal Tasarımı |
| :--- | :--- |
| **Değer Önerisi** | Yeni saha sensörü yatırımı gerektirmeden, mevcut baz istasyonu mikrodalga sinyalleri ve coğrafi verilerle mahalle/nokta ölçeğinde yerel sel riski görünürlüğü ve operasyonel karar desteği. |
| **Stratejik Veri Ortağı (Turkcell)** | Kişisel abone verisi içermeyen, yalnızca şebeke düzeyi mikrodalga bağlantı zayıflama kayıtlarını (CML) güvenli/anonimleştirilmiş biçimde analiz katmanına sağlar. Turkcell için kamu yararı, ESG/sürdürülebilirlik değeri ve yeni bir kurumsal veri servisi (B2G/B2B) doğar; uzun vadede şebeke kesinti riski izleme kabiliyeti de eklenebilir. |
| **Gelir Akışları (Planlanan)** | 1) **B2G Yıllık Kurumsal Abonelik (SaaS):** Belediyeler ve su idareleri için izlenen alan/ilçe kapsamına göre yıllık lisans ve panel kullanımı.<br>2) **B2B API Aboneliği:** Sigorta, OSB ve lojistik kurumlarına bölgesel sel riski skoru ve tarihsel risk analizi API erişimi.<br>3) **Turkcell İş Birliği Modeli:** Gelir paylaşımı veya Turkcell Kurumsal Dijital Servisler portföyü kapsamında konumlanma. |
| **Temel Maliyet Kalemleri** | **Saha donanım/sensör maliyeti: Yok (0 TL).** Ana giderler: bulut sunucu ve veri işleme altyapısı, coğrafi/uydu veri güncellemeleri, yazılım geliştirme/kalibrasyon ve kurumsal teknik destek ekibi. |
| **Temel Riskler ve Önlemler** | - *Şebeke verisine erişim riski:* 15 Ocak prototipinde açık OpenMRG verisiyle teknik geçerlilik kanıtlandı; Türkiye geçişi Turkcell ile gizlilik/KVKK uyumlu anonim veri protokolüne bağlanacaktır.<br>- *Yerel iklim kalibrasyonu:* Türkiye'nin farklı frekans bantları ve yağış rejimleri (kar/dolu dahil) için MGM yer istasyonlarıyla bölgesel kalibrasyon planlanır.<br>- *Yanlış alarm sorumluluğu:* Sistem resmî meteoroloji/tahliye emri yerine geçmeyen bir **karar destek aracı** olarak konumlandırılır. |

---

## 5. Kaynakça

1. **Google Research:** *Google Flood Hub* (küresel kapsama, Türkiye desteği, Flood Forecasting API), `research.google` / `sites.research.google/floods`.
2. **Tomorrow.io (eski adıyla ClimaCell):** Ticari mikrodalga bağlantılarıyla yağış ölçümü kökeni ve hava istihbaratı platformu dokümantasyonu.
3. **Ericsson & EU COST Action OpenSense:** *MINI-LINK Weather Monitoring* ve *OpenSense* ticari mikrodalga bağlantılarından fırsatçı yağış algılama bilimsel ağı (`opensenseaction.eu`).
4. **T.C. İçişleri Bakanlığı (2024):** Türkiye yerel yönetim istatistikleri (30 Büyükşehir, 51 İl, 519 Büyükşehir İlçe, 403 İlçe, 390 Belde — toplam 1.393 belediye).
5. **DSİ & Tarım ve Orman Bakanlığı (SYGM):** *TEUS (Taşkın Erken Uyarı Sistemi)* ve *TATUS (Ulusal Taşkın Tahmini ve Erken Uyarı Sistemi)* bilgilendirmeleri ile Türkiye'deki yerli IoT sensör uygulamaları.
6. **SelSinyal Proje İçi Belgeler:** [PROBLEM_VE_IHTIYAC_ANALIZI.md](PROBLEM_VE_IHTIYAC_ANALIZI.md), [YAGIS_MODULU_TEKNIK_RAPORU.md](../technical/YAGIS_MODULU_TEKNIK_RAPORU.md).
