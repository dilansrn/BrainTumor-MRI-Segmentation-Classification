# Proje Geliştirme Raporu (Canlı Deney ve Süreç Kaydı)

Bu dosya; veri ön işleme, model eğitimi ve değerlendirme süreçlerinde elde edilen tüm sayısal bulguların ve **600 DPI** görsellerin makale yazımından önce eksiksiz belgelenmesi için kullanılır.

## 1. Veri Kaynağı ve Ön İşleme Özeti (Umut Ulaş Sayın)
* **Segmentasyon Veri Seti (BraTS):**
  * Başlangıç ham kesit sayısı: `[Giriniz]`
  * Elenen boş/bozuk kesit sayısı: `[Giriniz]`
  * Hasta bazlı ayrım sonrası Eğitim / Doğrulama / Test kesit sayıları: `[Giriniz]`
* **Çoklu Tümör Sınıflandırma Veri Seti (Kaggle / Figshare):**
  * Başlangıç ham görüntü sayısı: `[Giriniz]`
  * Ayıklanan tekrar/bozuk görüntü sayısı: `[Giriniz]`
  * Sınıf dağılımı (Glioma / Meningioma / Pituitary / No Tumor): `[Giriniz]`
* **Üretilen Görsel:** `data_preprocessing/reports/veri_akisi_600dpi.png`

## 2. Segmentasyon Deneysel Bulguları (Mehmet Ali Denek)
Aynı veri bölmeleri üzerinde 3 mimari karşılaştırılmıştır:
| Model | Dice Score (Ort ± Std) | IoU / Jaccard (Ort ± Std) | Eğitim Süresi / Notlar |
| :--- | :---: | :---: | :--- |
| U-Net (Temel Model) | `[0.xxx ± 0.xxx]` | `[0.xxx ± 0.xxx]` | `[Not]` |
| Attention U-Net | `[0.xxx ± 0.xxx]` | `[0.xxx ± 0.xxx]` | `[Not]` |
| ResUNet | `[0.xxx ± 0.xxx]` | `[0.xxx ± 0.xxx]` | `[Not]` |

* **Üretilen Görsel (600 DPI):** `segmentation/segmentasyon_karsilastirma_600dpi.png`
* **Kod:** `segmentation/unet_comparison.ipynb` — tablo satırları ve aşağıdaki ayrıntı bloğu defter tam modda çalıştırıldığında otomatik doldurulur (değerlendirme: test hastaları üzerinden hasta bazlı 3B Dice/IoU).

## 3. Sınıflandırma Deneysel Bulguları (Emre Bilici)
Aynı veri bölmeleri üzerinde 3 CNN mimarisi karşılaştırılmıştır (Karar eşiği ve çoklu sınıf metrikleri):
| Model | ROC-AUC | PR-AUC | Duyarlılık (Recall) | Özgüllük (Specificity) | Kesinlik (Precision) | F1-Skoru | Doğruluk (Accuracy) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| ResNet50 | `[0.xxx]` | `[0.xxx]` | `[0.xxx]` | `[0.xxx]` | `[0.xxx]` | `[0.xxx]` | `[0.xxx]` |
| EfficientNetB0 | `[0.xxx]` | `[0.xxx]` | `[0.xxx]` | `[0.xxx]` | `[0.xxx]` | `[0.xxx]` | `[0.xxx]` |
| DenseNet121 | `[0.xxx]` | `[0.xxx]` | `[0.xxx]` | `[0.xxx]` | `[0.xxx]` | `[0.xxx]` | `[0.xxx]` |

* **Modeller Arası Uyum (Cohen's κ):**
  * ResNet50 – EfficientNetB0: `κ = [0.xxx]`
  * ResNet50 – DenseNet121: `κ = [0.xxx]`
  * EfficientNetB0 – DenseNet121: `κ = [0.xxx]`
* **Üretilen Görseller (600 DPI):** `classification/roc_pr_600dpi.png`, `classification/karisiklik_matrisleri_600dpi.png`

## 4. İki Aşamalı Sistem Entegrasyonu (Dilan Şirin)
* Seçilen en iyi segmentasyon modeli + en iyi sınıflandırma modeli uçtan uca bağlandı.
* Ortalama tek görüntü çıkarım (inference) süresi: `[xx ms]`
* **Üretilen Görsel (600 DPI):** `pipeline_and_demo/sistem_mimarisi_600dpi.png`
