# Proje Geliştirme Raporu (Canlı Deney ve Süreç Kaydı)

Bu dosya; veri ön işleme, model eğitimi ve değerlendirme süreçlerinde elde edilen tüm sayısal bulguların ve **600 DPI** görsellerin makale yazımından önce eksiksiz belgelenmesi için kullanılır.

## 1. Veri Kaynağı ve Ön İşleme Özeti (Umut Ulaş Sayın)

### 1.1. Segmentasyon veri seti (BraTS 2020)

Kaggle üzerinden temin edilen BraTS 2020 kopyasında maskesi bulunan 368 hasta işlendi. T1, T1ce, T2 ve FLAIR sekansları birlikte kullanıldı. Maskesiz vakalar bu iş akışına dahil edilmedi.

| Ölçüt | Sonuç |
| :--- | ---: |
| Maskeli hasta sayısı | 368 |
| Başlangıç ham kesit sayısı | 57.040 |
| Elenen tamamen boş kesit | 6.280 |
| Elenen birebir tekrarlı kesit | 1 |
| İşlenen hatalı hasta | 0 |
| Nihai kesit sayısı | 50.759 |
| Hasta bazlı gruplar arası çakışma | 0 |
| Gruplar arası tespit edilen birebir tekrar | 0 |

| Veri grubu | Hasta | Ham kesit | Elenen boş kesit | Elenen tekrar | Nihai kesit |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Eğitim | 257 | 39.835 | 4.403 | 1 | 35.431 |
| Doğrulama | 55 | 8.525 | 948 | 0 | 7.577 |
| Test | 56 | 8.680 | 929 | 0 | 7.751 |
| **Toplam** | **368** | **57.040** | **6.280** | **1** | **50.759** |

Dört MR sekansının boyut, sonlu değer ve afin dönüşüm uyumu kontrol edildi. Tüm kanalları boş olan kesitler elendi; tümör içermeyen fakat beyin dokusu bulunan kesitler korundu. İşlenmiş dört kanallı görüntülerde SHA-256 ile birebir tekrar kontrolü yapıldı. Eğitim grubunda bulunan bir tekrar, maskelerin de aynı olduğu doğrulandıktan sonra çıkarıldı.

### 1.2. Çoklu tümör sınıflandırma veri seti (Figshare ve Gazi Brains 2020)

Figshare veri setindeki 233 hastaya ait 3.064 MR görüntüsü incelendi. Uygulanan ham görüntü kontrollerinde bozuk/geçersiz veya birebir tekrarlı örnek bulunmadı. No Tumor sınıfı için Gazi Brains 2020 kaynağından, çalışma kodunda sağlıklı olarak kabul edilen 12 kontrastlı T1 vakasından 242 uygun kesit elde edildi. Bu vakaların sağlıklı etiketlerinin kaynak belgesiyle kesin doğrulaması henüz tamamlanmamıştır. Gazi kaynağındaki filtreleme öncesi ham kesit sayısı ve elenen kesitlerin ayrı sayıları mevcut deney çıktılarında kaydedilmediğinden burada raporlanmamıştır.

| Sınıf | Eğitim | Doğrulama | Test | Toplam |
| :--- | ---: | ---: | ---: | ---: |
| Glioma | 982 | 236 | 208 | 1.426 |
| Meningioma | 496 | 100 | 112 | 708 |
| Pituitary | 646 | 163 | 121 | 930 |
| No Tumor (etiket doğrulaması bekliyor) | 162 | 40 | 40 | 242 |
| **Toplam** | **2.286** | **539** | **481** | **3.306** |

| Kaynak | Eğitim hastası | Doğrulama hastası | Test hastası | Toplam |
| :--- | ---: | ---: | ---: | ---: |
| Figshare | 163 | 35 | 35 | 233 |
| Gazi Brains 2020 | 8 | 2 | 2 | 12 |

Hasta kimliklerine dayalı ayrım her kaynak içinde yapıldı. Figshare ayrımında sınıf etiketlerine göre tabakalama uygulandı. Gazi kesitleri için mevcut Figshare görüntüleriyle ve kendi aralarında işlenmiş görüntü düzeyinde birebir tekrar kontrolü yapıldı. Kaynaklar arası hasta kimliği eşdeğerliği ve yakın benzerlikteki görüntüler ayrıca doğrulanmadı.

### 1.3. Ön işleme ve kayıt yöntemleri

- Hasta bazlı eğitim/doğrulama/test ayrımı; hedef oran yaklaşık %70/%15/%15, rastgelelik tohumu 42.
- Görüntüler 256 × 256 piksele yeniden boyutlandırıldı. Figshare için alan tabanlı, BraTS ve Gazi için doğrusal interpolasyon kullanıldı.
- Her kesitte (BraTS için her kanalda ayrı ayrı) Min-Max normalizasyonu ile yoğunluk değerleri [0, 1] aralığına ölçeklendirildi; paydada 10⁻⁸ sabiti kullanıldı.
- BraTS maskeleri en yakın komşu interpolasyonu ile yeniden boyutlandırıldı; 0, 1, 2 ve 4 etiketleri korundu.
- Sınıflandırma girdileri tek kanallı float32 `.npy`; segmentasyon girdileri dört kanallı float16, maskeleri uint8 olan hasta bazlı sıkıştırılmış `.npz` dosyaları olarak saklandı.
- Büyük görüntü dosyaları Google Drive'da; kod, toplu istatistikler ve akademik görseller GitHub'da tutulacak şekilde düzenlendi. Hasta bazlı ayrım listeleri herkese açık depoya eklenmemelidir.

### 1.4. Üretilen çıktılar

- [Veri akış diyagramı (600 DPI)](../data_preprocessing/reports/veri_akisi_600dpi.png)
- [Sınıf dağılım grafiği (600 DPI)](../data_preprocessing/reports/sinif_dagilimi_600dpi.png)
- [Nihai sınıf dağılım tablosu](../data_preprocessing/reports/final_sinif_dagilimi.csv)
- [Figshare temizleme raporu](../data_preprocessing/reports/figshare_temizleme_raporu.csv)
- [Ayrıntılı ön işleme raporu](../data_preprocessing/reports/umut_gelistirme_raporu.md)

### 1.5. Sınırlılıklar ve açık kontroller

No Tumor örneklerinin az sayıda hastadan ve diğer sınıflardan farklı bir kaynaktan gelmesi, modelin tümör bulguları yerine kaynak veya çekim özelliklerini öğrenmesine neden olabilir. Gazi etiketleri doğrulanmadan dört sınıflı sonuçlar kesin kabul edilmemelidir. Birebir tekrar kontrolü yakın kopyaları veya kaynaklar arası hasta örtüşmesini dışlamaz. Bağımsız dış doğrulama ve klinik doğrulama yapılmamıştır. Ayrıca dört kanallı BraTS girdisi ile tek kanallı sınıflandırma girdisinin ROI tabanlı sistemde nasıl uyumlandırılacağı model entegrasyonu sırasında doğrulanmalıdır. Model performans değerleri bu ön işleme raporunun kapsamı dışındadır.

## 2. Segmentasyon Deneysel Bulguları (Mehmet Ali Denek)
Aynı veri bölmeleri üzerinde 3 mimari karşılaştırılmıştır:
| Model | Dice Score (Ort ± Std) | IoU / Jaccard (Ort ± Std) | Eğitim Süresi / Notlar |
| :--- | :---: | :---: | :--- |
| U-Net (Temel Model) | `[0.xxx ± 0.xxx]` | `[0.xxx ± 0.xxx]` | `[Not]` |
| Attention U-Net | `[0.xxx ± 0.xxx]` | `[0.xxx ± 0.xxx]` | `[Not]` |
| ResUNet | `[0.xxx ± 0.xxx]` | `[0.xxx ± 0.xxx]` | `[Not]` |

* **Üretilen Görsel (600 DPI):** `segmentation/segmentasyon_karsilastirma_600dpi.png`

## 3. Sınıflandırma Deneysel Bulguları (Emre Bilici)
Aynı sızıntısız veri bölmeleri (`val` seti `train`den %15 stratified olarak ayrılmıştır; doğrulama doğrulukları %92.61–%96.07 aralığındadır) üzerinde 3 CNN mimarisi iki aşamalı (ısınma + son %50 katman fine-tuning, CosineDecay ve `class_weight`) Transfer Öğrenme ile karşılaştırılmıştır:

| Model | ROC-AUC | PR-AUC | Duyarlılık (Recall) | Özgüllük (Specificity) | Kesinlik (Precision) | F1-Skoru | Doğruluk (Accuracy) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| DenseNet121 | 0.9376 | 0.8821 | 0.8053 | 0.9348 | 0.8346 | 0.7908 | 0.8096 |
| ResNet50 | 0.9332 | 0.8804 | 0.7971 | 0.9322 | 0.8574 | 0.7869 | 0.8046 |
| EfficientNetB0 | 0.9300 | 0.8762 | 0.7892 | 0.9270 | 0.8369 | 0.7762 | 0.7893 |

* **Modeller Arası Uyum (Cohen's κ):**
  * ResNet50 – DenseNet121: `κ = 0.8439`
  * EfficientNetB0 – DenseNet121: `κ = 0.8011`
  * ResNet50 – EfficientNetB0: `κ = 0.7658`
* **Seçilen En İyi Model:** `DenseNet121` (Macro F1: `0.7908`, ROC-AUC: `0.9376`, Accuracy: `%80.96`) → `saved_models/best_classifier.h5`
* **Üretilen Görseller (600 DPI):** `classification/results/roc_pr_600dpi.png`, `classification/results/karisiklik_matrisleri_600dpi.png`

## 4. İki Aşamalı Sistem Entegrasyonu (Dilan Şirin)
* Seçilen en iyi segmentasyon modeli + en iyi sınıflandırma modeli uçtan uca bağlandı.
* Ortalama tek görüntü çıkarım (inference) süresi: `[xx ms]`
* **Üretilen Görsel (600 DPI):** `pipeline_and_demo/sistem_mimarisi_600dpi.png`
