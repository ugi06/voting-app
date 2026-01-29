import streamlit as st
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
from collections import Counter

class DataManager:
    def __init__(self):
        # Yetkilendirme Kapsamları
        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]
        
        try:
            # secrets.toml dosyasından bilgileri al
            credentials_info = st.secrets["connections"]["gsheets"]

            creds = Credentials.from_service_account_info(
                credentials_info,
                scopes=scopes
            )
            
            self.client = gspread.authorize(creds)
            
            # Spreadsheet URL'sini al ve aç
            sheet_url = credentials_info["spreadsheet"]
            self.sheet = self.client.open_by_url(sheet_url)
            
        except Exception as e:
            st.error(f"Google Sheets Bağlantı Hatası: {e}")
            st.stop()

    # --- YARDIMCI METOD (Tekrar eden kodları önlemek için) ---
    def _fetch_all_votes(self):
        """Choices sayfasındaki tüm verileri çeker."""
        try:
            worksheet = self.sheet.worksheet("choices")
            return worksheet.get_all_records()
        except Exception:
            return []

    # --- KULLANICI İŞLEMLERİ ---

    def get_user_info(self, nickname):
        try:
            worksheet = self.sheet.worksheet("users")
            all_records = worksheet.get_all_records()
            
            for row in all_records:
                if str(row.get('nickname', '')).strip().lower() == nickname.strip().lower():
                    return row
            return None
        except Exception:
            return None

    def update_user_profile(self, nickname, age_range, gender):
        try:
            worksheet = self.sheet.worksheet("users")
            cell = worksheet.find(nickname)
            if cell:
                row_num = cell.row
                # Sütun numaraları (3: Age, 4: Gender) sabit varsayılmıştır
                worksheet.update_cell(row_num, 3, age_range)
                worksheet.update_cell(row_num, 4, gender)    
                return True
            return False
        except Exception as e:
            st.error(f"Güncelleme hatası: {e}")
            return False

    def register_user(self, nickname, age_range, gender):
        try:
            worksheet = self.sheet.worksheet("users")
            all_vals = worksheet.get_all_values()
            new_id = len(all_vals) # Basit ID üretimi (Satır sayısı)
            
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

    # --- OYLAMA VE İSTATİSTİK İŞLEMLERİ (GSPREAD UYUMLU) ---

    def get_choices(self):
        """Oylama geçmişini getirir (Algorithm.py kullanıyor olabilir)"""
        return self._fetch_all_votes()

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
            worksheet.append_row(new_row)
        except Exception as e:
            st.error(f"Seçim kaydedilemedi: {e}")

    def get_user_vote_count(self, user_id):
        try:
            all_votes = self._fetch_all_votes()
            # user_id string/int karışıklığını önlemek için str() kullanıyoruz
            count = sum(1 for vote in all_votes if str(vote.get('user_id')) == str(user_id))
            return count
        except Exception as e:
            print(f"Sayaç hatası: {e}")
            return 0

    def get_user_top_picks(self, user_id, limit=2):
        """Kullanıcının en çok tercih ettiği resimleri hesaplar (SQL YOK, Python VAR)"""
        try:
            all_votes = self._fetch_all_votes()
            winners = []
            
            for row in all_votes:
                # Sadece bu kullanıcıya ait oyları al
                if str(row.get('user_id')) != str(user_id):
                    continue
                
                res = str(row.get('result', '')).strip() # result A, B, Both Good...
                
                # Seçim Mantığı
                if res == 'A':
                    winners.append(row.get('img_a'))
                elif res == 'B':
                    winners.append(row.get('img_b'))
                elif res in ['Both Good', 'both_good', 'İkisi de İyi']:
                    winners.append(row.get('img_a'))
                    winners.append(row.get('img_b'))
                # 'Both Bad' ise listeye ekleme yapmıyoruz
            
            # Counter ile en çok tekrar edenleri bul
            # Örnek Çıktı: ['resim1.png', 'resim5.jpg']
            return [img for img, count in Counter(winners).most_common(limit)]
            
        except Exception as e:
            print(f"User Picks Hatası: {e}")
            return []

    def get_community_top_picks(self, limit=2):
        """Topluluğun en çok tercih ettiği resimleri hesaplar"""
        try:
            all_votes = self._fetch_all_votes()
            winners = []
            
            for row in all_votes:
                # Kullanıcı filtresi yok, herkesin oyu geçerli
                res = str(row.get('result', '')).strip()
                
                if res == 'A':
                    winners.append(row.get('img_a'))
                elif res == 'B':
                    winners.append(row.get('img_b'))
                elif res in ['Both Good', 'both_good', 'İkisi de İyi']:
                    winners.append(row.get('img_a'))
                    winners.append(row.get('img_b'))
            
            return [img for img, count in Counter(winners).most_common(limit)]
            
        except Exception as e:
            print(f"Community Picks Hatası: {e}")
            return []

    def get_user_agreement_rate(self, user_id):
        """
        Kullanıcının ne kadar 'halkın sesi' olduğunu hesaplar.
        (Basit mantık: Kullanıcının favorileri ile toplumun favorileri ne kadar kesişiyor?)
        """
        try:
            user_favs = set(self.get_user_top_picks(user_id, limit=10))
            community_favs = set(self.get_community_top_picks(limit=10))
            
            if not user_favs: 
                return 0.5 # Henüz oy yoksa nötr
            
            # Kesişim kümesi (Ortak favoriler)
            common = user_favs.intersection(community_favs)
            
            # Oran hesapla
            rate = len(common) / len(user_favs)
            return rate
        except:
            return 0.65 # Hata durumunda varsayılan