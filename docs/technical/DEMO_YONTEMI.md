# SelSinyal deneysel puanlama yöntemi

Göteborg pilotunda son yağış tahminleri ve ekip arazi tablosu kullanılır. [Teknik kontrol raporu](SEL_RISKI_VE_SISTEM.md) veri sürümlerini ve sonuçları içerir. Ayrı bir simülasyon modu örnek verilerle çalışır.

## Örnek verinin anlamı

`data/sample/arazi_sahte.csv` beş temsili nokta, `yagis_sahte.csv` aynı noktalarda üç zaman adımı içerir. Tarihler, yağışlar ve arazi özellikleri uydurmadır. İstanbul çevresine düşen koordinatlar yalnızca harita yerleşimini göstermek için seçilmiştir; hiçbir konumun gerçek arazi veya yağış özelliğini temsil etmez ve pilot bölge kararı değildir. Veriler eğitim, kalibrasyon veya bilimsel doğrulama verisi olarak kullanılamaz.

## Eşleştirme ve sınıflar

Yağıştaki `istasyon_adi` ile arazideki `nokta_adi` aynı olmalıdır. Koordinatlar sayısal eşitlikle karşılaştırılır. Göteborg çalışması 10 bağlantı ve 192 zaman adımını gerektirir. Simülasyon ve dışarıdan yüklenen CSV’ler kendi nokta ve zaman kümelerini kullanır.

[Veri sözleşmesindeki](VERI_FORMATLARI.md) kategoriler okunur. `killi_tin`, `siltli_tin`, `su` ve `ciplak_arazi` için mevcut yöntemde ağırlık yoktur. Bu sınıflarda kullanıcıya açıklama gösterilir ve hesap durur. Pilot verisinde bu dört sınıf kullanılmıyor.

UTF-8, virgül ayırıcı, nokta ondalık ayırıcı ve UTC `YYYY-MM-DDTHH:MM:SSZ` beklenir. Kimlikler ASCII harf, rakam, alt çizgi ve tire içerebilir. Boş dosya/alan, yanlış sütun, tekrarlanan kayıt, geçersiz tarih/koordinat, negatif yağış/eğim, sonsuz değer, bilinmeyen sınıf ve eksik eşleşme reddedilir. Her zaman adımında tüm noktaların ölçümü gerekir; eksik değer sıfır yağışa çevrilmez. Negatif deniz seviyesi yüksekliği kabul edilir; yüzde eğim 100 ile sınırlandırılmaz.

## Test amaçlı puanlama

Aşağıdaki katsayılar bir kaynaktan alınmış veya sahada kalibre edilmiş değildir. Yalnızca üç risk rengini ve uyarı akışını sınamak için seçilmiştir. Gerçek veri yüklense de sonuç deneysel kalır.

| Bileşen | Demo kuralı | En fazla puan |
|---|---|---|
| Yağış | `min(yagis_mm_saat / 50, 1) × 60` | 60 |
| Toprak | kum 0, kumlu_tin 3, tin 6, kil 10 | 10 |
| Arazi örtüsü | orman 0, otlak 4, tarim 8, kentsel 15 | 15 |
| Eğim | `max(0, 1 - egim_yuzde / 20) × 10` | 10 |
| Göreli yükseklik | `(tablo_max - yükseklik) / (tablo_max - tablo_min) × 5` | 5 |

Yükseklikler eşitse yükseklik katkısı sıfırdır. Yağış sıfırsa toplam demo puanı sıfırdır. Diğer durumlarda bileşenler toplanır: 35 altı düşük, 35 dahil–65 hariç orta, 65 dahil ve üzeri yüksek. Sınıflandırma yuvarlama öncesinde yapılır. Puan bir olasılık veya yüzde değildir.

`demo-v1.1` sürümünde eşikler değişmedi. `ham_puan` beş bileşenin toplamıdır. Yağış sıfır olduğunda `yagissiz_duzeltme = -ham_puan`, diğer zamanlarda sıfırdır. `siniflandirma_puani` ham toplam ve düzeltmenin toplamıdır. `demo_puani` yalnızca bu sonucun iki ondalığa yuvarlanmış gösterimidir. Böylece katkılar ile nihai puan arasındaki ilişki hem panelde hem ayrıntılı CSV'de izlenebilir. Yuvarlamayla 35.00 görünen bir sayı gerçekte 35'in altındaysa düşük sınıfta kalabilir; gerekçe metni ve yuvarlanmamış değer bunu açıklar.

Yükseklik puanı örnek tablonun kapsamına bağlıdır; tabloya nokta eklemek mevcut puanları değiştirebilir. Düşük eğime puan verilmesi sadece gösterim varsayımıdır; genel bir sel ilişkisi olarak kullanılamaz. Yağış yokken düşük sınıf üretilmesi de gerçek dünyada sel olmayacağı anlamına gelmez. Yağış süresi/birikimi, önceki yağış, havza, akış birikimi, drenaj, akarsu seviyesi, nüfus ve maruziyet modellenmez. Bu yüzden sistem bir sel olasılığı veya taşkın sınırı hesaplamaz.

Risk modelini geliştirmek için WMO'nun [Manual on Flood Forecasting and Warning](https://old.wmo.int/extranet/pages/prog/hwrp/publications/flood_forecasting_warning/WMO%201072_en.pdf) dokümanındaki havza ve yağış-akış yaklaşımı incelenebilir. Bu kaynak burada kullanılan sayısal eşikleri desteklemez. Göteborg için eşiklerin bağımsız olaylarla değerlendirilmesi gerekiyor.

## Birikim deneyi

Ana harita v1.1 ile çalışır. Göteborg panelindeki Puanın oluşumu sekmesi, dört çeyrek saatten hesaplanan ayrı deneyi de gösterir. [Karşılaştırma raporunda](SEL_RISKI_VE_SISTEM.md) formül, tam pencere koşulu, sınıf geçişleri ve sınırlılıklar bulunur. Bu deney dış bildirim üretmez.

## Test ve teslim kapsamı

`python3 -m unittest discover -s tests -v` veri sözleşmesini, bozuk veri senaryolarını, zaman/nokta eşleştirmesini ve demo akışını sınar. Yazılım testlerinin geçmesi model doğruluğu anlamına gelmez. Yağış modülü yağmur ölçerlerle karşılaştırıldı. Sel sınıfları için saha doğrulaması yoktur.

Panel bütün zamanların dört sütunlu standart risk CSV dosyasını indirir. Haritadaki renkler risk sınıfını, daire büyüklüğü yağış şiddetini gösterir. CSV yükleme modunda da deneysel model uyarısı korunur. Gerçek SMS veya dış sisteme bildirim gönderilmez.

## Analizin kaydı ve yeniden üretim

`src/integration/reporting.py`, panelde ve komut satırında aynı analiz paketini oluşturur. ZIP içinde girdilerin orijinal baytları, standart risk çıktısı, ayrıntılı CSV, analiz metaverisi, manifest ve kullanılan hesap çekirdeği bulunur. UTF-8 BOM ve satır sonları girdilerde korunur. Manifest kendi dosyası dışındaki tüm ZIP üyelerinin SHA-256 değerlerini içerir.

`analiz.json` veri türünü, yöntem sürümü ve katsayılarını, oluşturulma zamanını (UTC), girdi ve kod özetlerini, nokta/zaman/kayıt sayılarını, zaman aralığını ve yükseklik referansını kaydeder. `goteborg` depodaki son iki tabloyu, `simulation` örnek senaryoyu, `uploaded_unverified` dışarıdan gelen dosyaları belirtir. Tüm modlarda risk yöntemi deneyseldir.

Paket tüm kayıtları kapsar; panelde seçili nokta veya zamana göre daralmaz. Aynı girdi ve çekirdek kod aynı risk CSV'sini üretir. Oluşturulma zamanı nedeniyle ZIP ve analiz metaverisi farklı çalıştırmalarda farklı olabilir. Paket manifesti değişiklik tespiti sağlar, dijital imza veya bilimsel doğrulama değildir.

Panelde nokta seçimiyle bileşenler ve geçmiş değişir. Tek zamanlı dosyada zaman seçici yerine zaman etiketi görünür. Geçmiş grafikler dosyadaki ölçümler arasındaki değişimi gösterir; ileriye dönük tahmin ve birikimli yağış hesabı değildir.

Testler ayrıca paket içindeki dosyaların özetlerini, örnek dosyaların byte düzeyinde korunmasını, paketten ek bağımlılık olmadan aynı CSV'nin yeniden üretilmesini, eşiklerde yuvarlama davranışını ve yağışsız düzeltmenin toplamını sınar.
