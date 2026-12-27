# Derin Öğrenme Yöntemleriyle Beyin MR Görüntülerinde Tümör Segmentasyonu ve Sınıflandırılması

Bu proje; Manyetik Rezonans (MR) görüntüleri üzerinde derin öğrenme yöntemleri kullanarak beyin tümörlerinin piksel düzeyinde bölütlenmesini (**Segmentasyon**) ve tümör türünün (**Glioma, Meningioma, Pituitary ve Sağlıklı**) belirlenmesini (**Sınıflandırma**) amaçlayan akademik bir çalışmadır.

## Ekip Üyeleri ve Sorumluluk Alanları
- **Dilan Şirin:** Sistem Mimarisi, İki Aşamalı Entegrasyon (`pipeline_and_demo/`), Demo Arayüzü, Giriş & Abstract
- **Mehmet Ali Denek:** Tümör Segmentasyonu — BraTS üzerinde 3 Model Kıyaslaması (`segmentation/`)
- **Emre Bilici:** Çoklu Tümör Sınıflandırma — 3 CNN Mimarisi Kıyaslaması (`classification/`)
- **Umut Ulaş Sayın:** Hasta Bazlı Veri Ön İşleme (`data_preprocessing/`), Literatür Matrisi & Raporlama (`docs/`)

## Klasör Yapısı
```text
BrainTumor-MRI-Segmentation-Classification/
├── data_preprocessing/
│   ├── raw/               # Ham MR kesitleri (Google Drive'da tutulur)
│   ├── processed/         # Hasta bazlı ayrılmış, 256x256 normalize veriler
│   └── reports/           # Veri temizleme raporları ve 600 DPI Veri Akış Diyagramı
├── segmentation/          # U-Net, Attention U-Net ve ResUNet eğitim & karşılaştırma kodları
├── classification/        # ResNet50, EfficientNetB0 ve DenseNet121 eğitim & karşılaştırma kodları
├── pipeline_and_demo/     # İki aşamalı (Cascaded) entegrasyon akışı ve demo arayüzü
├── saved_models/          # En iyi model ağırlıkları (.gitignore ile büyük dosyalar hariç tutulur)
└── docs/                  # Görev dağılımı, literatür matrisi, geliştirme raporu ve makale taslağı
```

## Temel Çalışma İlkeleri
1. **Veri Sızıntısını Önleme:** Aynı hastaya ait ardışık MR dilimlerinin hem eğitim hem test setine düşmesini engellemek için hasta bazlı (patient-level) ayrım uygulanır.
2. **Çoklu Model Kıyaslaması:** Hem segmentasyon hem sınıflandırma aşamasında aynı veri ayrımları üzerinde 3 farklı mimari yarıştırılarak en iyi model gerekçeli biçimde seçilir.
3. **Yayın Kalitesinde Görseller:** Tüm grafikler (Veri Akışı, ROC-PR eğrileri, Karışıklık Matrisleri) **600 DPI** çözünürlükte üretilir.
4. **Canlı Raporlama ve Ters Sıralı Makale:** Tüm bulgular eşzamanlı olarak `docs/gelistirme-raporu.md` dosyasına işlenir; makalede önce `2 → 3 → 4 → 5` numaralı bölümler yazılır, en son `1. Giriş` (~200 kelime) ve `Abstract` tamamlanır.
5. ## Güncel Model Sonuçları

### 1. Tümör Segmentasyonu (BraTS 2020, 56 Test Hastası)

| Model | Parametre (M) | Dice | IoU (Jaccard) | Epoch Bütçesi / Tamamlanan (En İyi) | Eğitim Süresi (dk) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **U-Net** *(Seçilen)* | 7,77 | **0,859** | **0,767** | 40/8 — 32 epoch (en iyi: 24) | 79,7 |
| Attention U-Net | 8,12 | 0,855 | 0,765 | 20/5 — 20 epoch (en iyi: 16) | 167,9 |
| ResUNet | 8,30 | 0,843 | 0,743 | 20/5 — 8 epoch (en iyi: 3) | 86,4 |

* U-Net ile Attention U-Net arasında istatistiksel olarak anlamlı bir fark bulunmamıştır ($p = 0,65$); iki model benzer sonuç vermiştir.
* ResUNet, diğer iki modelin az ancak istatistiksel olarak anlamlı biçimde gerisinde kalmıştır.
* U-Net 40/8, Attention U-Net ve ResUNet ise 20/5 epoch bütçesiyle eğitilmiştir; performans farkının bir kısmı bu bütçe farkından kaynaklanabilir.

### 2. Tümör Sınıflandırması (Bağımsız Test Kümesi, n = 394)

| Model | ROC-AUC | PR-AUC | Recall | Specificity | Precision | F1-Score (Macro) | Accuracy |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **DenseNet121** *(Seçilen)* | **0,9376** | **0,8821** | **0,8053** | **0,9348** | 0,8346 | **0,7908** | **0,8096** |
| ResNet50 | 0,9332 | 0,8804 | 0,7971 | 0,9322 | **0,8574** | 0,7869 | 0,8046 |
| EfficientNetB0 | 0,9300 | 0,8762 | 0,7892 | 0,9270 | 0,8369 | 0,7762 | 0,7893 |

