# Göteborg sel riski ve sistem entegrasyonu

**15 Aralık 2026 · Eren Köse · İlk entegrasyon raporu**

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
