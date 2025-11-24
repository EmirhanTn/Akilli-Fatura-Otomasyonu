import streamlit as st
import cv2
import pandas as pd
import time
from pyzbar.pyzbar import decode

import utils
import db_manager
import ocr_engine

if 'gecici_liste' not in st.session_state:
    st.session_state['gecici_liste'] = []
if 'uploader_key' not in st.session_state:
    st.session_state['uploader_key'] = 0
if 'kamera_aktif' not in st.session_state:
    st.session_state['kamera_aktif'] = False

# --- ARAYÜZ 
st.set_page_config(page_title="Fatura Otomasyonu v2", page_icon="📄", layout="wide")

st.markdown("""
    <style>
    .block-container { max_width: 90%; padding-top: 2rem; padding-bottom: 5rem; }
    div.stButton > button { width: 100%; border-radius: 5px; }
    header {visibility: hidden;}
    .footer {
        position: fixed;
        left: 0;
        bottom: 0;
        width: 100%;
        background-color: #f8f9fa;
        color: #555;
        text-align: center;
        padding: 15px;
        border-top: 1px solid #e0e0e0;
        font-family: 'Segoe UI', sans-serif;
        font-size: 13px;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("Fatura Giriş ve Analiz Terminali")
st.markdown("---")

st.write("### Giriş Yöntemi")
giris_yontemi = st.radio("", ["Dosya Yükleme (Toplu)", "Canlı Kamera (Tekli)"], horizontal=True)
st.divider()

# ==========================================
with st.container():
    
    if giris_yontemi == "Dosya Yükleme (Toplu)":
        st.subheader("Dosya Seçimi")
        yuklenen_dosyalar = st.file_uploader("İşlenecek faturaları seçin (PDF, JPG, PNG)", type=['png', 'jpg', 'jpeg', 'pdf'], accept_multiple_files=True, key=f"uploader_{st.session_state['uploader_key']}")
        
        if yuklenen_dosyalar:
            if st.button(f"Analizi Başlat ({len(yuklenen_dosyalar)} Dosya)", type="primary"):
                prog = st.progress(0)
                for i, dosya in enumerate(yuklenen_dosyalar):
                    # Motoru çağır
                    if dosya.type == "application/pdf":
                        veri = ocr_engine.process_file(is_pdf=True, pdf_file=dosya, dosya_adi=dosya.name)
                    else:
                        dosya.seek(0)
                        veri = ocr_engine.process_file(file_bytes=dosya, dosya_adi=dosya.name, is_pdf=False)
                    
                    st.session_state['gecici_liste'].append(veri)
                    prog.progress((i+1)/len(yuklenen_dosyalar))
                
                prog.empty()
                st.session_state['uploader_key'] += 1 
                st.rerun()

    elif giris_yontemi == "Canlı Kamera (Tekli)":
        st.subheader("IP Kamera Bağlantısı")
        
        c_pre, c_input, c_post, c_btn = st.columns([1.5, 0.8, 1.5, 1.5], vertical_alignment="bottom")
        with c_pre: st.markdown("<h4 style='text-align: right; margin-bottom: 0; color: #666;'>http://192.168.1.</h4>", unsafe_allow_html=True)
        with c_input: ip_suffix = st.text_input("XX", value="", placeholder="XX", label_visibility="collapsed", max_chars=3)
        with c_post: st.markdown("<h4 style='text-align: left; margin-bottom: 0; color: #666;'>:4747/video</h4>", unsafe_allow_html=True)

        url_gecerli = False
        full_url = ""
        
        with c_btn:
            if ip_suffix:
                is_valid, msg = utils.ip_suffix_kontrol(ip_suffix)
                if is_valid:
                    full_url = f"http://192.168.1.{ip_suffix}:4747/video"
                    url_gecerli = True
                    if st.session_state['kamera_aktif']:
                        if st.button("Durdur", type="secondary"):
                            st.session_state['kamera_aktif'] = False
                            st.rerun()
                    else:
                        if st.button("Başlat", type="primary"):
                            st.session_state['kamera_aktif'] = True
                            st.rerun()
            else:
                st.button("Başlat", disabled=True)

        if ip_suffix and not url_gecerli: st.error(f"Hata: {msg}")

        if st.session_state['kamera_aktif'] and url_gecerli:
            st.write("---")
            c_cam_view, c_info = st.columns([1, 2])
            with c_cam_view: kamera_penceresi = st.empty()
            with c_info: st.info("Kamerayı QR koda odaklayın.")
            
            cap = cv2.VideoCapture(full_url)
            
            if not cap.isOpened():
                kamera_penceresi.error("Bağlantı Kurulamadı. IP adresini ve DroidCam uygulamasını kontrol edin.")
                st.session_state['kamera_aktif'] = False
            else:
                while cap.isOpened() and st.session_state['kamera_aktif']:
                    ret, frame = cap.read()
                    if not ret: break

                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    kodlar = decode(gray)
                    
                    if kodlar:
                        kod = kodlar[0]
                        if kod.type == 'QRCODE':
                            qr_txt = kod.data.decode('utf-8')
                            kamera_penceresi.success("QR KOD OKUNDU")
                            
                            veri = ocr_engine.process_file(cv2_image=frame, dosya_adi="Kamera_Tarama.jpg", qr_icerik_override=qr_txt)
                            st.session_state['gecici_liste'].append(veri)
                            
                            cap.release()
                            st.session_state['kamera_aktif'] = False
                            st.rerun()
                            break
                    
                    kamera_penceresi.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), channels="RGB")
                cap.release()

st.divider()

# ==========================================
st.subheader("İşlenen Veriler (Önizleme)")

if st.session_state['gecici_liste']:
    df_gecici = pd.DataFrame(st.session_state['gecici_liste'])
    
    cols = df_gecici.columns.tolist()
    oncelik = ["Durum", "Fatura No", "Tarih", "Tutar", "Vergi/TC No"]
    siralama = [c for c in oncelik if c in cols] + [c for c in cols if c not in oncelik]
    df_gecici = df_gecici[siralama]

    st.dataframe(df_gecici, use_container_width=True, hide_index=True)
    
    c_kaydet, c_temizle = st.columns([1, 4])
    with c_kaydet:
        if st.button("Veritabanına Kaydet", type="primary"):
            mevcut_df = db_manager.excel_yukle()
            eklenecekler = df_gecici[df_gecici["Durum"] == "Başarılı"]
            
            if not eklenecekler.empty:
                birlesik_df = pd.concat([mevcut_df, eklenecekler], ignore_index=True)
                if "Fatura No" in birlesik_df.columns:
                    birlesik_df = birlesik_df.drop_duplicates(subset=["Fatura No"], keep='first')
                
                basarili, mesaj = db_manager.excele_guvenli_kaydet(birlesik_df)
                if basarili:
                    st.success(mesaj)
                    st.session_state['gecici_liste'] = []
                    time.sleep(1)
                    st.rerun()
                else: st.error(mesaj)
            else: st.error("Kaydedilecek geçerli veri bulunamadı.")
            
    with c_temizle:
        if st.button("Listeyi Temizle"):
            st.session_state['gecici_liste'] = []
            st.rerun()
else: st.info("Henüz işlenmiş veri bulunmuyor.")

st.divider()
# ==========================================

st.subheader("Sistemdeki Kayıtlar")
df_arsiv = db_manager.excel_yukle()

if not df_arsiv.empty:
    st.dataframe(df_arsiv, use_container_width=True)
    with open(db_manager.EXCEL_DOSYA_ADI, "rb") as f:
        st.download_button("📥 Excel Olarak İndir", f, db_manager.EXCEL_DOSYA_ADI)
else:
    st.caption("Veritabanı boş.")

st.markdown("""
<div class="footer">
    © 2025 <b>Emirhan TORUN</b> | Akıllı Fatura Otomasyonu v2.0
</div>
""", unsafe_allow_html=True)