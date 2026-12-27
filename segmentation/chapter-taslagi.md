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
### 4.1. Tümör Segmentasyonu 

#### 4.1.1. Yöntem ve Deney Kurgusu
Tümör segmentasyonu, çok merkezli BraTS 2020 glioma MR veri seti [4–6] üzerinde iki boyutlu (2B) ikili bölütleme problemi olarak ele alınmıştır. Her hastanın FLAIR sekansından aksiyal kesitler çıkarılmıştır. Hedef maske, uzman etiketlerindeki nekrotik/kontrast tutmayan çekirdek, peritümöral ödem ve kontrast tutan tümör bölgelerinin birleşimi olan **tüm tümör (WT)** bölgesidir. Tek kanallı FLAIR girdisinin seçilmesinin nedeni, segmentasyon modelinin iki aşamalı sistemde tek bir gri tonlu MR kesitiyle çalışabilmesidir.

Yoğunluklar her hacim için yalnızca beyin vokselleri üzerinden %0,5–99,5 persentil aralığına kırpılmış ve min–max yöntemiyle [0, 1] aralığına ölçeklenmiştir. 240×240 boyutlu kesitler, maske etiketlerini enterpolasyonla bozmamak için ortalanarak sıfırla doldurulmuş ve 256×256 boyutuna getirilmiştir. Veri sızıntısını önlemek amacıyla ayrım hasta düzeyinde yapılmış (eğitim/doğrulama/test = %70/%15/%15, sabit tohum), aynı hastaya ait hiçbir kesit birden fazla kümede yer almamıştır. Eğitim ve doğrulama kümelerinde tümör içeren tüm kesitler ile bunların %15'i oranında rastgele seçilmiş tümörsüz beyin kesiti kullanılmış, beyin dokusu içermeyen kesitler elenmiştir. Eğitim sırasında yalnızca anatomik olarak makul artırımlar (sol–sağ çevirme, ±%10 yoğunluk ölçekleme) uygulanmıştır.

Üç mimari karşılaştırılmıştır: (i) **U-Net** [1]: her seviyede iki 3×3 evrişim–toplu normalizasyon–ReLU bloğu, maksimum havuzlama ve atlama bağlantılarıyla birleştirilen transpoze evrişimli kod çözücü; (ii) **Attention U-Net** [2]: U-Net'in atlama bağlantılarına, kod çözücünün kaba ölçekli özelliklerini yönlendirme sinyali olarak kullanan toplamsal dikkat kapıları eklenmiş hâli; (iii) **ResUNet** [3]: evrişim blokları yerine ön-aktivasyonlu artık bloklar [12] ve adım-2 evrişimle örnekleme azaltma kullanan kodlayıcı–kod çözücü. Adil bir karşılaştırma için üç modelde de derinlik (4 seviye) ve filtre sayıları (32–64–128–256, darboğazda 512) aynı tutulmuştur. Parametre sayıları sırasıyla U-Net için **7,77 M** (7.768.353), Attention U-Net için **8,12 M** (8.118.917) ve ResUNet için **8,30 M** (8.297.953)'dir.

Tüm modeller aynı kayıp fonksiyonu (ikili çapraz entropi + Dice kaybı [11]), optimizasyon algoritması (Adam, başlangıç öğrenme hızı 10⁻³, doğrulama Dice'ı 3 epoch iyileşmediğinde yarıya indirme) ve toplu boyut (16) ile eğitilmiştir. Donanım ve oturum süre kısıtları nedeniyle U-Net modeli **en fazla 40 epoch ve 8 epoch sabırlı erken durdurma (40/8)** bütçesiyle, Attention U-Net ve ResUNet modelleri ise **en fazla 20 epoch ve 5 epoch sabırlı erken durdurma (20/5)** bütçesiyle eğitilmiştir. Eğitim süreci Google Colab / Kaggle üzerinde GPU kullanılarak yürütülmüş, her model aynı rastgele tohumla başlatılmış ve verileri aynı sırayla görmüştür.

Başarım, test kümesindeki **56 hastanın tüm** aksiyal kesitleri modelden geçirilip tahminler hacim olarak birleştirildikten sonra hasta bazında hesaplanmıştır. Tahmin maskesi *P* ve uzman maskesi *G* için Dice = 2|P∩G| / (|P| + |G|) ve IoU (Jaccard) = |P∩G| / |P∪G| olarak tanımlanmış, sigmoid çıktıları 0,5 eşiğiyle ikili hâle getirilmiştir. İki aşamalı sisteme aktarılacak model, test kümesine bakılmadan **doğrulama** hastalarındaki ortalama Dice'a göre seçilmiştir. Modeller arasındaki farklar, hasta bazlı Dice değerleri üzerinde Wilcoxon işaretli sıralar testi ve Holm düzeltmesiyle sınanmıştır.

#### 4.1.2. Bulgular
Test kümesindeki **56 hastada** üç segmentasyon modelinin hasta bazlı başarımları Tablo 1'de verilmiştir. En yüksek ortalama Dice skoru **U-Net** ile elde edilmiştir (**0,859**; IoU **0,767**). Bu modeli çok yakın bir değerle **Attention U-Net** (Dice **0,855**; IoU **0,765**) ve ardından **ResUNet** (Dice **0,843**; IoU **0,743**) izlemiştir.

Wilcoxon işaretli sıralar testine göre **U-Net ile Attention U-Net arasındaki fark istatistiksel olarak anlamlı değildir ($p = 0,65$)**; her iki model birbirine benzer segmentasyon başarımı göstermiştir. Öte yandan **ResUNet**, hem U-Net hem de Attention U-Net modellerine kıyasla az ancak istatistiksel olarak anlamlı biçimde daha düşük performans sergilemiştir.

Doğrulama kümesindeki kesit bazlı en iyi `val_dice` değerleri U-Net için **0,763** (en iyi epoch: 24, toplam 32 epoch), Attention U-Net için **0,759** (en iyi epoch: 16, toplam 20 epoch) ve ResUNet için **0,745** (en iyi epoch: 3, 5 epoch sabır sonrası 8. epoch'ta erken durdurma) olarak gerçekleşmiştir. Doğrulama kümesi başarımına göre iki aşamalı sisteme aktarılmak üzere **U-Net** seçilmiştir.

**Tablo 1.** Segmentasyon modellerinin test kümesindeki hasta bazlı başarımı (n = 56 hasta).

| Model | Parametre (M) | Dice | IoU (Jaccard) | Epoch Bütçesi / Tamamlanan (En İyi) | Eğitim Süresi (dk) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| U-Net | 7,77 | **0,859** | **0,767** | 40/8 — 32 epoch (en iyi: 24) | 79,7 |
| Attention U-Net | 8,12 | 0,855 | 0,765 | 20/5 — 20 epoch (en iyi: 16) | 167,9 |
| ResUNet | 8,30 | 0,843 | 0,743 | 20/5 — 8 epoch (en iyi: 3) | 86,4 |

*(Not: Eğitim eğrileri `segmentation/egitim_egrileri_600dpi.png`, Dice/IoU dağılımları `segmentation/dice_iou_kutu_grafigi_600dpi.png` ve örnek hasta tahmin karşılaştırmaları `segmentation/segmentasyon_karsilastirma_600dpi.png` dosyalarında sunulmuştur.)*

#### 4.1.3. Literatürle Karşılaştırma ve Sınırlılıklar
Bu çalışmada en iyi tüm tümör (WT) Dice skoru **0,859** (U-Net) olarak elde edilmiştir. Literatürdeki BraTS sonuçlarıyla doğrudan karşılaştırma yapılırken deney kurgusundaki farklar dikkate alınmalıdır. Isensee vd. [7], dört MR sekansını kullanan 3B nnU-Net ile BraTS 2020 test kümesinde WT için %88,95 Dice bildirmiştir. Üç düzlemde eğitilmiş 2B U-Net topluluğu kullanan Sundaresan vd. [9] ise aynı veri setinde WT için 0,89 test Dice skoruna ulaşmıştır. Maji vd. [8], dikkat kapılarını Res-UNet omurgasıyla birleştiren ARU-GD modeliyle BraTS 2019 HGG verisinde WT için 0,911 Dice raporlamıştır. Bizimle aynı üç mimariyi (UNet, ResUNet, Attention UNet) BraTS 2020'de 3B ve dört sekansla karşılaştıran Ong vd. [10], WT Dice değerlerini sırasıyla 0,911, 0,921 ve 0,906 bulmuş ve en iyi modelin ResUNet olduğunu bildirmiştir. Bizim kurgumuz tek sekans (FLAIR), tek düzlem (aksiyal 2B) ve tek model kullandığından bu çalışmalardan daha sınırlı bir bilgiyle çalışmaktadır. Ayrıca bu çalışmaların bir kısmı BraTS'ın resmî doğrulama/test kümelerinde değerlendirilirken bizim değerlendirmemiz eğitim verisinden ayrılmış hasta bazlı bir test kümesinde (56 hasta) yapılmıştır. Dolayısıyla elde edilen daha düşük skorlar beklenen aralıktadır ve sayısal farklar tek başına mimari üstünlük olarak yorumlanmamalıdır.

Modeller arası farklar incelendiğinde, **ResUNet**'in 3. epoch'ta en iyi doğrulama skoruna ulaşıp erken durdurma ile 8. epoch'ta sonlanması ve diğer iki modelin anlamlı biçimde gerisinde kalması, Ong vd.'nin [10] 3B çok sekanlı çalışmasındaki ResUNet üstünlüğü bulgusuyla çelişmektedir. **Attention U-Net**'te ise dikkat kapılarının katkısı sınırlı kalmış ve U-Net ile benzer performans ($p = 0,65$) sergilemiştir. Dikkat mekanizmasının özellikle küçük ve düşük kontrastlı tümörlerde yanlış pozitifleri azaltması beklenir; ancak FLAIR'de tüm tümör bölgesinin genellikle geniş ve yüksek sinyalli olması bu avantajı azaltabilmektedir. Wilcoxon testinde U-Net ile Attention U-Net arasında anlamlı fark bulunmadığından, iki aşamalı sistem için seçim doğrulama başarımının yanı sıra daha düşük parametre sayısı ve daha kısa çıkarım/eğitim süresi nedeniyle **U-Net**'ten yana kullanılmıştır.

Segmentasyon bileşenine özgü sınırlılıklar şunlardır:
1. **Eşit olmayan eğitim bütçesi:** U-Net 40 epoch (sabrı 8) bütçesiyle eğitilirken Attention U-Net ve ResUNet 20 epoch (sabrı 5) bütçesiyle eğitilmiştir. Modeller arasındaki performans farkının bir kısmı bu bütçe farkından kaynaklanabilir.
2. **Kayıt geçmişi kısıtı:** U-Net'in `gecmis.csv` dosyası eğitim sırasındaki bir oturum kesintisinde kaybolduğundan eğitim eğrisinde (`egitim_egrileri_600dpi.png`) yalnızca en iyi epoch noktası gösterilebilmiştir.
3. **Alan kayması (domain shift):** Modeller yalnızca glioma içeren BraTS verisiyle eğitildiğinden, iki aşamalı sistemde meningioma ve hipofiz tümörü içeren sınıflandırma görüntülerinde alan kayması beklenir.
4. **Sekans ve boyut kısıtı:** Sınıflandırma veri seti ağırlıklı olarak kontrastlı T1 kesitlerinden oluştuğu için FLAIR ile eğitilmiş modelin aktarımı sınırlıdır. Ayrıca 2B kesit tabanlı yaklaşım komşu kesitlerdeki 3B bağlamı kullanmaz ve her model tek bir rastgele tohumla eğitilmiştir.


---

## Kaynaklar — Tümör Segmentasyonu Bölümü 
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

*Not: Kaynak numaraları yalnızca segmentasyon bölümleri içindir; makale birleştirilirken ortak kaynakçaya göre yeniden numaralandırılmalıdır.*
