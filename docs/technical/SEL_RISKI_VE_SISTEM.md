# Göteborg sel riski ve sistem entegrasyonu

**15 Aralık 2026 · Eren Köse · 20 Aralık teslimi için teknik rapor**

Göteborg’da 10 mikrodalga bağlantısının 48 saatlik yağış tahminlerini arazi özellikleriyle eşleştirdik. Sistemin aynı girdilerle aynı sonuçları ürettiğini sınadık. Kullanılan ağırlıklar ve sınıf eşikleri gösterim amaçlıdır. Gözlenmiş taşkın etiketleri bulunmadığından sel tahmin doğruluğunu veya yanlış alarm oranını bilmiyoruz.

## Kaynak ve kapsam

| Girdi | Sürüm | Kontrol |
|---|---|---|
| [Yağış tahmini](../../data/processed/yagis_cikti_son.csv) | main · `adaf7b9` · OpenMRG v2 | 25 Temmuz 2015 00.00 – 26 Temmuz 2015 23.45 UTC. Bağlantı başına 192 adet 15 dakikalık ortalama şiddet. |
| [Arazi](../../data/processed/arazi_tablosu_son.csv) | feat/terrain-data · `67025aa` | 10 benzersiz kimlik, aynı WGS 84 orta noktaları. EU-DEM, SoilGrids ve Sentinel-2. |
| [Risk çıktısı](../../data/processed/risk_cikti_son.csv) | Yerel · `demo-v1.1` | 1.920 ayrı nokta-zaman çifti. Her satırın yağış değeri son girdiyle aynı. |

[Yağış kaynak kaydı](../../data/raw/openmrg/KAYNAK.md) ve [arazi kaynak kaydı](../../data/raw/terrain/KAYNAK.md) ayrıntılı yöntem ve veri kökenini açıklar. 15 Aralık’ta ham OpenMRG alt kümesini kontrol için yeniden indirdik. Arazi servislerinden yeniden ölçüm almadık.

Yağış hattın tamamını temsil ederken arazi değeri orta noktaya atanır. On konumun hepsi kentsel olduğundan örtü katkısı tümünde aynı. İki konumda toprak kendi pikselinden, yedisinde 400 m uzaklıktan, CML_10010’da 1.400 m uzaklıktan alınmış. Kaynak kaydında arazi örtüsü katmanının gözlem yılı belirtilmiyor. Temmuz 2015’le zamansal uyumu ayrıca teyit edilmeli.

## Yağış kontrolü

İkinci kişinin [yağış modülünde](../../src/rainfall/pipeline.py) seçili 10 bağlantı için `process_link` fonksiyonunu nedensel modda çalıştırdık. İşlenmiş bir dakikalık `rain_mm_h` serisini 15 dakikalık dilimlerde, son sıfır doldurma işleminden önce sayıp ortaladık. Her dilimde 15 kullanılabilir dakika vardı. İki ondalığa yuvarlanan 1.920 ortalamanın tamamı son yağış CSV’siyle eşleşti. Kısa kesintiler daha önceki işlem adımında ileri taşınabildiğinden bu kontrol ham sinyalin kesintisiz olduğunu göstermez.

[Yağış raporundaki](YAGIS_MODULU_TEKNIK_RAPORU.md) ortalama mutlak hata yaklaşık 0,32 mm/saat. Denetimde yağmur ölçerin 15 dakikalık miktarını 4 ile çarparak aynı birime dönüştürdük. Bağlantı başına mutlak hataların ortalaması da iki ondalıkta 0,32 mm/saat çıktı. Başvuruda bu değer yalnızca yağış şiddeti karşılaştırması için kullanılabilir. “Sahte alarm riski giderildi” sonucunu sınayacak taşkın gözlemi mevcut veride yok.

## Eşleştirme ve hesap

1. CSV okuyucu alanları, sayıları, tarihleri ve tekrarları denetler. `istasyon_adi` ve `nokta_adi` birebir aynı olmalı. Enlem ve boylam sayısal olarak eşit olmalı.
2. Göteborg modunda sabit 10 CML kimliği ve beklenen 192 zaman kontrol edilir. Tüm bağlantılarda bir aralık kaybolsa bile işlem hata verir. Genel yüklemede yalnızca dosyalarda bildirilen zamanlardaki nokta kapsamı denetlenir.
3. [Puanlama tablosu](DEMO_YONTEMI.md) beş katkıyı toplar. Yağış sıfırsa demo puanı sıfırlanır. Yuvarlanmamış puan 35’in altında düşük, 35 dahil 65’in altında orta, 65 ve üzeri yüksek sınıfındadır.
4. Panel ile dört sütunlu CSV aynı hesap sonucunu kullanır. Harita koordinatları arazi kaydından gelir. Yüksek sınıfta konum ve örnek metin ekranda görünür. Harici bildirim gönderilmez.

## Bulgular ve gösterim

Aynı 10 noktalı arazi tablosunu ve sabit demo kurallarını iki yağış sürümüne uyguladık. Sayılar nokta-zaman kaydı adedidir.

| Yağış girdisi | Pozitif yağış | Düşük | Orta | Yüksek |
|---|---:|---:|---:|---:|
| Kaba v1 | 717 | 1.629 | 286 | 5 |
| Son v2 | 540 | 1.754 | 163 | 3 |

Yüksek sınıfın beşten üçe inmesi girdiye duyarlılığı gösterir. Doğru veya hatalı uyarı sayısı için bağımsız olay verisi gerekir.

| Zaman (UTC) | Bağlantı | Yağış (mm/saat) | Demo puanı | Beklenen ekran |
|---|---|---:|---:|---|
| 25 Temmuz 00.00 | Tümü | 0 | 0 | Yüksek uyarı yok |
| 26 Temmuz 03.15 | CML_10116 | 38,72 | 76,02 | Örnek uyarı |
| 26 Temmuz 03.30 | CML_10010 | 30,00 | 69,72 | Örnek uyarı |
| 26 Temmuz 03.45 | CML_10099 | 36,07 | 72,63 | Örnek uyarı |

İlk beş arazi kimliğine göre açıkça süzülen kaba yağışla 960 satır işlendi. Son yağış sabit tutularak 5 ve 10 noktalı tablolarda karşılaştırılan ortak 960 kaydın puan ve sınıfları aynı kaldı. İki örneklem de en düşük ve en yüksek rakımları içeriyor. Başka bir nokta seçimi yükseklik puanlarını değiştirebilir.

### Modeli gözden geçirme gerekçesi

CML_10064’te arazi bileşenleri tek başına 35 puanı geçiyor. Yağışın 0’dan 0,01 mm/saate çıkması sıfırlama kuralını kaldırıyor ve puanı 35,30’a taşıyor. Son seride 1 mm/saat altı 64 kayıt orta sınıfta. Bu davranışın arazi varsayımından kaynaklandığını başvuruda açıklamak gerekiyor.

Diğer tüm kurallar sabitken orta sınıfın alt sınırını 30, 35 ve 40 olarak denediğimizde en az orta sınıftaki kayıt sayısı sırasıyla 363, 166 ve 32 oldu. Yüksek eşik 60, 65 ve 70 için yüksek kayıt sayıları 3, 3 ve 2 oldu. Bu bir duyarlılık denemesidir. Uygulamadaki eşikleri değiştirmedik.

## Yeniden üretme

Depo kökünde sanal ortam etkinleştirildikten sonra

```bash
python -m src.integration.pipeline --goteborg --bundle outputs/analyses/goteborg_analiz.zip
python -m unittest discover -s tests
python -m streamlit run app.py
```

ZIP içindeki Python çekirdeğini ayrı klasörde ek paketler kapalıyken çalıştırdık. Elde edilen CSV yerel risk çıktısıyla bayt düzeyinde aynıydı. Paket kaynak CSV’lerden başlar. Ham sinyalden yağış üretimi ikinci kişinin modülündedir.

## 20 Aralık sürüm adayı ve yöntem kararı

Harita, örnek uyarı ve dört sütunlu ekip teslimi aynı v1.1 sonuçlarını kullanıyor. Bir saatlik karşılaştırma, v2 adıyla ayrı bir deneydir. Bu adlandırma Süleyman’ın yağış v2 sürümünden bağımsızdır. Başlangıçtaki 30 satırı her iki yöntemden de çıkardığımızda 1.890 kaydı karşılaştırabiliyoruz.

### Dayanak ve sınırlar

- [Andersson ve arkadaşları, 2022](https://essd.copernicus.org/articles/14/5411/2022/) Göteborg’daki bağlantı, radar ve ölçer verilerinin yağış hesabında nasıl kullanılabildiğini açıklıyor. Pilot, bu arşivin iki günlük alt kümesini kullanıyor.
- [ITU-R P.838-3](https://www.itu.int/rec/R-REC-P.838-3-200503-I/en) yağış şiddeti ile özgül sinyal zayıflaması arasındaki bağıntıyı veriyor. Sinyal ekibi katsayıları yağış hesabında kullanıyor.
- [NWS, Flash Flood Guidance](https://www.weather.gov/lmrfc/obsfcst_flashfloodguidance) farklı sürelerde yağış birikimini, toprak nemini ve akım koşullarını birlikte ele alıyor. Buradan hareketle kısa ve uzun süreli etkileri ayrı inceledik. Bizde güncel nem, dere akımı ve havza sınırı yok. Bu kaynaklar 35 ve 65 puanlarını ya da deneydeki 12,5 mm seçimini doğrulamıyor.

### Son bir saat nasıl hesaplanıyor?

Her hattın CSV zamanı bir aralığın **başlangıcıdır**. Örneğin 26 Temmuz 03.15 etiketli değer 03.15–03.30 UTC aralığını kapsar. Deney bu aralığın bitişinde değerlendirilebilir. Gelecekteki bir aralık kullanılmaz. 02.30, 02.45, 03.00 ve 03.15 etiketli şiddetler 0,29, 12,59, 3,81 ve 38,72 mm/saat ise CML_10116 toplamı (0,29 + 12,59 + 3,81 + 38,72) × 0,25 saat = **13,8525 mm** olur.

[Deney kodu](../../src/flood_risk/accumulation.py) her bağlantı için dört ardışık çeyrek saati ayrı tutar. Zaman atlamasında pencere sıfırlanır. Geçmiş eksikken birikim, çarpan, puan ve sınıf boş kalır. Pilotun kendisinde eksik zaman satırı daha erken, girdi denetiminde reddedilir. Kaynakta önceden sıfırla doldurulmuş bir değeri CSV’den tek başına ayırmak mümkün değildir.

Yağış puanı ve arazi bileşenleri [v1.1 tablosundaki](DEMO_YONTEMI.md) gibidir. Deneyin tek değişikliği, arazi puanını aniden devreye sokan sıfır kuralını sürekli bir çarpanla değiştirmektir.

- A, son dört aralığın toplam yağışı (mm). T, dört arazi bileşeninin toplamı.
- Deney puanı = yağış puanı + T × min(1, A / 12,5 mm).
- 12,5 mm, v1.1 yağış ölçeğinin üst ucu olan 50 mm/saatin 15 dakikadaki karşılığıdır. Mevcut ölçeği sabit tutarak kuralın etkisini incelemek için seçildi. Bölgeye ait taşkın eşiği olarak kullanılmaz.
- Aynı şiddet hem doğrudan hem birikim içinde yer alır. Bu iki katkı bağımsız değildir. Son saatten eski yağış, toprağın gerçek doygunluğu ve drenaj kapasitesi hesaba katılmaz.

### Aynı 1.890 kayıtla karşılaştırma

| Harita v1.1 ↓ / Deney v2 → | Düşük | Orta | Yüksek | Toplam |
|---|---:|---:|---:|---:|
| Düşük | 1.724 | 0 | 0 | 1.724 |
| Orta | 154 | 9 | 0 | 163 |
| Yüksek | 0 | 1 | 2 | 3 |
| Toplam | 1.878 | 10 | 2 | 1.890 |

155 sınıf değişiminin tümü aşağı yönlü. Özellikle 26 Temmuz 03.30’da CML_10010, 9,68 mm birikimle 69,72’den 62,11’e iniyor. Kısa süreli yoğun yağışların etkisini fazla bastırma ihtimali var. Bu nedenle v2 yalnızca inceleme ekranında ve ayrıntılı veride tutuldu.

| Durum | v1.1 | v2 | Yorum |
|---|---|---|---|
| 25 Temmuz 16.15 · CML_10064 · 0,01 mm/saat | 35,30 · orta | 0,02 · düşük | 0,0025 mm birikimde arazi katkısı çok küçük. |
| 26 Temmuz 03.15 · CML_10116 · 38,72 mm/saat | 76,02 · yüksek | 76,02 · yüksek | Tam arazi katkısı. |
| 26 Temmuz 04.15 · CML_10010 · 0 mm/saat | 0 · düşük | 23,08 · düşük | Son saatteki 8,555 mm puanda hâlâ görülür. |

1 mm/saat altındaki 64 orta kaydın 39’u CML_10064, 14’ü CML_10050, 11’i CML_10227’de. Deneyde bu 64 kayıt da düşük sınıfa geçiyor. Bu kayıtlara yanlış alarm etiketi veremeyiz. Aynı şekilde son aralığı sıfır, birikimi pozitif 276 kayıt geçmişi incelemenin yararını gösterir.

### Arazi belirsizliği ve karar ölçütü

Yalnız komşu toprak pikseli kullanılan sekiz noktanın türünü değiştirip diğer girdileri sabit tuttuk. Hepsini tın varsaymak v1.1’de 54 kaydın, kumlu tın varsaymak 79 kaydın sınıfını değiştirdi. Bunlar uç senaryolardır. Gerçek toprak sınıfları için bağımsız ölçüm gerekir. [Sınır ve duyarlılık testleri](../../tests/test_accumulation.py) hesabı tekrarlar.

Yeni yönteme geçiş için farklı yağış olaylarını kapsayan, konumu ve saati bilinen taşkın ve taşkınsız gözlemler gerekir. Katsayıları seçtiğimiz olayları doğrulama kümesinden ayrı tutmalıyız. İki yöntemde kaçırılan olay sayısını, yanlış alarmı ve olay zamanına göre gecikmeyi aynı örneklerde karşılaştırıp kurum uzmanıyla değerlendireceğiz.

### Kullanım, veri sınırları ve tekrar üretim

[Çalışan panelden görüntüler](../../outputs/screenshots/README.md) · [Sistem şeması](../architecture/README.md) · [Teslim özeti](../TESLIM_20_ARALIK.md)

Pilotun girdileri yereldir. Harita altlığı ve kütüphane kaynakları dış ağ isteği oluşturabilir. Analiz ZIP’i yüklenen özgün dosyaları da taşır. Kişisel veya kurum içi veriyle paylaşılmamalıdır. Panelin yayına açılması, yetkilendirme, saklama ve ağ erişim politikalarının ayrıca tasarlanmasını gerektirir. Prototip ekran dışına bildirim göndermez.

Analiz paketinin 1.1 şemasında risk_ayrintilari.csv sonuna Göteborg için dört alan eklenir. Bunlar birikim_60dk_mm, arazi_carpani_v2, puan_v2 ve sinif_v2 alanlarıdır. Ayrıntı dosyası puanı sınıflandırma öncesi hassasiyette saklar. Yüklenen rastgele CSV’ler için otomatik olarak 15 dakika varsayılmaz. Yeniden üretim komutu ZIP’in README dosyasındadır.
