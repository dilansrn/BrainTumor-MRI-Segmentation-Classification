# Tümör Segmentasyonu — 3 Model Kıyaslaması

**Sorumlu:** Mehmet Ali Denek  
**Ana dosya:** `unet_comparison.ipynb` (Google Colab, T4 GPU)

BraTS veri setinin 2B aksiyal FLAIR kesitleri üzerinde **U-Net**, **Attention U-Net** ve **ResUNet** modelleri aynı hasta bazlı eğitim / doğrulama / test ayrımıyla eğitilir. Modeller hasta bazlı Dice ve IoU ile karşılaştırılır. En iyi model iki aşamalı sisteme aktarılmak üzere kaydedilir.

## Çalıştırma

1. Colab'da *Çalışma zamanı → Çalışma zamanı türünü değiştir → T4 GPU* seçin.
2. Defterin **Ayarlar** hücresinde iki yolu kontrol edin:
   - `PROJE_KOKU`: Drive'daki proje klasörü (varsayılan `MyDrive/BrainTumor-MRI-Segmentation-Classification`)
   - `BRATS_KLASORU`: BraTS eğitim verisi (vaka klasörleri; alt klasörler de taranır). Veri Drive'da değilse Kaggle hücresiyle (`KAGGLE_ILE_INDIR = True`) yerel diske indirilebilir.
3. Önce `HIZLI_TEST = True` ile tüm hücreleri çalıştırın: 20 hasta ve 2 epoch kullanılır. Çıktılar `_hizli_test` ekiyle kaydedilir ve rapora yazılmaz.
4. Akış sorunsuzsa `HIZLI_TEST = False` yapıp tam deneyi çalıştırın. Her model bittiğinde ağırlıkları `saved_models/seg_checkpoints/` altına kaydedilir. Oturum koparsa defter yeniden çalıştırıldığında biten modeller atlanır.

Desteklenen veri adlandırmaları: BraTS 2020/2021 (`*_flair.nii[.gz]`, `*_seg.nii[.gz]`) ve BraTS 2023+ (`*-t2f.nii.gz`, `*-seg.nii.gz`). BraTS 2020'deki hatalı adlandırılmış etiket dosyası (`W39_1998.09.19_Segm.nii`) da tanınır.

## Deney kurgusu (özet)

| Ayar | Değer |
|---|---|
| Girdi | FLAIR, tek kanal, 256×256 (240×240 → ortalanmış sıfır dolgu) |
| Hedef | Tüm tümör (WT: etiket > 0), ikili maske |
| Normalizasyon | Hacim bazında beyin vokselleri %0,5–99,5 persentil kırpma + min–max |
| Ayrım | Hasta bazlı %70 / %15 / %15, tohum 42 (`splits/brats_hasta_bazli_ayrim.csv`) |
| Kesit seçimi (eğitim/doğrulama) | Tümörlü tüm kesitler + bunların %15'i kadar tümörsüz beyin kesiti |
| Ortak mimari ayarı | 4 seviye, filtreler 32–64–128–256, darboğaz 512, sigmoid çıktı |
| Kayıp / optimizasyon | BCE + Dice kaybı, Adam 1e-3, batch 16, en fazla 40 epoch, erken durdurma (sabır 8) |
| Değerlendirme | Test hastalarının tüm kesitleri → hasta bazlı 3B Dice ve IoU (ortalama ± std); ek olarak tümörlü kesitlerde kesit bazlı Dice ve IoU |
| Model seçimi | Doğrulama hastalarında en yüksek ortalama Dice (test kümesine bakılmaz) |
| İstatistik | Wilcoxon işaretli sıralar testi (hasta bazlı Dice), Holm düzeltmesi |

Girdi modalitesi ve hedef bölge ayarlardan tek satırla değiştirilebilir: `GIRDI_MODALITELERI = ["t1ce"]` veya 4 kanal, `HEDEF_BOLGE = "TC"/"ET"`.

## Çıktılar

| Dosya | İçerik |
|---|---|
| `segmentasyon_karsilastirma_600dpi.png` | MR + gerçek maske + 3 modelin tahmini (makale 4.1.2) |
| `egitim_egrileri_600dpi.png` | Eğitim/doğrulama kaybı ve doğrulama Dice eğrileri |
| `dice_iou_kutu_grafigi_600dpi.png` | Test hastalarında hasta bazlı Dice/IoU dağılımı |
| `results/segmentasyon_sonuclari.csv` / `.md` | Karşılaştırma tablosu (ortalama ± std, parametre, süre) |
| `results/hasta_bazli_metrikler.csv`, `results/kesit_bazli_metrikler.csv` | Ham metrikler |
| `results/istatistiksel_testler.csv` | Wilcoxon p-değerleri (Holm düzeltmeli) |
| `results/veri_istatistikleri.json` | Ham/elenen/seçilen kesit ve hasta sayıları (rapor Bölüm 1 için Umut'la paylaşılabilir) |
| `../saved_models/best_segmentation.h5` (+ `.keras`, `_meta.json`) | Seçilen model ve ön işleme sözleşmesi |
| `../docs/gelistirme-raporu.md` | Bölüm 2 tablosu otomatik doldurulur |

## Ekip arayüzleri

**Umut (ortak hasta ayrımı):** `data_preprocessing/processed/brats_patient_split.csv` dosyası oluşturulursa (sütunlar `patient_id,split`; `split` ∈ `train`/`val`/`test`), defter kendi ayrımı yerine bu dosyayı kullanır.

**Dilan (iki aşamalı sistem):** Model yalnızca yerleşik Keras katmanlarından oluşur, bu yüzden özel nesne tanımlamadan yüklenebilir:

```python
import keras, numpy as np
model = keras.models.load_model("saved_models/best_segmentation.h5", compile=False)
# gri: 256x256 uint8 aksiyal MR kesiti, beyin dışı arka plan 0 (anterior yukarıda)
x = gri.astype("float32")[None, ..., None] / 255.0      # (1, 256, 256, 1)
maske = model.predict(x, verbose=0)[0, ..., 0] > 0.5      # (256, 256) bool
```

Eğitim ön işlemesinin ayrıntıları `best_segmentation_meta.json` içindedir. Model yalnızca glioma (BraTS) ve FLAIR ile eğitildiği için meningioma/hipofiz görüntülerinde ve kontrastlı T1 kesitlerinde maskeler alan kayması nedeniyle daha az güvenilirdir. Demo metninde bu durum belirtilmelidir.

## Makale

`docs/chapter-taslagi.md` → **4.1 Tümör Segmentasyonu**: 4.1.1 (Yöntem ve Deney Kurgusu), 4.1.2 (Bulgular) ve 4.1.3 (Literatürle Karşılaştırma ve Sınırlılıklar) taslakları ile kaynakça hazırdır. 4.1.2 ve 4.1.3'teki köşeli parantezli değerler deney sonrası `results/` dosyalarından doldurulacaktır.
