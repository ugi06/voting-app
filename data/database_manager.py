import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
from datetime import datetime

class DataManager:
    def __init__(self):
        # Bağlantıyı oluştururken secrets bloğunu zorla seçiyoruz
        self.conn = st.connection("gsheets", type=GSheetsConnection)

    def get_users(self):
        try:
            df = self.conn.read(worksheet="users", ttl=0)
            if df is None or df.empty: return {}
            # Sütun isimlerini temizle
            df.columns = [c.strip().lower() for c in df.columns]
            return {str(row['nickname']).strip(): int(row['user_id']) for _, row in df.iterrows()}
        except Exception as e:
            st.error(f"Kullanıcılar okunamadı (Secrets hatası olabilir): {e}")
            return {}

    def save_users(self, users_dict):
        df = pd.DataFrame(list(users_dict.items()), columns=['nickname', 'user_id'])
        try:
            # Bu satır UnsupportedOperationError veriyorsa Secrets eksiktir
            self.conn.update(worksheet="users", data=df)
        except Exception as e:
            st.error(f"Yazma yetkisi yok! Lütfen Secrets panelini kontrol edin. Hata: {e}")

    def get_choices(self):
        try:
            df = self.conn.read(worksheet="choices", ttl=0)
            return df.to_dict(orient="records") if df is not None else []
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
        df_final = pd.DataFrame(choices)
        try:
            self.conn.update(worksheet="choices", data=df_final)
        except Exception as e:
            st.error(f"Seçim kaydedilemedi: {e}")