import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
from datetime import datetime

class DataManager:
    def __init__(self):
        self.conn = st.connection("gsheets", type=GSheetsConnection)

    def get_users(self):
        try:
            df = self.conn.read(worksheet="users", ttl=0)
            if df is None or df.empty:
                return {}
            return pd.Series(df.user_id.values, index=df.nickname).to_dict()
        except Exception as e:
            return {}

    def save_users(self, users_dict):
        df = pd.DataFrame(list(users_dict.items()), columns=['nickname', 'user_id'])
        try:
            self.conn.update(worksheet="users", data=df)
        except Exception as e:
            st.error(f"Yazma Hatası: {e}")

    def get_choices(self):
        try:
            df = self.conn.read(worksheet="choices", ttl=0)
            if df is None or df.empty:
                return []
            return df.to_dict(orient="records")
        except:
            return []

    def save_choice(self, user_id, img_a, img_b, result):
        choices = self.get_choices()
        new_row = {
            "user_id": int(user_id),
            "img_a": img_a,
            "img_b": img_b,
            "result": result,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        choices.append(new_row)
        df = pd.DataFrame(choices)
        self.conn.update(worksheet="choices", data=df)