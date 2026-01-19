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