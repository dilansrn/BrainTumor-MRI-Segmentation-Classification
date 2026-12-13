# Derin Öğrenme Yöntemleriyle Beyin MR Görüntülerinde İki Aşamalı Tümör Segmentasyonu ve Sınıflandırması

## Özet (Soyut)
Beyin tümörlerinin erken ve doğru teşhisi, klinik tedavi planlaması ve hasta sağkalım oranları açısından kritik öneme sahiptir. Manyetik Rezonans Görüntüleme (MRG), yumuşak doku kontrastı yüksek olması sebebiyle beyin tümörlerinin incelenmesinde standart tanı aracı olarak kullanılmaktadır; ancak tümörlerin düzensiz morfolojik yapıları ve yoğunluk dağılımları manuel değerlendirmeyi zaman alıcı ve hataya açık hale getirmektedir. Bu çalışmada, beyin MR görüntülerinden tümör bölgesinin piksel düzeyinde ayrıştırılmasını (segmentasyon) ve ardından ilgili bölgenin tümör türüne göre sınıflandırılmasını gerçekleştiren iki aşamalı (cascaded) bir derin öğrenme mimarisi önerilmektedir. Önerilen sistemde ilk aşamada segmentasyon modelleri aracılığıyla tümör maskesi çıkarılmakta, elde edilen ilgi bölgesi (ROI) maskeleme işlemiyle arka plandaki sağlıklı dokulardan izole edilmekte ve ikinci aşamada yalnızca tümör odakli görüntü üzerinden sınıflandırma yapılmaktadır. Geliştirilen uçtan uca entegre yapı, klinik karar destek süreçlerini hızlandırmak amacıyla etkileşimli bir web arayüzü ile sunulmuştur.

---

## 1. Giriş (Giriş)
Beyin tümörleri, merkezi sinir sisteminde anormal hücre çoğalmasıyla ortaya çıkan ve yüksek mortalite riski taşıyan karmaşık patolojik oluşumlardır. Klinik pratikte en sık karşılaşılan birincil beyin tümörleri arasında **Glioma**, **Meningioma** ve **Hipofiz (Hipofiz)** tümörleri yer almaktadır. Doğru tedavi protokolünün (cerrahi müdahale, radyoterapi veya kemoterapi) belirlenebilmesi için tümörün hem anatomik sınırlarının hassas biçimde tespit edilmesi hem de patolojik alt türünün doğru sınıflandırılması gerekmektedir.

Geleneksel radyolojik incelemelerde MR kesitlerinin uzman hekimler tarafından manuel olarak yorumlanması, yüksek iş yükü altında gözlemciler arası değişkenliğe ve teşhis gecikmelerine yol açabilmektedir. Son yıllarda derin öğrenme tabanlı evrişimli sinir ağları (CNN) ve kodlayıcı-çözücü (encoder-decoder) mimarileri, tıbbi görüntü analizinde insan uzman seviyesine yakın başarımlar sergilemiştir. Ancak literatürdeki çalışmaların büyük bir kısmı ya yalnızca tümör sınırlarını belirleyen segmentasyon görevine ya da tüm beyin kesitini girdi olarak alan sınıflandırma görevine odaklanmaktadır. Tüm kesit üzerinden yapılan doğrudan sınıflandırmalarda, görüntüdeki sağlıklı beyin dokularının ve arka plan gürültüsünün modelin dikkatini dağıtabilmesi önemli bir kısıt oluşturmaktadır.

Bu çalışmanın temel katkıları şunlardır:
1. **İki Aşamalı (Cascaded) Mimari Entegrasyonu:** Segmentasyon aşamasında üretilen ikili (binary) tümör maskesini kullanarak sınıflandırma modelini yalnızca tümör bölgesine (ROI) odaklayan uçtan uca bir iş akışı tasarlanmıştır.
2. **Modüler Karşılaştırma ve En İyi Model Seçimi:** Veri ön işleme, segmentasyon ve sınıflandırma adımları modüler biçimde kurgulanarak farklı derin öğrenme mimarilerinin performansları karşılaştırılmıştır.
3. **Etkileşimli Klinik Demo Arayüzü:** Eğitilen modellerin gerçek zamanlı olarak test edilebilmesi için Gradio tabanlı kullanıcı dostu bir prototip arayüz geliştirilmiştir.

---

## 2. Veri Ön İşleme (Veri Ön İşleme)
*(Bu bölüm Umut tarafından tamamlanacaktır: BraTS ve Sınıflandırma veri setlerinin birleştirilmesi, 256×256 boyutlandırma ve [0, 1] min-max normalizasyon adımları.)*

---

## 3. Önerilen Sistem Mimarisi (Önerilen Cascaded Pipeline)
Önerilen sistem, ham MR görüntüsünden nihai tanı tahminine kadar dört temel modülden oluşan ardışık bir boru hattı (pipeline) yapısına sahiptir:

1. **Girdi ve Standartlaştırma Modülü:** Sisteme yüklenen tek kanallı veya üç kanallı ham beyin MR görüntüsü, tüm modellerle uyumluluk sağlamak amacıyla $256 \times 256 \times 3$ boyutuna yeniden ölçeklendirilir ve piksel yoğunluk değerleri $[0, 1]$ aralığına normalize edilir.
2. **Aşama 1 – Tümör Segmentasyonu:** Normalize edilmiş görüntü, eğitilmiş segmentasyon modeline girdi olarak verilir. Model, her bir pikselin tümör dokusuna ait olma olasılığını hesaplar ve $0.5$ eşik değeri uygulanarak ikili tümör maskesi ($M \in \{0, 1\}^{256 \times 256}$) elde edilir.
3. **İlgi Bölgesi (ROI) Çıkarımı:** Üretilen ikili maske ile yeniden boyutlandırılmış orijinal MR görüntüsü piksel bazında çarpılarak ($I_{\text{ROI}} = I_{\text{orig}} \odot M$) tümör dışındaki anatomik yapılar bastırılır ve yalnızca tümör dokusunu içeren odaklanmış görüntü oluşturulur.
4. **Aşama 2 – Tümör Sınıflandırma:** İzole edilen $I_{\text{ROI}}$ görüntüsü, sınıflandırma modeline aktarılır. Çıkış katmanındaki Softmax aktivasyon fonksiyonu aracılığıyla görüntünün **Glioma**, **Meningioma**, **Hipofiz** veya **Sağlıklı** sınıflarına ait olma olasılık dağılımı hesaplanır.
5. **Görselleştirme ve Arayüz Katmanı:** Son aşamada, tespit edilen tümör sınırları orijinal MR görüntüsü üzerine yarı saydam renk katmanı olarak bindirilir; segmentasyon bindirmesi, kırpılmış ROI görüntüsü ve sınıf güven skorları eşzamanlı olarak kullanıcı arayüzünde sunulur.

---

## 4. Deneysel Sonuçlar ve Tartışma (Deneysel Sonuçlar)
*(Bu bölüm Mehmet Ali ve Emre'nin model eğitim metrikleri — Dice Skoru, IoU, Accuracy, F1-Score — tamamlandıktan sonra doldurulacaktır.)*
