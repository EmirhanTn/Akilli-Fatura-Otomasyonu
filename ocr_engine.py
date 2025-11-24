import cv2
import numpy as np
from pyzbar.pyzbar import decode
import fitz  # PyMuPDF
import pytesseract
import os
from datetime import datetime
import utils  # Kendi yazdığımız utils.py modülü

# --- Tesseract Ayarı (Dinamik) ---
tesseract_yol_adaylari = [
    r'C:\Program Files\Tesseract-OCR\tesseract.exe',
    r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
    r'/usr/bin/tesseract', # Linux
    r'/usr/local/bin/tesseract' # Mac
]

found_tesseract = False
for path in tesseract_yol_adaylari:
    if os.path.exists(path):
        pytesseract.pytesseract.tesseract_cmd = path
        found_tesseract = True
        break

if not found_tesseract:
    print("UYARI: Tesseract exe bulunamadı. Sistem PATH kullanılacak.")

def pdf_to_image(uploaded_file):
    """PDF dosyasının ilk sayfasını yüksek çözünürlüklü resme çevirir."""
    doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
    page = doc[0] # Sadece ilk sayfa
    mat = fitz.Matrix(2, 2) # Zoom katsayısı (2x kalite)
    pix = page.get_pixmap(matrix=mat)
    img_data = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)
    
    if pix.n == 4: img_data = cv2.cvtColor(img_data, cv2.COLOR_RGBA2BGR)
    else: img_data = cv2.cvtColor(img_data, cv2.COLOR_RGB2BGR)
    
    return img_data

def process_file(file_bytes=None, is_pdf=False, pdf_file=None, dosya_adi="Bilinmiyor", cv2_image=None, qr_icerik_override=None):
    """
    Ana işlem fonksiyonu.
    Girdiyi alır -> Görüntüye çevirir -> QR arar -> (Bulamazsa) OCR yapar -> Veriyi temizler.
    """
    img = None
    if cv2_image is not None: 
        img = cv2_image 
    elif is_pdf: 
        img = pdf_to_image(pdf_file)
    else:
        file_bytes = np.asarray(bytearray(file_bytes.read()), dtype=np.uint8)
        img = cv2.imdecode(file_bytes, 1)

    # Görüntü kopyası ve gri tonlama
    gray_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    ham_sonuc = {}
    found_qr = False
    
    # 1. YÖNTEM: QR KOD TARAMA
    if qr_icerik_override:
        # Eğer kamera zaten QR'ı bulup metni gönderdiyse
        ham_sonuc.update(utils.qr_cozumle_master(qr_icerik_override))
        ham_sonuc["Durum"] = "Başarılı"
        found_qr = True
    else:
        # Görüntü üzerinde QR ara (Normal, Zoom ve Threshold varyasyonlarıyla)
        deneme_listesi = [
            ("Normal", gray_img), 
            ("Zoom", cv2.resize(gray_img, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)), 
            ("Threshold", cv2.threshold(gray_img, 128, 255, cv2.THRESH_BINARY)[1])
        ]
        
        for _, processed_img in deneme_listesi:
            kodlar = decode(processed_img)
            if kodlar:
                qr_raw = kodlar[0].data.decode('utf-8')
                ham_sonuc.update(utils.qr_cozumle_master(qr_raw))
                ham_sonuc["Durum"] = "Başarılı"
                found_qr = True
                break
    
    if not found_qr: 
        ham_sonuc["Durum"] = "QR Bulunamadı"
    
    # 2. YÖNTEM: OCR (Sadece PDF/Resim ise ve QR bulunamadıysa veya ek bilgi için)
    # Performans için: Eğer QR bulunduysa OCR'ı atlayabiliriz, ama detay lazımsa açmalıyız.
    # Şimdilik QR yoksa OCR devreye girsin.
    if is_pdf or (cv2_image is None and not found_qr):
        try:
            # Türkçe ve İngilizce dil desteği
            ocr_text = pytesseract.image_to_string(gray_img, lang='tur+eng')
            ham_sonuc["OCR Ham Metin"] = ocr_text.strip()
            # Basit regex ile OCR metninden veri çekmeyi dene
            ham_sonuc.update(utils.regex_ile_zorla_oku(ocr_text))
        except Exception as e:
            ham_sonuc["OCR Hatası"] = str(e)

    # 3. ADIM: VERİ TEMİZLEME VE BİRLEŞTİRME
    final_sonuc = utils.veriyi_temizle_ve_birlestir(ham_sonuc)
    
    # Metadata ekle
    final_sonuc["Dosya Adı"] = dosya_adi
    final_sonuc["Taranma Zamanı"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    # Durum güncellemesi (Eğer temiz veride Fatura No varsa başarılı say)
    if final_sonuc.get("Fatura No"):
        final_sonuc["Durum"] = "Başarılı"
    elif not found_qr:
        final_sonuc["Durum"] = "Başarısız / OCR Yetersiz"
        
    return final_sonuc