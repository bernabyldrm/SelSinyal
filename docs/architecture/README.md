# Göteborg pilotunun sistem mimarisi

[Draw.io kaynağını aç](selsinyal.drawio) · [PNG çıktısı](selsinyal.png) · [Veri formatları](../technical/VERI_FORMATLARI.md)

![SelSinyal sisteminin veri akışı](selsinyal.png)

Bağlantı kimliği ve orta nokta koordinatları iki girdide de bulunur. Harita konumunu arazi tablosundan alır. Yağış değeri tüm hattın tahminidir. Aynı Python hesabı hem paneli hem dört sütunlu CSV dosyasını besler.

Ana akış v1.1 sınıflarını kullanır. Deney v2, seçili noktanın bir saatlik yağış birikimini ve karşılaştırma puanını üretir. Yetersiz geçmişte bu alanlar boş kalır. Kullanıcı iki yöntemi panelde veya analiz ZIP’i içindeki ayrıntılı tabloda inceleyebilir.

Şema 1.500 × 900 birimlik tek sayfadır. PNG, aynı XML hücreleri ve bağlantı noktaları kullanılarak 3.000 × 1.800 piksel boyutunda oluşturuldu. Düzenlemek için kaynak dosyasını draw.io ile açın. Değişiklikten sonra PNG’yi de yenileyin.
