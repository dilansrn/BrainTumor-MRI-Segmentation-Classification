# Derin Öğrenme Yöntemleriyle Beyin MR Görüntülerinde Tümör Segmentasyonu ve Sınıflandırılması

Bu proje; Manyetik Rezonans (MR) görüntüleri üzerinde derin öğrenme yöntemleri kullanarak beyin tümörlerinin piksel düzeyinde bölütlenmesini (**Segmentasyon**) ve tümör türünün (**Glioma, Meningioma, Pituitary ve Sağlıklı**) belirlenmesini (**Sınıflandırma**) amaçlayan akademik bir çalışmadır.

## Ekip Üyeleri ve Sorumluluk Alanları
* **Dilan Şirin:** Sistem Mimarisi, İki Aşamalı Entegrasyon (`pipeline_and_demo/`), Demo Arayüzü, Giriş & Abstract
* **Mehmet Ali Denek:** Tümör Segmentasyonu — BraTS üzerinde 3 Model Kıyaslaması (`segmentation/`)
* **Emre Bilici:** Çoklu Tümör Sınıflandırma — 3 CNN Mimarisi Kıyaslaması (`classification/`)
* **Umut Ulaş Sayın:** Hasta Bazlı Veri Ön İşleme (`data_preprocessing/`), Literatür Matrisi & Raporlama (`docs/`)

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
