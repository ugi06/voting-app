import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
from datetime import datetime

class DataManager:
    def __init__(self):
        self.conn = st.connection("gsheets", type=GSheetsConnection)

    def get_users(self):
        try:
            # ttl=0 çok önemli, her girişte Sheets'e tekrar bakar
            df = self.conn.read(worksheet="users", ttl=0)
            if df is None or df.empty:
                return {}
            # Sütun isimlerini küçük harfe zorlayıp temizliyoruz
            df.columns = [c.strip().lower() for c in df.columns]
            return {str(row['nickname']).strip(): int(row['user_id']) for _, row in df.iterrows()}
        except:
            return {}

    def save_users(self, users_dict):
        df = pd.DataFrame(list(users_dict.items()), columns=['nickname', 'user_id'])
        self.conn.update(worksheet="users", data=df)

    def save_choice(self, user_id, img_a, img_b, result):
        # Önce mevcut oyları çek
        try:
            df_old = self.conn.read(worksheet="choices", ttl=0)
        except:
            df_old = pd.DataFrame()

        new_row = pd.DataFrame([{
            "user_id": int(user_id),
            "img_a": img_a,
            "img_b": img_b,
            "result": result,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }])
        
        df_final = pd.concat([df_old, new_row], ignore_index=True)
        self.conn.update(worksheet="choices", data=df_final)