import re
import json
import ast
from urllib.parse import urlparse, parse_qs

def ip_suffix_kontrol(suffix):
    """Kamera IP sonu için doğrulama yapar."""
    if not suffix.isdigit(): return False, "Sadece sayı girin."
    if not (0 <= int(suffix) <= 255): return False, "0-255 arası olmalı."
    return True, "OK"

def regex_ile_zorla_oku(text):
    """Metin içindeki anahtar-değer çiftlerini regex ile zorla çeker."""
    bulunanlar = {}
    if not text: return bulunanlar
    
    text = text.strip().replace("\n", " ").replace("\r", "")
    # Örnek: "VKN: 12345" veya "VKN":"12345" yakalar
    desen = r'["\']?(\w+)["\']?\s*[:=]\s*["\']?([^"\'},]+)["\']?'
    eslesmeler = re.findall(desen, text)
    
    for anahtar, deger in eslesmeler:
        bulunanlar[anahtar] = deger.strip()
    return bulunanlar

def qr_cozumle_master(qr_raw):
    """QR verisi JSON, Dictionary string veya URL parametresi olabilir. Hepsini dener."""
    ham = {}
    try: ham = json.loads(qr_raw)
    except:
        try: ham = ast.literal_eval(qr_raw)
        except:
            try: 
                if "http" in qr_raw:
                    parsed = parse_qs(urlparse(qr_raw).query)
                    ham = {k: v[0] for k, v in parsed.items()}
            except: pass
            
    if not ham: ham = regex_ile_zorla_oku(qr_raw)
    ham["Ham QR"] = qr_raw
    return ham

def veriyi_temizle_ve_birlestir(ham_veri):
    """Farklı kaynaklardan gelen verileri TDHP standartlarına ve okunabilir başlıklar haline getirir."""
    temiz_veri = {}
    # Anahtar kelime eşleştirme haritası (Case insensitive)
    harita = {
        "no": "Fatura No", "faturano": "Fatura No", "fno": "Fatura No", "id": "Fatura No", "invoiceid": "Fatura No",
        "tarih": "Tarih", "date": "Tarih", "fattarihi": "Tarih", "issuedate": "Tarih",
        "odenecek": "Tutar", "tutar": "Tutar", "amount": "Tutar", "payableamount": "Tutar", "grandtotal": "Tutar", "vergidahil": "Tutar",
        "vkntckn": "Vergi/TC No", "vkn": "Vergi/TC No", "tckn": "Vergi/TC No", "avkntckn": "Alıcı VKN", "taxid": "Vergi/TC No",
        "ettn": "ETTN", "uuid": "ETTN",
        "senaryo": "Senaryo", "profile": "Senaryo",
        "parabirimi": "Para Birimi", "currency": "Para Birimi", "currencycode": "Para Birimi",
        "malhizmettoplam": "Mal Hizmet Toplam",
        "kdvmatrah(20)": "KDV Matrahı", "matrah": "KDV Matrahı",
        "hesaplanankdv(20)": "KDV Tutarı", "kdv": "KDV Tutarı", "taxamount": "KDV Tutarı",
        "tip": "Fatura Tipi", "invoicetype": "Fatura Tipi"
    }
    
    for key, val in ham_veri.items():
        key_lower = str(key).lower().replace("ı", "i")
        
        if key_lower in harita:
            standart_key = harita[key_lower]
            # Eğer değer zaten varsa ve yenisi boşsa ezme
            if standart_key not in temiz_veri: 
                temiz_veri[standart_key] = str(val)
        else:
            # Gereksiz metadata alanlarını temizle
            if any(x in key_lower for x in ["posta", "mail", "tel", "adres", "signature"]): continue
            
            temiz_key = key
            if key == "Ham QR": temiz_key = "Ham QR Verisi"
            if key == "OCR Ham Metin": temiz_key = "OCR Ham Metin"
            temiz_veri[temiz_key] = str(val)
            
    return temiz_veri