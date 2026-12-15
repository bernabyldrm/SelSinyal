# SelSinyal · Sel riski, harita ve sistem yol haritası

**Eren Köse · 3. kişi · 15 Aralık 2026**

**Kararımız mevcut prototipi geliştirmek.** CSV okuyucu, kimlikle eşleştirme, harita, uyarı, puan dökümü, zaman grafikleri, analiz paketi ve testler kullanılabilir. Göteborg için son iki tabloyu birlikte açan akışı kurduk. Puanlama yöntemini ayrı değerlendireceğiz. Böylece veri sürümü ile model değişikliğinin sonuçlarını birbirinden ayırabiliriz.

20 Aralık’ta ekipten bir kişi temiz kurulumla paneli açabilmeli, Göteborg’daki bir noktayı CSV’den haritaya kadar izleyebilmeli ve aynı çıktıyı yeniden üretebilmeli.

**15 Aralık güncellemesi** · İlk sürüm PR #8’de. 20 Aralık için [yerel teslim adayı ve kapanış listesi](TESLIM_20_ARALIK.md) hazır. 52 test geçti. Altı adımın yerel çıktıları tamamlandı. Yeni dalın GitHub’a yüklenmesi, ekip incelemesi ve ortak kod dondurma kararı bekleniyor.

## Karşılaştırma

İlk Word belgesinin geçici kopyasına bu incelemede erişemedik. Rol ve başvuru kapsamını daha önce belgeden çıkardığımız metinle [depodaki görev dağılımını](PROJE_PLANI_VE_KURALLAR.md) karşılaştırarak belirledik.

| Kaynak | İncelemede gördüğümüz durum | Bizim işimize etkisi |
|---|---|---|
| Başvuru formu ve haftalık plan | Üçüncü kişi risk hesabı, entegrasyon, panel, uyarı demosu, teknik rapor, mimari, görseller ve 5. bölümden sorumlu. | Bölüm 5 en fazla 3.000 karakter. Hesap ve arayüz kadar teslim kanıtlarını da planla. |
| İlk ZIP · `94cf9bd` · 17 dosya | Plan ve klasör yapısı | İlk gösterim için ürettiğimiz 5 noktalı simülasyonu regresyon testi olarak koru. |
| İkinci ZIP · `67a67a1` · 26 dosya | Yağış v1, ilk grafik ve kaba CSV eklendi. | Önceki panel Göteborg’da yalnızca kaba yağış gösteriyordu. |
| Son ZIP ve GitHub main · `adaf7b9` · 30 dosya | Yağış kodu ve testleri değişti. Son CSV, doğrulama grafiği, yağış raporu ve kesinti notu eklendi. | 30 dosya Git sürümüyle birebir eşleşti. Ana girdimiz son CSV. Kaba sürümü karşılaştırma için koru. |
| GitHub `feat/terrain-data` · `67025aa` | 5 ve 10 noktalı tablolar, [kaynak bilgisi](../data/raw/terrain/KAYNAK.md), güncel şema ve testler mevcut. | Main’e henüz girmemiş beş dosyayı yerelde kullandık. Boş şablon bekleme işi kapandı. |
| GitHub `docs/research-docs` · `4804add` | Başvuru taslağında entegrasyon durumu açık. Araştırma ve KVKK notları var. | Berna’ya doğrulanan teknik çıktıları iletmek üzere hazırla. Süleyman’ın yağış metriğini sel başarısı olarak kullanma. |
| Yerel `codex/sel-riski-entegrasyon` | İlk teslim PR #8 ile paylaşıldı. Yeni çalışma dalı `codex/sel-riski-v2`. | Ekip deposunda erişilebilirliği ayrıca kontrol et. Kök klasör güncel çalışma alanı, içteki `SelSinyal-main/` eski kopya. |

## Uygulama sırası ve bitiş ölçütleri

| Adım | Tarih | Üreteceğimiz çıktı | Tamamlanma ölçütü |
|---|---|---|---|
| 1 · Veri ve entegrasyon | 15 Aralık | [Göteborg teknik kontrolü](technical/SEL_RISKI_VE_SISTEM.md), panel, deneysel [risk CSV’si](../data/processed/risk_cikti_son.csv) | 10 orta nokta × 192 zaman. Tekil kimlik ve UTC zamanı, eş koordinatlar, kesintisiz 15 dakika. Dört sütunlu sonuç panel ve paketle aynı. |
| 2 · Risk yöntemini gözden geçirme | 16 Aralık | Karşılaştırmalı yöntem notu ve sınır testleri | Aşağıdaki hassasiyet sorunlarını ölç. Mevcut yöntemi sabit bir referans olarak koru. Alternatifi hangi koşulda kullanacağımızı gerekçelendir. |
| 3 · Harita ve uyarı kontrolü | 17 Aralık | Tekrarlanabilir gösterim senaryosu | Bir yağışsız anı ve yoğun yağış penceresini gez. Renk, konum, saat, puan, neden ve uyarı aynı kaydı göstermeli. Dar ekranda kısalan risk başlıklarını düzelt. Eksik veri kontrollü hata vermeli. |
| 4 · Ekip sürümü | 18 Aralık | Gözden geçirilecek Git değişiklikleri, kurulum ve test özeti | Arazi dalının main’e giriş durumunu tekrar kontrol et. Ekibin dosyalarını mükerrer teslim etme. Temiz kopyada testler geçmeli, ham veriyi indirmeden demo çalışmalı. |
| 5 · Teknik ekler | 19 Aralık | `outputs/screenshots/`, `docs/architecture/selsinyal.drawio` ve `.png` | Harita, nokta gerekçesi ve uyarı ekranı veri sürümüyle etiketli. Şemada koordinatların arazi tablosundan geldiği ve çıktının nasıl üretildiği görülüyor. |
| 6 · Başvuru ve kod dondurma | 20 Aralık | Teknik raporun son hâli, bölüm 5 taslağı, sürüm kaydı | Karakter sınırını ölç. Ekip taslağıyla karşılaştır. Bir ekip üyesi aynı komutlarla aynı CSV’yi üretip paneli açmalı. |

## İkinci adımda incelediğimiz sorular

[Karşılaştırma sonuçları](technical/SEL_RISKI_VE_SISTEM.md) v1.1’in gösterimde tutulma nedenini ve birikim deneyini açıklar.

1. **Çok düşük yağışta ne oluyor?** Mevcut yöntemde 1 mm/saat altındaki 64 kayıt orta sınıfta. `CML_10064` için 0,01 mm/saat bile 35,30 puan veriyor. Yağış sıfırdan pozitif değere geçtiğinde arazi puanının tamamı devreye giriyor. Sabit arazide yağışın etkisini ve aynı yağışta arazi farkını ayrı test et.
2. **Hangi arazi bilgisi ayrım sağlıyor?** 10 konumun hepsi kentsel. Sekiz konumda toprak için komşu piksel kullanıldı. Yükseklik puanı tablo sınırlarına bağlı. Beş ve on noktalı çalışmada ortak kayıtları ve toprak varsayımının etkisini karşılaştır.
3. **Zamanı nasıl kullanmalıyız?** 15 dakikalık ortalama şiddetleri doğrudan toplama. Tam dört ardışık aralıktan bir saatlik toplamı mm olarak hesaplamayı dene. Eksik geçmişi boş göster. İlk etabı gözlenmiş olaylarla sınamadan yeni bir alarm eşiğini doğrulanmış sayma.
4. **Hangi sonucu savunabiliriz?** Eşik değişiminde kaç kaydın sınıf değiştirdiğini göster. Sel gözlemi yokken doğru alarm oranı veya yanlış alarm azalması çıkarma. Örnek uyarı elde etmek için eşikleri ayarlama.

## Teslim ve sorumluluklar

- **Berna** arazi ve başvuru koordinasyonundan sorumlu. Arazi dosyalarının hangi sürümle ekibe gideceğini ve toprak vekillerini kaynak kaydıyla karşılaştır.
- **Süleyman** yağış hesabı ve yağmur ölçer karşılaştırmasından sorumlu. Boş aralığın sıfıra dönüştüğü durumlar için ileride ayrı kalite bilgisi iste. Teknik rapordaki bazı tablo başlıklarında geçen `mm/s` birimini `mm/saat` olarak teyit et.
- **Eren** sistemin girdilerini, çıktısını, ekranlarını, algoritmanın sınırlarını ve çalışma talimatlarını teslim eder. 5. bölümde kullanıcı akışı, bileşenler, veri kaynakları, hata ve insan kontrolü, gizlilik, ölçeklenebilirlik ve teknik bağlantılar yer alır.
- **Kapsam** daralırsa önce görsel eklemeleri ertele. Çalışan risk hesabını, haritayı, örnek uyarıyı, testleri ve ekran görüntülerini koru. Gerçek SMS, canlı şebeke, kesinti ve ileri yağış tahmini mevcut teslim kapsamı dışında.

[Ekibin takvimine](PROJE_PLANI_VE_KURALLAR.md) göre 21 Aralık–8 Ocak sınav arası. 9–10 Ocak 2027’de üç bilgisayarda tekrar çalıştırma, 11–12 Ocak’ta ekran görüntüleri ve form kontrolü, 13 Ocak’ta hedef gönderim, 14–15 Ocak’ta tampon süre var. Günlük teknik sıra bizim çalışma önerimizdir.
