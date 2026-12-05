# Akademik Makale Taslağı (Kompakt 5 Başlıklı Yapı)

**Önerilen Makale Başlığı:**
* **Türkçe:** Beyin MR Görüntülerinde Tümör Segmentasyonu ve Çoklu Tümör Sınıflandırması İçin İki Aşamalı Derin Öğrenme Yaklaşımlarının Karşılaştırmalı Değerlendirmesi
* **İngilizce:** Comparative Evaluation of Two-Stage Deep Learning Approaches for Brain Tumor Segmentation and Multi-Class Classification in MRI

**Yazım Sırası Kuralı:** Önce `2 → 3 → 4 → 5` numaralı bölümler yazılır; tüm bulgular kesinleştikten sonra en son `1. Giriş` (3 kısa paragraf, ~200 kelime) ve `Abstract (Öz)` yazılır.

---

## Abstract (Öz) — [EN SON YAZILACAK - Dilan]
*(Amaç, kullanılan veri setleri, kıyaslanan modeller, en yüksek Dice/ROC-AUC/F1 skorları ve temel çıkarımı özetleyen 150–200 kelimelik tek paragraf.)*

## 1. Giriş (Introduction) — [2–5 BİTTİKTEN SONRA YAZILACAK - Dilan]
* **1. Paragraf (Klinik Bağlam):** Beyin tümörlerinin (Glioma, Meningioma, Pituitary) erken ve doğru ayrımının klinik önemi ve MR görüntülemenin rolü.
* **2. Paragraf (Literatür ve Yöntemsel Gerekçe):** Tek aşamalı sınıflandırma yerine tümör bölgesini önce maskeleyen (ROI) iki aşamalı yaklaşımların önemi ve veri sızıntısını önleyen hasta bazlı doğrulama düzeni.
* **3. Paragraf (Çalışmanın Amacı):** Bu çalışmada (i) segmentasyon için 3 U-Net türevinin, (ii) sınıflandırma için 3 CNN mimarisinin aynı veri ayrımları üzerinde karşılaştırılması ve uçtan uca bir sistemde birleştirilmesi. *(Not: Giriş bölümünde performans skorları ve ön işleme detayları verilmez.)*

## 2. Materyal ve Metot (Materials and Methods)
### 2.1. Veri Setleri ve Ön İşleme (Umut)
* BraTS ve Çoklu Tümör MR veri setlerinin özellikleri, tekrarlı/bozuk görüntülerin ayıklanması, hasta bazlı eğitim/doğrulama/test ayrımı, `256x256` boyutlandırma ve yoğunluk normalizasyonu.
* **[Şekil 1: Veri Akış Diyagramı ve Sınıf Dağılımı · 600 DPI]**

### 2.2. Segmentasyon, Sınıflandırma ve İki Aşamalı Sistem Mimarisi (Mehmet Ali, Emre, Dilan)
* Segmentasyon mimarileri (U-Net, Attention U-Net, ResUNet), sınıflandırma mimarileri (ResNet50, EfficientNetB0, DenseNet121) ve iki modelin uçtan uca entegrasyon akışı.
* **[Şekil 2: Önerilen İki Aşamalı Sistem Mimarisi Akış Şeması · 600 DPI]**

## 3. Deneyler ve Sonuçlar (Experiments and Results)
### 3.1. Deneysel Kurulum ve Değerlendirme Ölçütleri (Ortak)
* Google Colab GPU ortamı, eğitim hiperparametreleri, segmentasyon ölçütleri (Dice, IoU) ve sınıflandırma ölçütleri (ROC-AUC, PR-AUC, Duyarlılık, Özgüllük, F1, Cohen's κ).

### 3.2. Segmentasyon ve Sınıflandırma Performans Karşılaştırması (Mehmet Ali & Emre)
* 3 segmentasyon ve 3 sınıflandırma modelinin karşılaştırma tabloları (`ortalama ± std`).
* **[Şekil 3: ROC ve Precision–Recall (PR) Eğrileri · 600 DPI]** (Eşik bağımsız karşılaştırma)
* **[Şekil 4: Karışıklık Matrisleri ve Örnek Segmentasyon Maskeleri · 600 DPI]** (Seçilen karar eşiğindeki hata analizi ve görsel maske çıktıları)

## 4. Tartışma (Discussion)
### 4.1. Bulguların Yorumlanması ve Literatürle Karşılaştırılması (Mehmet Ali & Emre)
* Modeller arasındaki performans farklarının ve Cohen's κ uyum değerlerinin yorumlanması; benzer literatür çalışmalarıyla kıyaslama.

### 4.2. Çalışmanın Sınırlılıkları (Umut & Dilan)
* Örneklem büyüklüğü, farklı MR tarayıcı/protokollerinden (çok merkezli dış doğrulama) gelen verilerin eksikliği ve klinik karar destek sistemi olarak kullanım sınırlarının açıkça belirtilmesi.

## 5. Sonuç (Conclusion) — (Umut & Dilan)
* Çalışmanın ana bulgularını ve gelecek çalışmalarda 3B hacimsel MR analizine geçiş önerisini sunan kısa kapanış metni.
