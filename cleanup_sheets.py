import gspread
from google.oauth2.service_account import Credentials
import os
import pandas as pd
import streamlit as st
from datetime import datetime

def get_sheet():
    scopes = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
    # Secrets dosyasından bağlantı bilgilerini al
    creds_info = st.secrets["connections"]["gsheets"]
    creds = Credentials.from_service_account_info(creds_info, scopes=scopes)
    client = gspread.authorize(creds)
    return client.open_by_url(creds_info["spreadsheet"])

def cleanup_with_backup():
    print("🔍 Analiz ve Yedekleme başlatılıyor...")
    sheet = get_sheet()
    IMAGES_DIR = "images"
    # Yedek dosyasını en dış dizine (ana klasör) ayarla
    BACKUP_FILE = "silinen_veriler_yedek.csv"
    
    # 1. Mevcut resimleri listele
    if not os.path.exists(IMAGES_DIR):
        print(f"❌ Hata: '{IMAGES_DIR}' klasörü bulunamadı!")
        return
    existing_images = set(os.listdir(IMAGES_DIR))
    
    # 2. Choices sayfasını çek
    choices_ws = sheet.worksheet("choices")
    all_records = choices_ws.get_all_records()
    
    if not all_records:
        print("ℹ️ Sayfa zaten boş, temizlenecek veri yok.")
        return

    valid_rows = []
    deleted_rows = []
    headers = list(all_records[0].keys())

    # 3. Ayıklama işlemi: Klasörde olmayan resimlerin oylarını ayır
    for row in all_records:
        # Hem A hem de B görseli klasörde duruyorsa 'geçerli' say
        if str(row['img_a']) in existing_images and str(row['img_b']) in existing_images:
            valid_rows.append(list(row.values()))
        else:
            deleted_rows.append(row)

    # 4. YEDEKLEME (Eğer silinecek veri varsa)
    if deleted_rows:
        df_deleted = pd.DataFrame(deleted_rows)
        
        # Eğer dosya zaten varsa sonuna ekle, yoksa yeni oluştur
        if os.path.exists(BACKUP_FILE):
            df_deleted.to_csv(BACKUP_FILE, mode='a', header=False, index=False, encoding='utf-8-sig')
        else:
            df_deleted.to_csv(BACKUP_FILE, index=False, encoding='utf-8-sig')
        
        print(f"💾 {len(deleted_rows)} satır ana dizindeki '{BACKUP_FILE}' dosyasına yedeklendi.")

        # 5. GOOGLE SHEETS GÜNCELLEME
        # Sayfayı temizle ve sadece klasörde karşılığı olan oyları geri yükle
        choices_ws.clear()
        choices_ws.append_row(headers)
        if valid_rows:
            choices_ws.append_rows(valid_rows)
        print("✅ Google Sheets başarıyla temizlendi.")
    else:
        print("✨ Klasördeki resimler ile Sheets'teki oylar zaten uyumlu. İşlem yapılmadı.")

if __name__ == "__main__":
    cleanup_with_backup()