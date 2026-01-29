import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime

class DataManager:
    def __init__(self):
        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]
        
        try:
            credentials_info = st.secrets["connections"]["gsheets"]

            creds = Credentials.from_service_account_info(
                credentials_info,
                scopes=scopes
            )
            
            self.client = gspread.authorize(creds)
            
            sheet_url = credentials_info["spreadsheet"]
            self.sheet = self.client.open_by_url(sheet_url)
            
        except Exception as e:
            st.error(f"Bağlantı Hatası: {e}")
            st.stop()

    def get_user_info(self, nickname):
      
        try:
            worksheet = self.sheet.worksheet("users")
            all_records = worksheet.get_all_records()
            
            for row in all_records:
                if str(row.get('nickname')).strip().lower() == nickname.strip().lower():
                    return row
            return None
        except Exception as e:
            return None

    def update_user_profile(self, nickname, age_range, gender):
        try:
            worksheet = self.sheet.worksheet("users")
            cell = worksheet.find(nickname)
            if cell:
                row_num = cell.row
                worksheet.update_cell(row_num, 3, age_range)
                worksheet.update_cell(row_num, 4, gender)    
                return True
            return False
        except Exception as e:
            st.error(f"Güncelleme hatası: {e}")
            return False

    def get_users(self):
        try:
            worksheet = self.sheet.worksheet("users")
            data = worksheet.get_all_records()
            
            users_dict = {}
            for row in data:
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
            
            new_id = len(worksheet.get_all_values())  
            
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
            worksheet.append_row(new_row)
        except Exception as e:
            st.error(f"Seçim kaydedilemedi: {e}")
    def get_user_vote_count(self, user_id):
        try:
            worksheet = self.sheet.worksheet("choices")
            all_votes = worksheet.get_all_records()
            
            count = sum(1 for vote in all_votes if str(vote.get('user_id')) == str(user_id))
            return count
        except Exception as e:
            print(f"Sayaç hatası: {e}")
            return 0
        
    
    def get_user_agreement_rate(self, user_id):
        return 0.65 

    def get_user_top_picks(self, user_id, limit=2):
        query = """
            SELECT CASE WHEN result='A' THEN img_a ELSE img_b END 
            FROM votes WHERE user_id = ? AND result IN ('A','B') 
            ORDER BY timestamp DESC LIMIT ?
        """
        try:
            with self.conn:
                cur = self.conn.execute(query, (user_id, limit))
                return [row[0] for row in cur.fetchall()]
        except:
            return []

    def get_community_top_picks(self, limit=2):
        query = """
            SELECT img, COUNT(*) as cnt FROM (
                SELECT CASE WHEN result='A' THEN img_a ELSE img_b END as img FROM votes WHERE result IN ('A','B')
            ) GROUP BY img ORDER BY cnt DESC LIMIT ?
        """
        try:
            with self.conn:
                cur = self.conn.execute(query, (limit,))
                return [row[0] for row in cur.fetchall()]
        except:
            return []