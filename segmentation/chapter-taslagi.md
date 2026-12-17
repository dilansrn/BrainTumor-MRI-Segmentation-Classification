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

### 4.1. Tümör Segmentasyonu (Mehmet Ali Denek)

#### 4.1.1. Yöntem ve Deney Kurgusu
Tümör segmentasyonu, çok merkezli BraTS glioma MR veri seti [4–6] üzerinde iki boyutlu (2B) ikili bölütleme problemi olarak ele alınmıştır. Her hastanın FLAIR sekansından aksiyal kesitler çıkarılmıştır. Hedef maske, uzman etiketlerindeki nekrotik/kontrast tutmayan çekirdek, peritümöral ödem ve kontrast tutan tümör bölgelerinin birleşimi olan **tüm tümör (WT)** bölgesidir. Tek kanallı FLAIR girdisinin seçilmesinin nedeni, segmentasyon modelinin iki aşamalı sistemde tek bir gri tonlu MR kesitiyle çalışabilmesidir.

Yoğunluklar her hacim için yalnızca beyin vokselleri üzerinden %0,5–99,5 persentil aralığına kırpılmış ve min–max yöntemiyle [0, 1] aralığına ölçeklenmiştir. 240×240 boyutlu kesitler, maske etiketlerini enterpolasyonla bozmamak için ortalanarak sıfırla doldurulmuş ve 256×256 boyutuna getirilmiştir. Veri sızıntısını önlemek amacıyla ayrım hasta düzeyinde yapılmış (eğitim/doğrulama/test = %70/%15/%15, sabit tohum), aynı hastaya ait hiçbir kesit birden fazla kümede yer almamıştır. Eğitim ve doğrulama kümelerinde tümör içeren tüm kesitler ile bunların %15'i oranında rastgele seçilmiş tümörsüz beyin kesiti kullanılmış, beyin dokusu içermeyen kesitler elenmiştir. Eğitim sırasında yalnızca anatomik olarak makul artırımlar (sol–sağ çevirme, ±%10 yoğunluk ölçekleme) uygulanmıştır.

Üç mimari karşılaştırılmıştır: (i) **U-Net** [1]: her seviyede iki 3×3 evrişim–toplu normalizasyon–ReLU bloğu, maksimum havuzlama ve atlama bağlantılarıyla birleştirilen transpoze evrişimli kod çözücü; (ii) **Attention U-Net** [2]: U-Net'in atlama bağlantılarına, kod çözücünün kaba ölçekli özelliklerini yönlendirme sinyali olarak kullanan toplamsal dikkat kapıları eklenmiş hâli; (iii) **ResUNet** [3]: evrişim blokları yerine ön-aktivasyonlu artık bloklar [12] ve adım-2 evrişimle örnekleme azaltma kullanan kodlayıcı–kod çözücü. Adil bir karşılaştırma için üç modelde de derinlik (4 seviye) ve filtre sayıları (32–64–128–256, darboğazda 512) aynı tutulmuştur. Parametre sayıları sırasıyla [U-Net: x,xx M], [Attention U-Net: x,xx M] ve [ResUNet: x,xx M]'dir.

Tüm modeller aynı kayıp fonksiyonu (ikili çapraz entropi + Dice kaybı [11]), optimizasyon algoritması (Adam, başlangıç öğrenme hızı 10⁻³, doğrulama Dice'ı 3 epoch iyileşmediğinde yarıya indirme), toplu boyut (16) ve epoch bütçesiyle (en fazla 40 epoch, 8 epoch sabırlı erken durdurma) eğitilmiştir. Eğitim Google Colab'da NVIDIA T4 GPU üzerinde, karışık hassasiyetle (float16) yürütülmüş, her model aynı rastgele tohumla başlatılmış ve verileri aynı sırayla görmüştür.

Başarım, test hastalarının **tüm** aksiyal kesitleri modelden geçirilip tahminler hacim olarak birleştirildikten sonra hasta bazında hesaplanmıştır. Tahmin maskesi *P* ve uzman maskesi *G* için Dice = 2|P∩G| / (|P| + |G|) ve IoU (Jaccard) = |P∩G| / |P∪G| olarak tanımlanmış, sigmoid çıktıları 0,5 eşiğiyle ikili hâle getirilmiştir. Sonuçlar test hastaları üzerinden `ortalama ± standart sapma` olarak raporlanmıştır. Ayrıca 2B literatürle karşılaştırma için yalnızca tümör içeren kesitlerde kesit bazlı Dice/IoU da hesaplanmıştır. İki aşamalı sisteme aktarılacak model, test kümesine bakılmadan **doğrulama** hastalarındaki ortalama Dice'a göre seçilmiştir. Modeller arasındaki farklar, hasta bazlı Dice değerleri üzerinde Wilcoxon işaretli sıralar testi ve Holm düzeltmesiyle sınanmıştır.

#### 4.1.2. Bulgular
> *Doldurma notu: Köşeli parantezli değerler `segmentation/results/segmentasyon_sonuclari.csv` ve `istatistiksel_testler.csv` dosyalarından alınacaktır. Aynı tablo, defter çalıştırıldığında `docs/gelistirme-raporu.md` Bölüm 2'ye otomatik yazılır.*

Test kümesindeki [n] hastada üç segmentasyon modelinin hasta bazlı başarımları Tablo [X]'te verilmiştir. En yüksek ortalama Dice skoru [model adı] ile elde edilmiştir ([0,xxx ± 0,xxx]; IoU [0,xxx ± 0,xxx]). Bu modeli [ikinci model] ([0,xxx ± 0,xxx]) ve [üçüncü model] ([0,xxx ± 0,xxx]) izlemiştir. Wilcoxon işaretli sıralar testine göre [model A] ile [model B] arasındaki fark [istatistiksel olarak anlamlıdır / anlamlı değildir] (Holm düzeltmeli p = [x]). Yalnızca tümör içeren kesitlerde hesaplanan kesit bazlı Dice değerleri [U-Net: 0,xxx ± 0,xxx], [Attention U-Net: 0,xxx ± 0,xxx] ve [ResUNet: 0,xxx ± 0,xxx] olarak bulunmuştur. Doğrulama kümesindeki ortalama Dice'a göre iki aşamalı sisteme aktarılmak üzere [seçilen model] seçilmiştir.

**Tablo [X].** Segmentasyon modellerinin test kümesindeki hasta bazlı başarımı (ortalama ± std, n = [..] hasta).

| Model | Parametre (M) | Dice | IoU (Jaccard) | Eğitim süresi (dk) |
| :--- | :---: | :---: | :---: | :---: |
| U-Net | [x,xx] | [0,xxx ± 0,xxx] | [0,xxx ± 0,xxx] | [xx] |
| Attention U-Net | [x,xx] | [0,xxx ± 0,xxx] | [0,xxx ± 0,xxx] | [xx] |
| ResUNet | [x,xx] | [0,xxx ± 0,xxx] | [0,xxx ± 0,xxx] | [xx] |

Şekil [X]'te (`segmentation/segmentasyon_karsilastirma_600dpi.png`), seçilen modelin test Dice dağılımının yüksek, orta ve düşük noktalarından otomatik seçilen hastalar için orijinal FLAIR kesiti, uzman maskesi ve üç modelin tahminleri gösterilmiştir. [Görsel gözlem: ör. modellerin büyük ödemli tümörlerde sınırı başarıyla izlediği, küçük/düşük kontrastlı lezyonlarda ise eksik bölütleme ya da yanlış pozitif ürettiği örnekler].

#### 4.1.3. Literatürle Karşılaştırma ve Sınırlılıklar
> *Doldurma notu: Aşağıdaki paragraflar literatür kıyasını hazır verir. Köşeli parantezli yorumları elde edilen sıralamaya göre seçin/düzenleyin.*

Bu çalışmada en iyi tüm tümör Dice skoru [0,xxx] olarak elde edilmiştir. Literatürdeki BraTS sonuçlarıyla doğrudan karşılaştırma yapılırken deney kurgusundaki farklar dikkate alınmalıdır. Isensee vd. [7], dört MR sekansını kullanan 3B nnU-Net ile BraTS 2020 test kümesinde WT için %88,95 Dice bildirmiştir. Üç düzlemde eğitilmiş 2B U-Net topluluğu kullanan Sundaresan vd. [9] ise aynı veri setinde WT için 0,89 test Dice skoruna ulaşmıştır. Maji vd. [8], dikkat kapılarını Res-UNet omurgasıyla birleştiren ARU-GD modeliyle BraTS 2019 HGG verisinde WT için 0,911 Dice raporlamıştır. Bizimle aynı üç mimariyi (UNet, ResUNet, Attention UNet) BraTS 2020'de 3B ve dört sekansla karşılaştıran Ong vd. [10], WT Dice değerlerini sırasıyla 0,911, 0,921 ve 0,906 bulmuş ve en iyi modelin ResUNet olduğunu bildirmiştir. Bizim kurgumuz tek sekans (FLAIR), tek düzlem (aksiyal 2B) ve tek model kullandığından bu çalışmalardan daha sınırlı bir bilgiyle çalışmaktadır. Ayrıca bu çalışmaların bir kısmı BraTS'ın resmî doğrulama/test kümelerinde değerlendirilirken bizim değerlendirmemiz eğitim verisinden ayrılmış hasta bazlı bir test kümesinde yapılmıştır. Dolayısıyla elde edilen [daha düşük / benzer] skorlar beklenen aralıktadır ve sayısal farklar mimari üstünlük olarak yorumlanmamalıdır.

Modeller arası farklar incelendiğinde, [ResUNet'in] artık bağlantılarının daha derin özellik öğrenimini kolaylaştırması, Ong vd.'nin [10] bulgusuyla [uyumlu / çelişkili] bir sonuç vermiştir. Dikkat kapılarının (Attention U-Net) katkısı ise [sınırlı kalmıştır / belirgin olmuştur]. Dikkat mekanizmasının özellikle küçük ve düşük kontrastlı tümörlerde yanlış pozitifleri azaltması beklenir. Ancak FLAIR'de tüm tümör bölgesinin genellikle geniş ve yüksek sinyalli olması bu avantajı azaltabilir. Ong vd. [10] de Attention UNet'in diğer iki modelin gerisinde kaldığını raporlamıştır. Hasta bazlı Dice dağılımındaki geniş yayılım (std = [0,xxx]), başarımın özellikle küçük hacimli tümörlerde düştüğünü göstermektedir. [Wilcoxon testinde anlamlı fark bulunmaması durumunda: Modeller arasındaki ortalama farklar istatistiksel olarak anlamlı olmadığından, iki aşamalı sistem için seçim doğrulama başarımının yanı sıra parametre sayısı ve çıkarım süresi gibi pratik ölçütlerle de desteklenmiştir.]

Segmentasyon bileşenine özgü sınırlılıklar şunlardır: (i) Modeller yalnızca glioma içeren BraTS verisiyle eğitildiğinden, iki aşamalı sistemde meningioma ve hipofiz tümörü içeren sınıflandırma görüntülerinde alan kayması beklenir. Bu görüntülerde üretilen maskeler nitel olarak yorumlanmalıdır. (ii) Sınıflandırma veri seti ağırlıklı olarak kontrastlı T1 kesitlerinden oluştuğu için FLAIR ile eğitilmiş modelin bu görüntülere aktarımı sınırlıdır. (iii) 2B kesit tabanlı yaklaşım komşu kesitlerdeki 3B bağlamı kullanmaz. (iv) Her model tek bir rastgele tohumla eğitilmiştir. Farklı tohumlarla tekrarlı deneyler sonuçların kararlılığını daha iyi ortaya koyacaktır.

---

## Kaynaklar — Tümör Segmentasyonu Bölümü (Mehmet Ali Denek)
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
