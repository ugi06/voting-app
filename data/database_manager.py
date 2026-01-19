import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime

class DataManager:
    def __init__(self):
        # Google API Yetkileri (Scopes)
        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]
        
        try:
            # Secrets'tan bilgileri çekiyoruz
            # [connections.gsheets] altındaki bilgileri bir sözlük olarak al
            credentials_info = st.secrets["connections"]["gsheets"]

            # Kimlik doğrulama
            creds = Credentials.from_service_account_info(
                credentials_info,
                scopes=scopes
            )
            
            # Bağlantıyı kur
            self.client = gspread.authorize(creds)
            
            # Dosyayı URL üzerinden bul
            sheet_url = credentials_info["spreadsheet"]
            self.sheet = self.client.open_by_url(sheet_url)
            
        except Exception as e:
            st.error(f"Bağlantı Hatası: {e}")
            st.stop()

    def get_user_info(self, nickname):
        """
        Kullanıcının bilgilerini çeker.
        Dönüş: None (Kullanıcı yoksa) veya Sözlük (varsa)
        {'user_id': 5, 'age_range': '25-34', 'gender': 'Erkek', ...}
        """
        try:
            worksheet = self.sheet.worksheet("users")
            all_records = worksheet.get_all_records() # Başlık satırına göre okur
            
            for row in all_records:
                # String karşılaştırması (büyük/küçük harf duyarsız)
                if str(row.get('nickname')).strip().lower() == nickname.strip().lower():
                    return row
            return None
        except Exception as e:
            # Hata durumunda veya sayfa yoksa None dön
            return None

    def update_user_profile(self, nickname, age_range, gender):
        """Eski kullanıcının eksik bilgilerini günceller."""
        try:
            worksheet = self.sheet.worksheet("users")
            # Hücreyi bulmak için find kullanımı (API maliyetli olabilir ama güvenlidir)
            cell = worksheet.find(nickname)
            if cell:
                # Satır numarasını al
                row_num = cell.row
                # Sütun sırasına göre güncelleme (1:nick, 2:id, 3:age, 4:gender) varsayımıyla:
                # Ancak get_all_records kullandığımız için sütun isimlerini bilmek daha iyi.
                # Basitlik adına sütun indekslerini sabit varsayıyorum:
                # A: Nickname, B: ID, C: Age, D: Gender
                worksheet.update_cell(row_num, 3, age_range) # Age Sütunu
                worksheet.update_cell(row_num, 4, gender)    # Gender Sütunu
                return True
            return False
        except Exception as e:
            st.error(f"Güncelleme hatası: {e}")
            return False

    def get_users(self):
        try:
            worksheet = self.sheet.worksheet("users")
            # Tüm kayıtları çek (Liste listesi olarak gelir)
            data = worksheet.get_all_records()
            
            users_dict = {}
            for row in data:
                # Sütun isimleri Sheets'te 'nickname' ve 'user_id' olmalı
                nick = str(row['nickname']).strip()
                uid = int(row['user_id'])
                users_dict[nick] = uid
            return users_dict
        except gspread.WorksheetNotFound:
            st.error("'users' sayfası bulunamadı!")
            return {}
        except Exception:
            return {}

    def register_user(self, nickname, age_range, gender):
        try:
            worksheet = self.sheet.worksheet("users")
            
            # Yeni kullanıcı ID oluştur (Mevcut satır sayısı + 1)
            # Not: Daha sağlam ID üretimi için uuid kullanılabilir ama şimdilik bu yeterli.
            new_id = len(worksheet.get_all_values())  # Başlık dahil satır sayısı ID olur
            
            new_row = [
                nickname,
                new_id,
                age_range,
                gender,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ]
            
            worksheet.append_row(new_row)
            return new_id
        except Exception as e:
            st.error(f"Kullanıcı kayıt hatası: {e}")
            return None

    def get_choices(self):
        try:
            worksheet = self.sheet.worksheet("choices")
            return worksheet.get_all_records()
        except:
            return []

    def save_choice(self, user_id, img_a, img_b, result):
        try:
            worksheet = self.sheet.worksheet("choices")
            new_row = [
                int(user_id),
                img_a,
                img_b,
                result,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ]
            # Sadece yeni satırı en alta ekle (Daha hızlı ve güvenli)
            worksheet.append_row(new_row)
        except Exception as e:
            st.error(f"Seçim kaydedilemedi: {e}")