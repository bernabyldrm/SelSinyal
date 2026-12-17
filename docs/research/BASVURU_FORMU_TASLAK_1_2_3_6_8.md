# SelSinyal — Turkcell Yarının Teknoloji Liderleri Başvuru Formu İlk Taslağı (Bölüm 1, 2, 3, 6 ve 8)

> **Sorumlu:** 1. Kişi (Berna Yıldırım — Araştırma, Veri ve Başvuru Sorumlusu) | **Tarih:** 2026-12-15  
> **Not:** Bu belge yalnızca 1. Kişinin sorumluluğundaki bölümlerin ilk taslağını içerir. Bölüm 4 ve 7 (2. Kişi — Süleyman Kara) ile Bölüm 5 (3. Kişi — Eren Köse) ayrı hazırlanacak ve 11–12 Ocak'ta tek belgede birleştirilecektir. Henüz kesinleşmemiş ekip detayları `[Doldurulacak]`, 17–19 Aralık entegrasyon çıktıları ise `[X]` ile işaretlenmiştir.

---

## Proje Başvuru Bilgileri (Üst Künye)

| Alan | Değer |
| :--- | :--- |
| **Proje Adı** | SelSinyal: Mikrodalga Sinyal Zayıflaması ve Coğrafi Veri Tabanlı Yerel Sel Riski İzleme Prototipi |
| **Proje Teması** | `[Form açılır listesinden seçilecek — Örn. Yapay Zekâ ve Veri Analitiği / Sürdürülebilir Teknolojiler]` |
| **Proje Odak Uygulama Alanı** | `[Form açılır listesinden seçilecek — Örn. Afet Yönetimi / Akıllı Şehirler]` |
| **Proje Sahibi / Ekip** | Berna Yıldırım (Ekip Lideri), Süleyman Kara, Eren Köse — Çukurova Üniversitesi |

---

## 1. BÖLÜM: EKİP YAPISI VE YETKİNLİKLER *(Azami 1200 Karakter)*

<!-- START:BOLUM_1 -->
SelSinyal, Çukurova Üniversitesi Bilgisayar Mühendisliği lisans öğrencilerinden oluşan 3 kişilik bir ekiptir:

• Berna Yıldırım (2. Sınıf — Proje Yönetimi, Araştırma ve Veri): Koordinasyon, GitHub yönetimi, açık coğrafi arazi verilerinin hazırlanması, problem/pazar/rakip/iş modeli analizleri, KVKK notu, uzman görüşmeleri ve başvuru yönetimi.
• Süleyman Kara (3. Sınıf — Yağış ve Sinyal Analizi): Açık mikrodalga verilerinin işlenmesi, fiziksel yağış modeli (ITU-R P.838-3), yağmur ölçer doğrulaması ve teknik raporlama.
• Eren Köse (3. Sınıf — Sel Riski, Harita ve Sistem): Sel riski modülü, entegrasyon, harita/uyarı paneli ve sistem mimarisi.

Deneyim ve Yetkinlikler: [Doldurulacak].
Ekipte Eksik Yetkinlikler: [Doldurulacak — örn. hidroloji/meteoroloji ve operatör şebeke verisi deneyimi].
Danışman / Dış Destek: [Doldurulacak — uzman görüşmeleri için e-postalar gönderildi, Ocak görüşmeleri planlanıyor].
Haftalık Zaman Ayrımı: [Doldurulacak — kişi başı saat].
<!-- END:BOLUM_1 -->

---

## 2. BÖLÜM: PROJENİN KISA ÖZETİ *(Azami 1000 Karakter)*

<!-- START:BOLUM_2 -->
SelSinyal, Türkiye'de en sık görülen meteorolojik afet olan ani şiddetli yağış ve yerel sellere karşı, ek saha sensörü kurmadan yerel sel riski üreten veri odaklı bir izleme ve erken uyarı prototipidir. Temel hedef kullanıcılarımız belediyeler, AKOM'lar ve su-kanalizasyon idareleridir; vatandaşlar yetkili kurumlar üzerinden dolaylı fayda sağlar.

Sistem, baz istasyonları arasındaki ticari mikrodalga bağlantılarının (CML) yağmurdaki sinyal zayıflamasından Python ve ITU-R P.838-3 modeliyle yağış şiddetini (mm/saat) hesaplar. Bu çıktı, EU-DEM, SoilGrids ve Sentinel-2 verilerinden çıkarılan yükseklik, eğim, toprak ve arazi örtüsüyle birleştirilerek nokta bazlı risk (düşük/orta/yüksek) üretilir ve harita panelinde uyarı demosuyla sunulur.

Mevcut aşamada yöntem açık OpenMRG (Göteborg) verisiyle doğrulanmış (MAE=0,32 mm/saat, r=0,83), arazi verileri tamamlanmıştır; entegrasyon ve panel [X] aşamasındadır.
<!-- END:BOLUM_2 -->

---

## 3. BÖLÜM: PROBLEM, İHTİYAÇ VE HEDEF KULLANICI *(Azami 1800 Karakter)*

<!-- START:BOLUM_3 -->
Türkiye'de ani şiddetli yağışlar ve yerel su baskınları en sık yaşanan meteorolojik afettir. Meteoroloji Genel Müdürlüğü (MGM) raporlarına göre 2024'te kaydedilen 1.257 meteorolojik afetin %35'i, 2023'te ise %39,6'sı (1940'tan bu yana en yüksek sel yılı) şiddetli yağış ve sel kaynaklıdır. 2024 verileri sel olaylarının özellikle Temmuz (%25,6), Mayıs (%16,6) ve Eylül (%12,4) aylarında, kısa sürede dar alanlarda patlayan yerel sağanaklarla yoğunlaştığını göstermektedir.

Bu olaylardan yerel yönetimler, altyapı işletmecileri ve riskli mahallelerdeki vatandaşlar doğrudan etkilenmektedir. Mevcut ulusal altyapı güçlüdür: MGM 1.700'ü aşkın OMGİ ve ~20 radarla MeteoUyarı üzerinden il/ilçe bazlı uyarı yayınlar; DSİ kritik akarsularda TEUS su seviye sensörleriyle taşkın izler; AFAD ise AYDES ve Hayati Uyarı Bildirimi ile kriz koordinasyonu ve duyuru yürütür. Ancak iki kritik boşluk sürmektedir: (1) İki ölçüm istasyonu arasında kalan mahalle/vadilerde ve dağlık radar kör noktalarında yerel sağanaklar geç yakalanabilmekte, her noktaya yeni fiziksel sensör kurmak yüksek maliyet doğurmaktadır. (2) İlçe ölçeğindeki genel yağış uyarısı, yerel eğim, toprak geçirgenliği ve betonlaşmayla birleşen mikro-lokal sel riskini tek başına ayırt etmez.

Projede müşteri ile dolaylı kullanıcı ayrımı nettir: Ödeme yapan birincil müşteri ve operasyonel kullanıcı; saha ekiplerini (vidanjör, itfaiye, trafik) kriz büyümeden doğru noktaya yönlendirmek isteyen belediyeler, AKOM'lar ve su-kanalizasyon idareleridir (B2G). Vatandaşlar ise yetkili kamu kanalları aracılığıyla uyarılacak dolaylı yararlanıcılardır. SelSinyal, MGM/AFAD/DSİ'ye rakip değil, mevcut baz istasyonu sinyalleriyle ek donanım maliyeti olmadan yerel risk katmanı sunan tamamlayıcı bir karar destek aracıdır.
<!-- END:BOLUM_3 -->

---

## 6. BÖLÜM: PAZAR POTANSİYELİ, REKABET VE İŞ MODELİ *(Azami 2400 Karakter)*

<!-- START:BOLUM_6 -->
Hedef sektör kamu afet/su yönetimi (B2G) ve iklim riski analitiğidir (B2B); odak coğrafya Türkiye'dir. Kaynaksız parasal tahmin yerine İçişleri Bakanlığı 2024 resmî verilerine dayalı kurumsal pazar ölçeğimiz:
• TAM: Türkiye'deki 1.393 belediye (30 Büyükşehir, 51 İl, 922 İlçe, 390 Belde), 30 büyükşehir su idaresi (İSKİ, ASKİ vb.) ve merkezi afet kurumları (AFAD, MGM, DSİ).
• SAM: Operasyon aciliyeti ve bütçesi yüksek 30 Büyükşehir Belediyesi (AKOM + Su İdareleri) ile 51 İl Belediyesi (81 ana yerel yönetim).
• SOM: İlk 1-2 yılda pilotla hedeflenen, sel sıklığı yüksek havzalardaki (Karadeniz, Marmara, Akdeniz) 3-5 büyükşehir/il belediyesi. İkincil B2B aşamada sigorta şirketleri, OSB'ler ve lojistik filoları hedeflenir.

Rekabet ve Konumlanma:
• Google Flood Hub (150+ ülke, Türkiye dahil): Küresel yapay zekâ/hidroloji modeliyle güçlüdür; ancak yerel baz istasyonu (CML) sinyallerini ve belediye AKOM'larına özel şebeke tabanlı mikro-yağış katmanını kullanmaz.
• Tomorrow.io (eski ClimaCell): CML yaklaşımının ticari geçerliliğini dünyada kanıtlamıştır; ancak yabancı ve yüksek lisans maliyetli küresel bir servistir.
• Ericsson (MINI-LINK) & AB OpenSense: Telekom Ar-Ge ve bilimsel ağ odaklıdır; yerel arazi verisiyle birleşik belediye sel riski paneli sunmaz.
• Yerli IoT Sensör Firmaları & DSİ TEUS/TATUS: Kurulu noktalarda etkilidir ancak her yeni nokta için cihaz ve saha bakım maliyeti doğurur.
SelSinyal'in üstünlüğü, sıfır ek saha sensörüyle mevcut telekom altyapısını yazılımla değerlendirmesi ve yağışı yerel arazi faktörleriyle birleştirmesidir.

İş Modeli ve Dağıtım: Afet uyarısında vatandaşa ücretli/reklamlı uygulama (B2C) hem etik hem ticari açıdan zayıf olduğundan B2G/B2B SaaS modeli seçilmiştir. Planlanan yapıda Turkcell, kişisel abone verisi içermeyen şebeke düzeyi CML zayıflama kayıtlarını sağlar; SelSinyal belediyelere yıllık bölge bazlı panel aboneliği, B2B müşterilere risk API aboneliği sunar (Turkcell Kurumsal Dijital Servisler kanalı ve gelir paylaşımı). Saha donanım maliyeti yoktur; ana giderler bulut işlem, CBS veri güncelleme ve yazılım/destek ekibidir. İlk müşterilere ulaşım, büyükşehir AKOM'larıyla ücretsiz doğrulama pilotları üzerinden planlanmaktadır.
<!-- END:BOLUM_6 -->

---

## 8. BÖLÜM: YOL HARİTASI VE RİSK YÖNETİMİ *(Azami 1500 Karakter)*

<!-- START:BOLUM_8 -->
İş Paketleri ve Kilometre Taşları:
• Faz 1 — Gösterim Prototipi (7 Aralık – 15 Ocak): OpenMRG (Göteborg) verisiyle yağış modülü ve doğrulama tamamlandı (Süleyman, MAE=0,32 mm/saat, r=0,83); aynı 10 noktanın arazi tablosu ve KVKK/pazar araştırmaları bitti (Berna); risk entegrasyonu, harita/uyarı paneli ve mimari şema 17-20 Aralık'ta dondurulur (Eren). Final dondurması (21 Aralık-8 Ocak) sonrası 9-12 Ocak'ta yeniden çalıştırma testi ve uzman görüşmeleri tamamlanıp 13 Ocak'ta başvuru yapılır. Faz sonu hedefi açık veriyle doğrulanmış prototiptir (TRL 4).
• Faz 2 — Türkiye Pilotu (Yol Haritası, 1-6. Ay): Turkcell ile anonim şebeke verisi protokolü, seçili bir ilde MGM istasyonlarıyla kalibrasyon ve belediye/AKOM pilotu (TRL 6).
• Faz 3 — Yaygınlaştırma (6-12. Ay): 3-5 büyükşehirde B2G SaaS pilotu, AFAD/DSİ API uyumu ve baz istasyonu kesinti riski erken uyarı Ar-Ge'si (TRL 7-8).

Temel Riskler ve Önlemler:
• Veri Erişimi/Yasal: Gerçek Turkcell verisi prototipte OpenMRG ile aşıldı; canlı geçişte yalnızca kişisel veri içermeyen toplulaştırılmış CML verisi işlenir (KVKK uyumlu).
• Teknik/Kalibrasyon: Türkiye'nin farklı iklim/frekans bantları için yerel MGM kalibrasyonu ve kısa link düzeltmesi uygulanır.
• Zaman/Operasyon: Final sınavı riski 20 Aralık erken dondurmasıyla yönetildi; 30-60 dk tahmin ve kesinti tahmini yol haritasına ayrılarak çekirdek prototip korundu.
<!-- END:BOLUM_8 -->
