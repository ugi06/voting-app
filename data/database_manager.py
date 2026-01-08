import pandas as pd
from streamlit_gsheets import GSheetsConnection
import streamlit as st
import json
import os
from datetime import datetime

class DataManager:
    def __init__(self):
        self.choices_file = "choices.json"
        
        self.sheet_name = "Sayfa1" 
        
        try:
            self.conn = st.connection("gsheets", type=GSheetsConnection)
        except Exception as e:
            self.conn = None
            print(f"⚠️ Google Sheets bağlantısı kurulamadı (Sadece yerel mod çalışacak): {e}")

    def get_choices(self):
       
        if os.path.exists(self.choices_file):
            with open(self.choices_file, "r") as f:
                try:
                    return json.load(f)
                except json.JSONDecodeError:
                    return []
        return []

    def save_choice(self, user_id, img_a, img_b, result):
      
        new_row = {
            "user_id": user_id,
            "img_a": img_a,
            "img_b": img_b,
            "result": result,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        try:
            data = self.get_choices()
            data.append(new_row)
            with open(self.choices_file, "w") as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f"Yerel kayıt hatası: {e}")

        if self.conn:
            try:
                existing_df = self.conn.read(worksheet=self.sheet_name)
                
                new_df = pd.DataFrame([new_row])
                
                updated_df = pd.concat([existing_df, new_df], ignore_index=True)
                
                self.conn.update(worksheet=self.sheet_name, data=updated_df)
                
            except Exception as e:
                st.warning(f"Buluta kaydedilemedi (Yerel kayıt başarılı): {e}")

    def get_df(self):
       
        data = self.get_choices()
        if not data:
            return pd.DataFrame(columns=["user_id", "img_a", "img_b", "result", "timestamp"])
        
        df = pd.DataFrame(data)
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
            
        return df
    
    def get_users(self):
      
        try:
            users_df = self.conn.read(worksheet="Users")
            return dict(zip(users_df['nickname'], users_df['user_id']))
        except:
            return {}

    def save_users(self, users_dict):
        if self.conn:
            try:
                users_df = pd.DataFrame(list(users_dict.items()), columns=['nickname', 'user_id'])
                self.conn.update(worksheet="Users", data=users_df)
            except Exception as e:
                print(f"Kullanıcı kaydedilemedi: {e}")