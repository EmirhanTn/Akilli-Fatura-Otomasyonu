import pandas as pd
import os

EXCEL_DOSYA_ADI = "fatura_gecmisi.xlsx"

def excel_yukle():
    """Excel dosyasını okur, yoksa boş DataFrame döner."""
    if os.path.exists(EXCEL_DOSYA_ADI):
        try:
            return pd.read_excel(EXCEL_DOSYA_ADI)
        except Exception as e:
            print(f"Excel okuma hatası: {e}")
            return pd.DataFrame()
    return pd.DataFrame()

def excele_guvenli_kaydet(dataframe):
    """Veriyi Excel'e yazar. Dosya açıksa hata döner."""
    try:
        dataframe.to_excel(EXCEL_DOSYA_ADI, index=False)
        return True, "Başarılı"
    except PermissionError:
        return False, "❌ HATA: Dosya açık! Lütfen Excel'i kapatıp tekrar deneyin."
    except Exception as e:
        return False, f"Beklenmeyen Hata: {str(e)}"