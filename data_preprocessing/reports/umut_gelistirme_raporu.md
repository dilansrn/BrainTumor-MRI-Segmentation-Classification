# Veri Ön İşleme Geliştirme Raporu

**Sorumlu:** Umut Ulaş Sayın

## 1\. Segmentasyon Veri Seti (BraTS 2020\)

- Hasta sayısı: 368  
- Ham kesit sayısı: 57040  
- Elenen boş kesit: 6280  
- Elenen tekrarlı kesit: 1  
- Nihai kesit sayısı: 50759  
- Eğitim: 35431 kesit  
- Doğrulama: 7577 kesit  
- Test: 7751 kesit  
- Hasta çakışması: 0  
- Gruplar arası birebir tekrar: 0  
- MR sekansları: T1, T1ce, T2, FLAIR

## 2\. Sınıflandırma Veri Seti

- Figshare: 233 hasta, 3064 görüntü  
- Gazi Brains 2020: 12 sağlıklı hasta, 242 görüntü  
- Toplam görüntü: 3306  
- Eğitim: 2286  
- Doğrulama: 539  
- Test: 481

| Sınıf | Train | Val | Test | Toplam |
| :---- | ----: | ----: | ----: | ----: |
| Glioma | 982 | 236 | 208 | 1426 |
| Meningioma | 496 | 100 | 112 | 708 |
| No Tumor | 162 | 40 | 40 | 242 |
| Pituitary | 646 | 163 | 121 | 930 |

## 3\. Ön İşleme Yöntemleri

- Hasta bazlı veri ayrımı  
- SHA-256 ile birebir tekrar kontrolü  
- 256x256 piksel boyutlandırma  
- Min-Max normalizasyonu (0-1)  
- Maskelerde nearest-neighbor interpolasyonu  
- NPY ve sıkıştırılmış NPZ kayıt formatları  
- Random seed: 42

## 4\. Üretilen Görseller

- veri\_akisi\_600dpi.png  
- sinif\_dagilimi\_600dpi.png

## 5\. Sınırlılıklar

- Sınıflar arasında örneklem dengesizliği bulunmaktadır.  
- No Tumor sınıfı yalnızca 12 hastadan oluşmaktadır.  
- Tümörlü ve tümörsüz verilerin farklı kaynaklardan gelmesi kaynak yanlılığı oluşturabilir.  
- Birebir tekrar kontrolü, benzer görüntülerin tamamının tespit edildiğini garanti etmez.  
- Çok merkezli bağımsız dış doğrulama yapılmamıştır.  
- Dört sınıflı değerlendirme keşifsel niteliktedir.  
- Klinik kullanıma yönelik doğrulama yapılmamıştır.