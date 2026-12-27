# Derin Öğrenme Yöntemleriyle Beyin MR Görüntülerinde İki Aşamalı Tümör Segmentasyonu ve Sınıflandırması

## Özet
Beyin tümörlerinin erken ve doğru teşhisi, klinik tedavi planlaması ve hasta sağkalım oranları açısından kritik öneme sahiptir. Manyetik Rezonans Görüntüleme (MRG), yumuşak doku kontrastı yüksek olması sebebiyle beyin tümörlerinin incelenmesinde standart tanı aracı olarak kullanılmaktadır; ancak tümörlerin düzensiz morfolojik yapıları ve yoğunluk dağılımları manuel değerlendirmeyi zaman alıcı ve hataya açık hale getirmektedir. Bu çalışmada, beyin MR görüntülerinden tümör bölgesinin piksel düzeyinde ayrıştırılmasını (segmentasyon) ve ardından ilgili bölgenin tümör türüne göre sınıflandırılmasını gerçekleştiren iki aşamalı (cascaded) bir derin öğrenme mimarisi önerilmektedir. Önerilen sistemde ilk aşamada segmentasyon modelleri aracılığıyla tümör maskesi çıkarılmakta, elde edilen ilgi bölgesi (ROI) maskeleme işlemiyle arka plandaki sağlıklı dokulardan izole edilmekte ve ikinci aşamada yalnızca tümör odaklı görüntü üzerinden sınıflandırma yapılmaktadır. Geliştirilen uçtan uca entegre yapı, klinik karar destek süreçlerini hızlandırmak amacıyla etkileşimli bir web arayüzü ile sunulmuştur.

---

## 1. Giriş
Beyin tümörleri, merkezi sinir sisteminde anormal hücre çoğalmasıyla ortaya çıkan ve yüksek mortalite riski taşıyan karmaşık patolojik oluşumlardır. Klinik pratikte en sık karşılaşılan birincil beyin tümörleri arasında **Glioma**, **Meningioma** ve **Hipofiz** tümörleri yer almaktadır. Doğru tedavi protokolünün (cerrahi müdahale, radyoterapi veya kemoterapi) belirlenebilmesi için tümörün hem anatomik sınırlarının hassas biçimde tespit edilmesi hem de patolojik alt türünün doğru sınıflandırılması gerekmektedir.

Geleneksel radyolojik incelemelerde MR kesitlerinin uzman hekimler tarafından manuel olarak yorumlanması, yüksek iş yükü altında gözlemciler arası değişkenliğe ve teşhis gecikmelerine yol açabilmektedir. Son yıllarda derin öğrenme tabanlı evrişimli sinir ağları (CNN) ve kodlayıcı-çözücü (encoder-decoder) mimarileri, tıbbi görüntü analizinde insan uzman seviyesine yakın başarımlar sergilemiştir. Ancak literatürdeki çalışmaların büyük bir kısmı ya yalnızca tümör sınırlarını belirleyen segmentasyon görevine ya da tüm beyin kesitini girdi olarak alan sınıflandırma görevine odaklanmaktadır. Tüm kesit üzerinden yapılan doğrudan sınıflandırmalarda, görüntüdeki sağlıklı beyin dokularının ve arka plan gürültüsünün modelin dikkatini dağıtabilmesi önemli bir kısıt oluşturmaktadır.

Bu çalışmanın temel katkıları şunlardır:
1. **İki Aşamalı (Cascaded) Mimari Entegrasyonu:** Segmentasyon aşamasında üretilen ikili (binary) tümör maskesini kullanarak sınıflandırma modelini yalnızca tümör bölgesine (ROI) odaklayan uçtan uca bir iş akışı tasarlanmıştır.
2. **Modüler Karşılaştırma ve En İyi Model Seçimi:** Veri ön işleme, segmentasyon ve sınıflandırma adımları modüler biçimde kurgulanarak farklı derin öğrenme mimarilerinin performansları karşılaştırılmıştır.
3. **Etkileşimli Klinik Demo Arayüzü:** Eğitilen modellerin gerçek zamanlı olarak test edilebilmesi için Gradio tabanlı kullanıcı dostu bir prototip arayüz geliştirilmiştir.

---

## 2. Veri Ön İşleme
### 2.1. Veri Setleri ve Ön İşleme

Bu çalışmada segmentasyon ve sınıflandırma görevleri için ayrı veri koleksiyonları hazırlanmıştır. Segmentasyon için BraTS 2020 veri setinin [4–6] piksel düzeyinde tümör maskesi bulunan 368 vakası kullanılmıştır. Her vaka T1, kontrastlı T1 (T1ce), T2 ve FLAIR sekanslarından oluşmaktadır. Sınıflandırma ön işleme boru hattında ise Figshare beyin tümörü veri setinden [13] 233 hastaya ait 3.064 kontrastlı MR görüntüsü kullanılmış; tümörsüz sınıfı oluşturmak amacıyla Gazi Brains 2020 kaynağından [14] sağlıklı olarak seçilen 12 hastanın 242 kontrastlı T1 kesiti eklenmiştir. Veri kaynakları tek bir eşleştirilmiş hasta kohortu olarak değerlendirilmemiştir.

**Veri temizleme ve hasta bazlı ayrım.** Figshare görüntülerinde boş, sabit yoğunluklu, okunamayan veya geçersiz veriler ve SHA-256 özetleri üzerinden birebir tekrarlar kontrol edilmiştir; uygulanan ilk kontrollerde elenmesi gereken görüntü bulunmamıştır. BraTS verilerinde MR sekansları ve maskelerin boyutları, afin dönüşümleri ve sayısal geçerliliği kontrol edilmiştir. Başlangıçtaki 57.040 aksiyel kesitten tamamen boş olan 6.280 kesit çıkarılmıştır. İşlenmiş dört kanallı görüntülerde tespit edilen tek birebir tekrar, maske eşitliği doğrulandıktan sonra eğitim grubundan çıkarılmıştır. Böylece 50.759 kesit elde edilmiştir. Gazi görüntülerinde sabit yoğunluklu veya sıfır dışı piksel oranı %10'un altında kalan kesitler kullanılmamış, işlenmiş görüntüler mevcut Figshare görüntüleriyle ve birbirleriyle birebir tekrar bakımından karşılaştırılmıştır.

Aynı hastaya ait kesitlerin farklı veri bölmelerinde bulunmasını engellemek amacıyla hasta kimlikleri temel alınmıştır. BraTS için 257 eğitim, 55 doğrulama ve 56 test hastası; Figshare için sırasıyla 163, 35 ve 35 hasta ayrılmıştır. Figshare ayrımında tümör etiketlerine göre tabakalama uygulanmıştır. Gazi için ayrım 8, 2 ve 2 hasta olacak şekilde gerçekleştirilmiştir. Rastgelelik tohumu 42 olarak belirlenmiştir. Hasta sayısına dayalı ayrım nedeniyle görüntü sayılarının oranları hedeflenen yaklaşık %70/%15/%15 oranlarından farklılaşabilmektedir.

**Tablo 1. BraTS veri ön işleme sonuçları.**

| Veri bölmesi | Hasta | Ham kesit | Nihai kesit |
|---|---:|---:|---:|
| Eğitim | 257 | 39.835 | 35.431 |
| Doğrulama | 55 | 8.525 | 7.577 |
| Test | 56 | 8.680 | 7.751 |
| Toplam | 368 | 57.040 | 50.759 |

**Tablo 2. Ön işleme aşamasında hazırlanan sınıflandırma veri setinin görüntü düzeyindeki dağılımı (Figshare + Gazi Brains 2020).**

| Sınıf | Eğitim | Doğrulama | Test | Toplam |
|---|---:|---:|---:|---:|
| Glioma | 982 | 236 | 208 | 1.426 |
| Meningioma | 496 | 100 | 112 | 708 |
| Hipofiz | 646 | 163 | 121 | 930 |
| Sağlıklı (No Tumor) | 162 | 40 | 40 | 242 |
| Toplam | 2.286 | 539 | 481 | 3.306 |

**Boyutlandırma ve yoğunluk normalizasyonu.** MR kesitleri 256 × 256 piksel boyutuna dönüştürülmüştür. Figshare görüntülerinde alan tabanlı, BraTS ve Gazi görüntülerinde doğrusal interpolasyon kullanılmıştır. BraTS maskelerinde ayrık etiket değerlerini (0, 1, 2, 4) korumak için en yakın komşu interpolasyonu uygulanmıştır. Her kesit ve MR kanalı bağımsız olarak Min-Max yöntemiyle [0, 1] aralığına ölçeklendirilmiştir:

$$I_{norm} = \frac{I-I_{min}}{I_{max}-I_{min}+\varepsilon}, \qquad \varepsilon=10^{-8}.$$

BraTS görüntüleri dört kanallı float16 diziler, maskeler ise uint8 diziler olarak hasta bazlı sıkıştırılmış NPZ dosyalarında saklanmıştır. Sınıflandırma görüntüleri tek kanallı float32 NPY dizileri halinde kaydedilmiştir.

![Şekil 1. Veri ön işleme akış diyagramı](../data_preprocessing/reports/veri_akisi_600dpi.png)

*Şekil 1. Segmentasyon ve sınıflandırma veri hazırlama süreçleri (600 DPI).*

![Şekil 2. Sınıf dağılımı](../data_preprocessing/reports/sinif_dagilimi_600dpi.png)

*Şekil 2. Ön işleme aşamasındaki sınıflandırma görüntülerinin veri bölmelerine göre dağılımı (600 DPI).*

---

## 3. Önerilen Sistem Mimarisi
Önerilen sistem, ham MR görüntüsünden nihai tanı tahminine kadar beş temel adımdan oluşan ardışık bir boru hattı (cascaded pipeline) yapısına sahiptir:

1. **Girdi ve Standartlaştırma Modülü:** Sisteme yüklenen tek kanallı veya üç kanallı ham beyin MR görüntüsü, tüm modellerle uyumluluk sağlamak amacıyla $256 \times 256 \times 3$ boyutuna yeniden ölçeklendirilir ve piksel yoğunluk değerleri $[0, 1]$ aralığına normalize edilir.
2. **Aşama 1 – Tümör Segmentasyonu:** Normalize edilmiş görüntü, eğitilmiş segmentasyon modeline girdi olarak verilir. Model, her bir pikselin tümör dokusuna ait olma olasılığını hesaplar ve $0,5$ eşik değeri uygulanarak ikili tümör maskesi ($M \in \{0, 1\}^{256 \times 256}$) elde edilir.
3. **İlgi Bölgesi (ROI) Çıkarımı:** Üretilen ikili maske ile yeniden boyutlandırılmış orijinal MR görüntüsü piksel bazında çarpılarak ($I_{\text{ROI}} = I_{\text{orig}} \odot M$) tümör dışındaki anatomik yapılar bastırılır ve yalnızca tümör dokusunu içeren odaklanmış görüntü oluşturulur.
4. **Aşama 2 – Tümör Sınıflandırma:** İzole edilen $I_{\text{ROI}}$ görüntüsü, sınıflandırma modeline aktarılır. Çıkış katmanındaki Softmax aktivasyon fonksiyonu aracılığıyla görüntünün **Glioma**, **Meningioma**, **Hipofiz** veya **Sağlıklı (No Tumor)** sınıflarına ait olma olasılık dağılımı hesaplanır.
5. **Görselleştirme ve Arayüz Katmanı:** Son aşamada, tespit edilen tümör sınırları orijinal MR görüntüsü üzerine yarı saydam renk katmanı olarak bindirilir; segmentasyon bindirmesi, kırpılmış ROI görüntüsü ve sınıf güven skorları eşzamanlı olarak kullanıcı arayüzünde sunulur.

---

## 4. Deneysel Sonuçlar ve Tartışma
### 4.1. Tümör Segmentasyonu

#### 4.1.1. Yöntem ve Deney Kurgusu
Tümör segmentasyonu, çok merkezli BraTS 2020 glioma MR veri seti [4–6] üzerinde iki boyutlu (2B) ikili bölütleme problemi olarak ele alınmıştır. Her hastanın FLAIR sekansından aksiyal kesitler çıkarılmıştır. Hedef maske, uzman etiketlerindeki nekrotik/kontrast tutmayan çekirdek, peritümöral ödem ve kontrast tutan tümör bölgelerinin birleşimi olan **tüm tümör (WT)** bölgesidir. Tek kanallı FLAIR girdisinin seçilmesinin nedeni, segmentasyon modelinin iki aşamalı sistemde tek bir gri tonlu MR kesitiyle çalışabilmesidir.

Model eğitimi sırasında yoğunluklar her hacim için yalnızca beyin vokselleri üzerinden %0,5–99,5 persentil aralığına kırpılmış ve min–max yöntemiyle [0, 1] aralığına ölçeklenmiştir. 240×240 boyutlu kesitler, maske etiketlerini enterpolasyonla bozmamak için ortalanarak sıfırla doldurulmuş ve 256×256 boyutuna getirilmiştir. Veri sızıntısını önlemek amacıyla ayrım hasta düzeyinde yapılmış (257 eğitim, 55 doğrulama, 56 test hastası; sabit tohum), aynı hastaya ait hiçbir kesit birden fazla kümede yer almamıştır. Eğitim ve doğrulama kümelerinde tümör içeren tüm kesitler ile bunların %15'i oranında rastgele seçilmiş tümörsüz beyin kesiti kullanılmış, beyin dokusu içermeyen kesitler elenmiştir. Eğitim sırasında yalnızca anatomik olarak makul artırımlar (sol–sağ çevirme, ±%10 yoğunluk ölçekleme) uygulanmıştır.

Üç mimari karşılaştırılmıştır: (i) **U-Net** [1]: her seviyede iki 3×3 evrişim–toplu normalizasyon–ReLU bloğu, maksimum havuzlama ve atlama bağlantılarıyla birleştirilen transpoze evrişimli kod çözücü; (ii) **Attention U-Net** [2]: U-Net'in atlama bağlantılarına, kod çözücünün kaba ölçekli özelliklerini yönlendirme sinyali olarak kullanan toplamsal dikkat kapıları eklenmiş hâli; (iii) **ResUNet** [3]: evrişim blokları yerine ön-aktivasyonlu artık bloklar [12] ve adım-2 evrişimle örnekleme azaltma kullanan kodlayıcı–kod çözücü. Adil bir karşılaştırma için üç modelde de derinlik (4 seviye) ve filtre sayıları (32–64–128–256, darboğazda 512) aynı tutulmuştur. Parametre sayıları sırasıyla U-Net için **7,77 M**, Attention U-Net için **8,12 M** ve ResUNet için **8,30 M**'dir.

Tüm modeller aynı kayıp fonksiyonu (ikili çapraz entropi + Dice kaybı [11]), optimizasyon algoritması (Adam, başlangıç öğrenme hızı $10^{-3}$, doğrulama Dice'ı 3 epoch iyileşmediğinde yarıya indirme) ve toplu boyut (16) ile eğitilmiştir. Donanım ve oturum süre kısıtları nedeniyle U-Net modeli **en fazla 40 epoch ve 8 epoch sabırlı erken durdurma (40/8)** bütçesiyle, Attention U-Net ve ResUNet modelleri ise **en fazla 20 epoch ve 5 epoch sabırlı erken durdurma (20/5)** bütçesiyle eğitilmiştir.

Başarım, test kümesindeki **56 hastanın tüm** aksiyal kesitleri modelden geçirilip tahminler hacim olarak birleştirildikten sonra hasta bazında hesaplanmıştır. Modeller arasındaki farklar, hasta bazlı Dice değerleri üzerinde Wilcoxon işaretli sıralar testi ve Holm düzeltmesiyle sınanmıştır.

#### 4.1.2. Bulgular
Test kümesindeki **56 hastada** üç segmentasyon modelinin hasta bazlı başarımları Tablo 3'te verilmiştir. En yüksek ortalama Dice skoru **U-Net** ile elde edilmiştir (**0,859**; IoU **0,767**). Bu modeli çok yakın bir değerle **Attention U-Net** (Dice **0,855**; IoU **0,765**) ve ardından **ResUNet** (Dice **0,843**; IoU **0,743**) izlemiştir.

Wilcoxon işaretli sıralar testine göre **U-Net ile Attention U-Net arasındaki fark istatistiksel olarak anlamlı değildir (p = 0,65)**; iki model birbirine benzer segmentasyon başarımı göstermiştir. Öte yandan **ResUNet**, hem U-Net hem de Attention U-Net modellerine kıyasla az ancak istatistiksel olarak anlamlı biçimde daha düşük performans sergilemiştir. Doğrulama kümesi başarımı, daha düşük parametre sayısı ve daha kısa eğitim süresi nedeniyle iki aşamalı sisteme aktarılmak üzere **U-Net** seçilmiştir.

**Tablo 3.** Segmentasyon modellerinin test kümesindeki hasta bazlı başarımı (n = 56 hasta).

| Model | Parametre (M) | Dice | IoU (Jaccard) | Epoch Bütçesi / Tamamlanan (En İyi) | Eğitim Süresi (dk) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **U-Net** *(Seçilen)* | 7,77 | **0,859** | **0,767** | 40/8 — 32 epoch (en iyi: 24) | 79,7 |
| Attention U-Net | 8,12 | 0,855 | 0,765 | 20/5 — 20 epoch (en iyi: 16) | 167,9 |
| ResUNet | 8,30 | 0,843 | 0,743 | 20/5 — 8 epoch (en iyi: 3) | 86,4 |

*(İlgili grafikler: `segmentation/egitim_egrileri_600dpi.png`, `segmentation/dice_iou_kutu_grafigi_600dpi.png`, `segmentation/segmentasyon_karsilastirma_600dpi.png`.)*

#### 4.1.3. Literatürle Karşılaştırma ve Segmentasyon Sınırlılıkları
Tek sekans (FLAIR) ve 2B aksiyal kesitlerle elde edilen **0,859** Dice skoru, dört sekans ve 3B mimari kullanan BraTS 2020 literatür sonuçlarıyla (Isensee vd. [7] %88,95; Ong vd. [10] 0,911–0,921) kıyaslandığında beklenen aralıktadır. Ayrıca çalışmada U-Net **40/8** epoch, Attention U-Net ve ResUNet ise **20/5** epoch bütçesiyle eğitilmiştir; dolayısıyla modeller arasındaki performans farkının bir kısmının eşit olmayan eğitim bütçesinden kaynaklanabileceği göz önünde bulundurulmalıdır.

### 4.2. Tümör Sınıflandırma Deneysel Bulguları

Çalışmanın sınıflandırma aşamasında, 4 sınıflı (`Glioma`, `Meningioma`, `No Tumor`, `Pituitary`) beyin MR görüntüleri üzerinde **DenseNet121** [16], **ResNet50** [17] ve **EfficientNetB0** [18] mimarileri karşılaştırılmıştır. Model karşılaştırma deneyleri, tekrarlanabilir ve sızıntısız bir değerlendirme sunmak amacıyla açık kaynaklı *Brain Tumor Classification* veri seti [15] (eğitim: 2.437, doğrulama: 433, bağımsız test: **394** görüntü — 100 Glioma, 115 Meningioma, 105 No Tumor, 74 Pituitary) üzerinde gerçekleştirilmiştir. Bu nedenle bu bölümdeki test örneklem sayısı (n = 394), Tablo 2'de raporlanan Figshare + Gazi Brains 2020 ön işleme kümesinden (n = 481) farklıdır. Veri sızıntısını önlemek amacıyla doğrulama kümesi, eğitim kümesinden %15 oranında tabakalı olarak ayrılmış; test kümesine eğitim ve hiperparametre seçimi sırasında hiçbir şekilde temas edilmemiştir.

Tüm modeller iki aşamalı Transfer Öğrenme stratejisi ile eğitilmiştir: ilk aşamada omurga katmanları dondurularak sınıflandırma başlığı 12 epoch boyunca ısıtılmış, ikinci aşamada ise omurganın son %50 katmanı açılarak **CosineDecay** öğrenme oranı çizelgesi ve `Glioma` sınıfına yönelik `class_weight` (1,35) dengelemesi ile 25 epoch ince ayar (fine-tuning) gerçekleştirilmiştir. Doğrulama kümesinde modeller %92,61–%96,07 aralığında doğruluk elde etmiştir. Bağımsız test kümesindeki (n = 394) performans sonuçları Tablo 4'te özetlenmiştir.

**Tablo 4.** Bağımsız test kümesi üzerinde sınıflandırma modellerinin performans karşılaştırması (n = 394).

| Model | ROC-AUC | PR-AUC | Duyarlılık (Recall) | Özgüllük (Specificity) | Kesinlik (Precision) | F1-Skoru (Macro) | Doğruluk (Accuracy) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **DenseNet121** *(Seçilen)* | **0,9376** | **0,8821** | **0,8053** | **0,9348** | 0,8346 | **0,7908** | **0,8096** |
| ResNet50 | 0,9332 | 0,8804 | 0,7971 | 0,9322 | **0,8574** | 0,7869 | 0,8046 |
| EfficientNetB0 | 0,9300 | 0,8762 | 0,7892 | 0,9270 | 0,8369 | 0,7762 | 0,7893 |

Modeller arasında en yüksek genel doğruluk (%80,96), Macro F1-skoru (0,7908), ROC-AUC (0,9376), PR-AUC (0,8821) ve özgüllük (0,9348) değerlerine **DenseNet121** mimarisi ulaşmıştır. Sınıf bazlı incelemede modeller `No Tumor` (Recall: 0,98–1,00), `Meningioma` (Recall: 0,90–0,97) ve `Pituitary` (Recall: 0,86–0,89) sınıflarında yüksek başarı sergilerken; test kümesindeki `Glioma` örneklerinde dağılımsal farklılıklara (domain shift) bağlı olarak daha düşük duyarlılık (0,37–0,41) ve yüksek kesinlik (0,91–0,97) gözlenmiştir.

Ayrıca modellerin tahmin tutarlılığını ölçmek amacıyla hesaplanan **Cohen's Kappa ($\kappa$)** değerleri yüksek bir uyum sergilemektedir: **ResNet50–DenseNet121** çifti arasında `κ = 0,8439` (*neredeyse mükemmel uyum*), **EfficientNetB0–DenseNet121** çifti arasında `κ = 0,8011` ve **ResNet50–EfficientNetB0** çifti arasında `κ = 0,7658` (*önemli uyum*) elde edilmiştir. Nihai iki aşamalı sistem entegrasyonunda en iyi performansı gösteren `DenseNet121` modeli (`saved_models/best_classifier.h5`) kullanılmıştır.

*(İlgili grafikler: `classification/karisiklik_matrisleri_600dpi.png`, `classification/roc_pr_600dpi.png`.)*

### 4.3. Çalışmanın Sınırlılıkları

Ön işleme aşamasında hazırlanan sınıflandırma veri setinde sınıflar arasında örneklem dengesizliği bulunmaktadır. Özellikle tümörsüz sınıfın yalnızca 12 hastadan oluşması ve test bölümünde iki sağlıklı hastanın bulunması, bu sınıfa ilişkin performans tahminlerinin genellenebilirliğini sınırlandırmaktadır. Tümörlü görüntülerin Figshare [13], tümörsüz görüntülerin Gazi Brains 2020 [14] kaynağından gelmesi nedeniyle sınıf etiketi ile veri kaynağı birbirine karışabilmektedir; model tümör özellikleri yerine çekim protokolü, görüntü düzlemi veya tarayıcı farklılıklarını öğrenebilir. Ayrıca model eğitiminde kullanılan açık kaynaklı sınıflandırma veri setinde [15] hasta düzeyinde kimlik bilgisi yer almadığından değerlendirmeler görüntü düzeyinde yürütülmüştür.

BraTS segmentasyon verisi ağırlıklı olarak glioma vakalarından oluştuğu için segmentasyon modelinin diğer tümör türlerine aktarılabilirliği ayrıca sınanmalıdır. Ayrıca iki boyutlu analiz komşu kesitler arasındaki üç boyutlu anatomik bilgiyi doğrudan kullanmamaktadır. Bu aşamada bağımsız çok merkezli dış doğrulama ve klinik doğrulama yapılmamıştır. Sistem klinik tanı aracı olarak değerlendirilmemeli, araştırma amaçlı bir prototip olarak ele alınmalıdır.

---

## 5. Sonuç

Bu çalışmada beyin MR görüntülerinde tümör bölgesinin önce segmentasyonu, ardından elde edilen ilgi bölgesi (ROI) üzerinden tümör türünün sınıflandırılmasını gerçekleştiren iki aşamalı (cascaded) bir derin öğrenme mimarisi tasarlanmış ve değerlendirilmiştir. Segmentasyon aşamasında BraTS 2020 veri setindeki 56 test hastası üzerinde U-Net (Dice: 0,859, IoU: 0,767) ile Attention U-Net (Dice: 0,855, IoU: 0,765) istatistiksel olarak benzer performans sergilemiş (p = 0,65), ResUNet (Dice: 0,843, IoU: 0,743) ise her iki modelin az ancak anlamlı biçimde gerisinde kalmıştır. Sınıflandırma aşamasında ise bağımsız test kümesinde (n = 394) en yüksek genel doğruluk (%80,96), Macro F1-skoru (0,7908) ve ROC-AUC (0,9376) değerlerine DenseNet121 mimarisi ulaşmıştır. Gelecek çalışmalarda üç boyutlu hacimsel MR analizi, eşit eğitim bütçeleriyle çoklu tohum deneyleri, uçtan uca ROI–sınıflandırma karşılaştırmaları ve aynı kaynaklı dengeli kohortlarla çok merkezli doğrulama önerilmektedir.

---

## Kaynaklar
1. Ronneberger O, Fischer P, Brox T. U-Net: Convolutional networks for biomedical image segmentation. *MICCAI 2015*, LNCS 9351, s. 234–241, 2015.
2. Oktay O, Schlemper J, Le Folgoc L, vd. Attention U-Net: Learning where to look for the pancreas. arXiv:1804.03999, 2018.
3. Zhang Z, Liu Q, Wang Y. Road extraction by deep residual U-Net. *IEEE Geoscience and Remote Sensing Letters*, 15(5):749–753, 2018.
4. Menze BH, Jakab A, Bauer S, vd. The multimodal brain tumor image segmentation benchmark (BRATS). *IEEE Transactions on Medical Imaging*, 34(10):1993–2024, 2015.
5. Bakas S, Akbari H, Sotiras A, vd. Advancing The Cancer Genome Atlas glioma MRI collections with expert segmentation labels and radiomic features. *Scientific Data*, 4:170117, 2017.
6. Bakas S, Reyes M, Jakab A, vd. Identifying the best machine learning algorithms for brain tumor segmentation, progression assessment, and overall survival prediction in the BRATS challenge. arXiv:1811.02629, 2018.
7. Isensee F, Jäger PF, Full PM, Vollmuth P, Maier-Hein KH. nnU-Net for brain tumor segmentation. *BrainLes 2020 (MICCAI Workshop)*, LNCS, Springer, 2021. arXiv:2011.00848.
8. Maji D, Sigedar P, Singh M. Attention Res-UNet with Guided Decoder for semantic segmentation of brain tumors. *Biomedical Signal Processing and Control*, 71:103077, 2022. doi:10.1016/j.bspc.2021.103077.
9. Sundaresan V, Griffanti L, Jenkinson M. Brain tumour segmentation using a triplanar ensemble of U-Nets. *BrainLes 2020 (MICCAI Workshop)*, LNCS, Springer, 2021. doi:10.1007/978-3-030-72084-1_31.
10. Ong MJ, Ung SY, Goh SK, Zhong JY. Demystifying deep learning-based brain tumor segmentation with 3D UNets and explainable AI (XAI): A comparative analysis. arXiv:2510.07785, 2025 (ön baskı).
11. Milletari F, Navab N, Ahmadi SA. V-Net: Fully convolutional neural networks for volumetric medical image segmentation. *3DV 2016*, s. 565–571, 2016.
12. He K, Zhang X, Ren S, Sun J. Identity mappings in deep residual networks. *ECCV 2016*, LNCS 9908, s. 630–645, 2016.
13. Cheng J. Brain tumor dataset. Figshare, 2017. doi:10.6084/m9.figshare.1512427.v5.
14. Ayyıldız H, vd. Gazi Brains 2020: A multi-modal MRI dataset for brain tumor segmentation and classification. *Data in Brief* / Gazi Üniversitesi, 2020.
15. Bhuvaji S, Kadam A, Bhumkar P, Dedge S, Kanchan S. Brain Tumor Classification (MRI). GitHub / Kaggle, 2020.
16. Huang G, Liu Z, Van Der Maaten L, Weinberger KQ. Densely connected convolutional networks. *CVPR 2017*, s. 4700–4708, 2017.
17. He K, Zhang X, Ren S, Sun J. Deep residual learning for image recognition. *CVPR 2016*, s. 770–778, 2016.
18. Tan M, Le Q. EfficientNet: Rethinking model scaling for convolutional neural networks. *ICML 2019*, s. 6105–6114, 2019.
