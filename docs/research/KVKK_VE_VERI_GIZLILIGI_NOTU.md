# SelSinyal — KVKK ve Kişisel Verilerin Korunması Kısa Notu

> **Sorumlu:** 1. Kişi (Araştırma, Veri ve Başvuru Sorumlusu) | **Tarih:** 2026-12-15  
> **Proje Planı Referansı:** [PROJE_PLANI_VE_KURALLAR.md](../PROJE_PLANI_VE_KURALLAR.md)

SelSinyal, **6698 sayılı Kişisel Verilerin Korunması Kanunu (KVKK)** ilkeleriyle uyumlu, *"tasarım gereği mahremiyet" (Privacy by Design)* yaklaşımını esas alır. Projenin hem 15 Ocak gösterim prototipi hem de uzun vadeli Türkiye/Turkcell yol haritası açısından temel gizlilik esasları aşağıdaki **6 maddede** özetlenmiştir:

1. **Kişisel Veri İşlenmemesi (Tasarım Gereği Mahremiyet — KVKK m. 3):**  
   SelSinyal'in yağış tahmininde kullandığı ticari mikrodalga bağlantısı (*CML*) verisi, yalnızca iki baz istasyonu kulesi arasındaki fiziksel radyo sinyal zayıflaması (`TSL` ve `RSL`, dB) ölçümlerinden ibarettir. Bu veriler hiçbir abonenin kimliğini, telefon numarasını, çağrı/mesaj/internet trafiğini veya bireysel konumunu içermez; dolayısıyla 6698 sayılı KVKK Madde 3 kapsamında **kişisel veri niteliği taşımaz**.

2. **15 Ocak Prototipinin Açık Veri Kapsamı:**  
   15 Ocak gösterim prototipinde yalnızca herkese açık lisanslı bilimsel veri setleri kullanılmaktadır: OpenMRG mikrodalga/yağış verisi (`CC BY-SA 4.0`), Copernicus EU-DEM 25m, ISRIC SoilGrids v2.0 (`CC BY 4.0`) ve Sentinel-2 10m Land Cover (`CC BY 4.0`). Prototipte gerçek vatandaş verisi veya canlı operatör şebeke verisi işlenmemektedir.

3. **Veri Minimizasyonu ve Amaçla Sınırlılık (KVKK m. 4):**  
   Kanunun 4. maddesindeki *"belirli, açık ve meşru amaçlar için işlenme"* ve *"amaçla bağlantılı, sınırlı ve ölçülü olma"* ilkeleri doğrultusunda sistem yalnızca sel riski hesabı için zorunlu asgari teknik parametreleri (yağış şiddeti, yükseklik, eğim, toprak türü, arazi örtüsü) işler; amaç dışı hiçbir veri toplanmaz.

4. **Kritik Altyapı Gizliliği ve Bölgesel Toplulaştırma (Yol Haritası):**  
   Türkiye'ye uyarlama ve Turkcell şebeke verisi entegrasyonu aşamasında, baz istasyonlarının kesin fiziksel konumları ve şebeke topolojisi ticari gizlilik ve kritik haberleşme altyapısı güvenliği açısından hassas kabul edilir. Dış kurum panellerine ham kule koordinatı veya ham şebeke kaydı yerine, yalnızca mahalle/ızgara bazlı toplulaştırılmış risk seviyeleri (`düşük` / `orta` / `yüksek`) aktarılır.

5. **Canlı Vatandaş Uyarısında KVKK Uyumu (Yol Haritası — KVKK m. 3/1-b, m. 12, m. 28/1-b):**  
   15 Ocak prototipinde gerçek kullanıcılara SMS veya mobil bildirim gönderimi bulunmamaktadır (yalnızca ekranda uyarı demosu yer alır). Yol haritasında halka canlı uyarı dağıtımı eklendiğinde, bireysel abone verisi toplamayan **AFAD Hayati Uyarı Bildirimi (hücresel yayın / *Cell Broadcast*)** gibi yetkili kamu kanalları önceliklendirilir. Bireysel uygulama veya SMS bildirimi gerekirse açık aydınlatma ve rıza mekanizması, geri döndürülemez anonimleştirme (KVKK m. 3/1-b, m. 28/1-b) ve Madde 12 kapsamındaki teknik/idari veri güvenliği tedbirleri (erişim kontrolü, şifreleme, kayıt saklama süresi sınırlaması) uygulanır.

6. **Uzman Görüşmeleri ve Yarışma Gizliliği:**  
   Ocak ayında gerçekleştirilecek uzman görüşmelerinde katılımcıların açık onayı olmadan kişisel kimlik bilgileri, iletişim kayıtları veya ses/görüntü kayıtları paylaşılmaz; raporlamada yalnızca onaylı unvan/kurum veya anonimleştirilmiş geri bildirim özetleri kullanılır. Yarışma değerlendirme süreci tamamlanmadan proje çıktıları herkese açık mecralarda yayınlanmaz.

---

## Kaynakça
- **6698 sayılı Kişisel Verilerin Korunması Kanunu (KVKK):** Madde 3 (Tanımlar — kişisel veri ve anonim hâle getirme), Madde 4 (Genel ilkeler), Madde 12 (Veri güvenliğine ilişkin yükümlülükler) ve Madde 28/1-(b) (İstisnalar), `mevzuat.gov.tr` / `kvkk.gov.tr`.
- **SelSinyal Proje İçi Belgeler:** [PROJE_PLANI_VE_KURALLAR.md](../PROJE_PLANI_VE_KURALLAR.md), [data/raw/openmrg/KAYNAK.md](../../data/raw/openmrg/KAYNAK.md), [data/raw/terrain/KAYNAK.md](../../data/raw/terrain/KAYNAK.md).
