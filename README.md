 Akıllı Fatura ve OCR Otomasyon Sistemi (v2.0)

Bu proje, işletmelerin fatura giriş süreçlerini dijitalleştirmek, manuel veri giriş hatalarını en aza indirmek ve Tek Düzen Hesap Planı (TDHP) standartlarına uygun veri yapılandırması sağlamak amacıyla geliştirilmiş, modüler mimariye sahip bir Python otomasyonudur.

Sistem, Hibrit Ayrıştırma (Hybrid Parsing) teknolojisi kullanarak PDF faturaları, görüntü dosyalarını veya IP Kamera üzerinden okutulan karekodları analiz eder; QR kod verisi varsa doğrudan, yoksa OCR (Optik Karakter Tanıma) motorunu devreye sokarak veriyi işler.

- Temel Özellikler

Çoklu Veri Giriş Yöntemi:

Toplu İşleme: Klasör bazlı çoklu PDF/Resim yükleme ve kuyruk yapısı.

Canlı Akış Analizi: DroidCam veya IP kameralar (Port: 4747) üzerinden gerçek zamanlı QR kod yakalama.

- Akıllı OCR Motoru (ocr_engine):

Görüntü ön işleme (Gri tonlama, Zoom, Threshold) ile düşük kaliteli görsellerde bile yüksek başarı.

Tesseract OCR entegrasyonu ile metin tabanlı veri kazıma.

PyMuPDF (Fitz) ile vektörel PDF analizi.

- Veri Normalizasyonu:

Farklı formatlardaki ham verileri (JSON, Dictionary, URL Query) standart sütunlara (Vergi No, Tutar, Tarih) dönüştürür.

- Güvenli Veritabanı Yönetimi:

Excel tabanlı kalıcı depolama.

Dosya kilitli (açık) durumdayken veri kaybını önleyen permission kontrol mekanizması.

- Teknik Mimari ve Dosya Yapısı:

Proje, Sorumlulukların Ayrılığı (SoC) ilkesine göre modüler parçalara ayrılmıştır:

qr-kod-fatura/
├── app.py              # Frontend (UI): Streamlit arayüzü ve oturum yönetimi
├── ocr_engine.py       # Backend (Logic): Görüntü işleme, QR çözme ve Tesseract işlemleri
├── db_manager.py       # Persistence: Excel okuma/yazma ve hata yönetimi
├── utils.py            # Helpers: Regex, IP doğrulama ve veri temizleme fonksiyonları
├── requirements.txt    # Bağımlılıklar listesi
├── run.py              # Başlatıcı: Uygulamayı sarmalayan giriş noktası
└── fatura_gecmisi.xlsx # Veritabanı (Otomatik oluşturulur)


⚙️ Kurulum ve Gereksinimler

Projeyi yerel ortamınızda çalıştırmak için aşağıdaki adımları izleyin.

1. Ön Hazırlık (Zorunlu)

Sistemin görüntü işleyebilmesi için Tesseract OCR motorunun kurulu olması gerekmektedir.

Windows için: Tesseract-OCR İndir

Önemli: Kurulumdan sonra ocr_engine.py dosyası standart yolları (C:\Program Files\Tesseract-OCR\tesseract.exe) otomatik tarar. Farklı bir dizine kurulum yaparsanız kodu güncellemeniz gerekebilir.

2. Depoyu Klonlayın ve Bağımlılıkları Yükleyin

git clone [https://github.com/KULLANICI_ADINIZ/akilli-fatura-otomasyonu.git](https://github.com/KULLANICI_ADINIZ/akilli-fatura-otomasyonu.git)
cd akilli-fatura-otomasyonu

# Sanal ortam oluşturma (Önerilen)
python -m venv venv

# Windows aktivasyon:
venv\Scripts\activate
# Mac/Linux aktivasyon:
source venv/bin/activate

# Kütüphaneleri yükleme
pip install -r requirements.txt


▶️ Kullanım

- Uygulamayı başlatmak için terminalde aşağıdaki komutu çalıştırın:

streamlit run app.py

Alternatif olarak python run.py komutu da kullanılabilir.

Modlar Arası Geçiş

- Dosya Yükleme (Toplu):

Arayüzden "Dosya Yükleme" seçeneğini işaretleyin.

PDF veya Resim dosyalarını sürükleyip bırakın.

"Analizi Başlat" butonuna basın; sistem sırayla işleyip önizleme tablosuna ekleyecektir.

- Canlı Kamera (Tekli):

Telefonunuzda DroidCam uygulamasını açın.

Bilgisayar ve Telefonun aynı Wi-Fi ağında olduğundan emin olun.

Uygulamadaki IP sonunu girin (Örn: 192.168.1.XX için XX).

QR kodu kameraya gösterin, otomatik yakalama ve ayrıştırma yapılacaktır.

📝 Lisans

Bu proje MIT Lisansı altında lisanslanmıştır. Detaylar için LICENSE dosyasına bakınız.

© 2025 Emirhan TORUN | Akıllı Fatura Otomasyonu