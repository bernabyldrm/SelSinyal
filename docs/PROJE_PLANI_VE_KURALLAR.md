# SelSinyal — Proje Planı, Görev Dağılımı ve Ekip Kuralları

> **Tek Doğruluk Kaynağı Notu:** Bu belge, güncel *başvuru dökümanı ve proje akış ayrıntıları* dokümanını esas alır. Önceki taslaklarla çakışan tüm noktalarda (pilot bölge, 15 Ocak kapsamı, veri formatları, görev sınırları ve takvim) bu belgedeki kurallar geçerlidir.

---

## 1. 15 Ocak Hedefi: Çalışan Gösterim Prototipi

**Turkcell Yarının Teknoloji Liderleri** başvurusu için 15 Ocak'ta elde olması gereken **5 zorunlu çıktı**:

1. **Yağış Modülü (`src/rainfall/`):** Açık mikrodalga bağlantı verisini okuyarak mevcut yağış şiddetini hesaplayan/tahmin eden çıktı üretir.
2. **Sel Riski Modülü (`src/flood_risk/`):** Yağış çıktısını eğim, yükseklik, toprak türü ve arazi örtüsü gibi coğrafi değişkenlerle birleştirerek örnek bölge için risk seviyesi (`düşük` / `orta` / `yüksek`) hesaplar.
3. **Harita ve Panel (`src/dashboard/`):** Örnek bölgeyi haritada gösterir; yağış ve risk seviyelerini renklerle görselleştirir.
4. **Uyarı Demosu:** Risk seviyesi `yüksek` olduğunda ekranda örnek konum ve uyarı metni gösterir.
5. **Teknik Kanıt (`docs/`, `outputs/`):** Kullanılan veriler, yöntem, doğrulama metriği, sınırlılıklar ve ekran görüntüleri belgelenir.

### 15 Ocak'a Yetişmesi Şart Olmayanlar (Yol Haritası)
- Turkcell'in gerçek baz istasyonu verilerine erişim
- Gerçek zamanlı çalışan ulusal sistem
- Doğrulanmış 30–60 dakikalık yağış tahmini
- Gerçek baz istasyonu kesintisi tahmini (15 Ocak için yalnızca *veri yeterliliği notu* yeterlidir)
- AFAD ve belediyelerin canlı sistemleriyle entegrasyon
- Gerçek kullanıcılara SMS veya mobil bildirim gönderimi

> **Ekstra Özellik Kapısı:** 30–60 dk yağış tahmini gibi ek özellikler **yalnızca** 16 Aralık'ta 2. Kişinin ana teslimi (`yagis_cikti_son.csv` ve doğrulama metriği) tamamlandıysa denenir. Çalışırsa forma "deneysel", çalışmazsa "yol haritası" olarak yazılır.

---

## 2. Ekip Görev Dağılımı

### 1. Kişi — Araştırma, Veri ve Başvuru Sorumlusu
- **Sorumlu:** @bernabyldrm
- **Sorumluluklar:**
  - Proje koordinasyonu ve GitHub deposu / kök `README.md` kurulumu
   - Türkiye'deki sel problemi, mevcut sistemler (MGM/AFAD), rakip, pazar ve iş modeli araştırması; problem tanımı, hedef kullanıcılar ve ihtiyaç analizi
  - Coğrafi veri kaynaklarını bulma, indirme ve arazi tablosunu hazırlama (`arazi_tablosu_kaba.csv` → `arazi_tablosu_son.csv`)
  - KVKK ve kişisel verilerin korunmasına ilişkin kısa not (5–6 madde)
  - Başvuru formunun **1, 2, 3, 6 ve 8. bölümleri** ile uzman görüşmesi organizasyonu
  - Diğer iki kişinin raporlarını birleştirme ve başvuruyu gönderme
- **Yapmayacağı işler:** Yağış algoritması teknik raporunu veya sel riski algoritması teknik raporunu yazmak.

### 2. Kişi — Yağış ve Sinyal Analizi Sorumlusu
- **Sorumlu:** @suleyman-kara
- **Sorumluluklar:**
  - OpenMRG (İsveç) ve Hollanda açık mikrodalga veri setlerini inceleme, indirme ve temizleme
  - Sinyal zayıflaması ile yağış ilişkisini analiz etme, kuru/yağmurlu ayrımı ve yağış hesaplama modülünü (`src/rainfall/`) geliştirme
  - Yağmur ölçer verisiyle karşılaştırma yapıp **tek bir doğrulama metriği** (korelasyon veya ortalama hata) üretme
  - Kesinti tahmini için veri yeterliliği notunu yazma (*"bu veriyle yapılır mı / yapılmaz mı"*)
  - Kendi modülünün teknik raporunu ve başvuru formunun **4. (Çözüm & 3 özgün fark)** ve **7. (Geliştirme durumu & testler)** bölümlerini hazırlama
- **Yapmayacağı işler:** Diğer modüllerin teknik raporlarını veya başvuru formunun tamamını yazmak.

### 3. Kişi — Sel Riski, Harita ve Sistem Sorumlusu
- **Sorumlu:** @erenkose4
- **Sorumluluklar:**
  - Coğrafi veriler (eğim, yükseklik, toprak, arazi örtüsü) ile sel riski hesaplama modülünü (`src/flood_risk/`) kodlama
  - Yağış modülü çıktısını risk hesabına bağlama (`src/integration/`)
  - Harita ve gösterge panelini (`src/dashboard/`, örn. Streamlit + Folium) ve yüksek risk uyarı demosunu geliştirme
  - Kendi kodlarını GitHub'a yükleme, sistem düzenini yürütme, `draw.io` sistem mimarisi şemasını ve ekran görüntülerini hazırlama
  - Kendi modülünün teknik raporunu ve başvuru formunun **5. bölümünü (Ürün, teknik altyapı ve uygulanabilirlik)** yazma
- **Yapmayacağı işler:** 1. Kişinin pazar araştırmasını veya 2. Kişinin yağış algoritması raporunu yazmak.

---

## 3. Haftalık Proje Takvimi (7 Aralık – 15 Ocak)

| Hafta | Tarih | Odak |
| :--- | :--- | :--- |
| **Hafta 1** | 7–13 Aralık | Kurulum, açık veri açma, ortak formatların dondurulması, kaba ilk sonuçlar ve sahte veriyle harita iskeleti |
| **Hafta 2** | 14–20 Aralık | Prototipin kodlanması biter, gerçek veri bağlanır, ekran görüntüleri alınır, ilk form taslakları yazılır ve **kod dondurulur** |
| **Hafta 3–5** | 21 Aralık – 8 Ocak | **Tam dondurma / Final sınavları** (proje işi yok) |
| **Hafta 6** | 9–15 Ocak | 9–10 Ocak: yeniden çalıştırma testi (herkes prototipi kendi bilgisayarında sorunsuz çalıştırabildiğini doğrular); 11–12 Ocak: başvuru formu için yenilenmiş son ekran görüntüleri (`outputs/screenshots/`); uzman görüşmeleri, formun sonlandırılması, **13 Ocak Çarşamba gönderim** (14–15 Ocak tampon) |

**Hafta 1 Teslimleri (13 Aralık):** `arazi_tablosu_kaba.csv` (5 nokta, 1. Kişi), `yagis_cikti_kaba.csv` (2. Kişi) ve `risk_cikti_sahte.csv` (3. Kişi). Dosya adları, klasörleri ve şemaları [VERI_FORMATLARI.md](technical/VERI_FORMATLARI.md) içinde tanımlıdır.

### Hafta 2 Kritik Bağlılık Zinciri (14–20 Aralık)
1. **15 Aralık Salı:** 1. Kişi → 3. Kişiye `arazi_tablosu_son.csv` (10 nokta)
2. **16 Aralık Çarşamba:** 2. Kişi → 3. Kişiye `yagis_cikti_son.csv` + doğrulama metriği
3. **17–18 Aralık:** 3. Kişi gerçek yağış + arazi verilerini prototipe bağlar ve `risk_cikti_son.csv` dosyasını üretir
4. **19 Aralık:** 3. Kişi ekran görüntülerini (`outputs/screenshots/`) alır
5. **20 Aralık Pazar:** 3. Kişi `draw.io` sistem mimarisi şemasını (kaynak `.drawio` ve dışa aktarılmış `.png`) `docs/architecture/` altına yükler. Herkes birbirinin form bölümüne göz atar, 30 dk kapanış toplantısı yapılır ve proje 9 Ocak'a kadar dondurulur

> **Orta Hafta Kontrolü (16 Aralık akşamı):** `yagis_cikti_son.csv` gecikirse 3. Kişi kaba dosyayla devam eder; gecikme 1 günü aşarsa aşağıdaki kesme listesi uygulanır.

---

## 4. Gecikme Halinde Kesme Listesi

Zaman yetmezse aşağıdaki sırayla kapsam daraltılır:
1. 30–60 dk tahmin (zaten zorunlu değil)
2. Kesinti tahmini (yalnızca veri yeterliliği notu kalır)
3. Panelin görsel cilası
4. Uzman görüşmesi sayısı (3 yerine 1)

**Asla kesilmeyecekler:** Zayıflamadan yağış hesabı, tek doğrulama metriği, risk seviyesi hesabı, haritada gösterim, uyarı demosu ve ekran görüntüleri.

---

## 5. Ekip Çalışma Kuralları ve Gizlilik

1. **Günlük 2 satır durum:** Hafta içi her akşam gruba *"ne bitti, ne engelliyor"* yazılır.
2. **Aynı gün gecikme bildirimi:** Gecikme olursa aynı gün bildirilir; sessiz kalmak hatadır.
3. **Standart teslim adları:** Tüm dosyalar [VERI_FORMATLARI.md](technical/VERI_FORMATLARI.md) içindeki standart adlarla repoya yüklenir.
4. **Sadece gerçek sonuçlar:** Elde olmayan hiçbir sayı veya sonuç başvuru formuna yazılmaz; yapılmayanlar *"planlanan / yol haritası"* olarak belirtilir.
5. **Uzman görüşmesi kuralı:** Küçük UI/metin değişiklikleri 12 Ocak'a kadar 3. Kişi tarafından yapılır; büyük değişiklikler koda değil forma *"yol haritası / uzman geri bildirimi"* olarak yazılır.
6. **Yarışma gizliliği:** Yarışma kuralları gereği proje değerlendirme süreci tamamlanmadan YouTube veya herkese açık mecralarda paylaşılmaz.
7. **Ham veri kuralı:** `data/raw/` altındaki dosyalar doğrudan değiştirilmez; temizlenmiş çıktılar `data/processed/` altına yazılır.
8. **Veri kaynağı kaydı:** İndirilen her veri setinin kaynağı, lisansı ve indirme tarihi belgelenir. Büyük ham dosyalar `.gitignore` ile takip dışı bırakılır ve indirme bağlantısı dokümante edilir.