import streamlit as st
import pandas as pd
from streamlit_gsheets import GSheetsConnection
from collections import Counter

class DataManager:
    def __init__(self):
        # Bağlantı nesnesini oluşturuyoruz
        # Not: secrets.toml dosyasında bağlantı ayarlarının yapılı olduğunu varsayıyoruz
        # Eğer yapılı değilse ve public bir sheet kullanıyorsan url'yi aşağıda verebiliriz.
        try:
            self.conn = st.connection("gsheets", type=GSheetsConnection)
        except Exception as e:
            st.error(f"Google Sheets bağlantısı kurulamadı: {e}")
            self.conn = None

    def _get_all_votes(self):
        """Google Sheets'ten tüm oylama verilerini çeker ve DataFrame döner."""
        if not self.conn:
            return pd.DataFrame()
        
        try:
            # ttl=0 veriyoruz ki her çağırdığımızda cache kullanmadan güncel veriyi çeksin
            # worksheet="Sheet1" kısmını kendi sayfa adınla değiştirebilirsin
            df = self.conn.read(worksheet="Sheet1", ttl=0)
            return df
        except Exception as e:
            st.error(f"Veri okunurken hata: {e}")
            return pd.DataFrame()

    def _process_winners(self, df):
        """
        Verilen DataFrame içindeki oyları analiz eder ve kazanan resimlerin listesini döner.
        Mantık:
        - A -> img_a listeye eklenir
        - B -> img_b listeye eklenir
        - Both Good -> Hem img_a hem img_b eklenir
        - Both Bad -> Kimse eklenmez
        """
        winners = []
        # DataFrame üzerinde satır satır geziyoruz
        for index, row in df.iterrows():
            # Sütun isimlerinin senin tablonla birebir aynı olduğundan emin ol
            try:
                res = str(row.get('result', '')).strip() # result sütunu
                img_a = row.get('img_a')
                img_b = row.get('img_b')
                
                # Küçük/Büyük harf duyarlılığını kaldırmak için lower() kullanabiliriz
                # Ancak verilerin "A", "Both Good" gibi geldiğini varsayıyorum.
                
                if res == 'A':
                    winners.append(img_a)
                elif res == 'B':
                    winners.append(img_b)
                elif res in ['Both Good', 'both_good', 'both good']: # Varyasyonları kapsayalım
                    winners.append(img_a)
                    winners.append(img_b)
                # 'Both Bad' durumunda pass geçiyoruz (hiçbir şey yapma)
                
            except Exception as e:
                continue # Hatalı satırı atla
                
        return winners

    # --- İSTATİSTİK FONKSİYONLARI ---

    def get_user_vote_count(self, user_id):
        df = self._get_all_votes()
        if df.empty: return 0
        # user_id sütununda filtreleme yap
        return len(df[df['user_id'] == user_id])

    def get_user_top_picks(self, user_id, limit=2):
        """Kullanıcının favorilerini getirir (Both Good dahil)"""
        df = self._get_all_votes()
        if df.empty: return []

        # Sadece bu kullanıcının oylarını filtrele
        user_df = df[df['user_id'] == user_id]
        
        # Kazananları hesapla
        user_winners = self._process_winners(user_df)
        
        # En çok tekrar edenleri bul
        return [img for img, count in Counter(user_winners).most_common(limit)]

    def get_community_top_picks(self, limit=2):
        """Topluluğun favorilerini getirir (Both Good dahil)"""
        df = self._get_all_votes()
        if df.empty: return []

        # Tüm veriyi işle
        community_winners = self._process_winners(df)
        
        # En çok tekrar edenleri bul
        return [img for img, count in Counter(community_winners).most_common(limit)]

    def get_user_agreement_rate(self, user_id):
        """
        (Opsiyonel) Uyum oranı hesaplama
        Basit bir mantık: Kullanıcının favorileri, toplumun favorileriyle ne kadar kesişiyor?
        """
        user_top = set(self.get_user_top_picks(user_id, limit=10))
        comm_top = set(self.get_community_top_picks(limit=10))
        
        if not user_top: return 0.5
        
        intersection = user_top.intersection(comm_top)
        return len(intersection) / len(user_top) if len(user_top) > 0 else 0.5
    
    # --- OY KAYDETME (Mevcut kodunda varsa buraya Google Sheets yazma kodu eklenebilir) ---
    def save_choice(self, user_id, img_a, img_b, result):
        # Google Sheets'e veri yazmak okumaktan biraz daha farklıdır.
        # Genelde veri önce okunur, yeni satır eklenir ve update edilir.
        # Veya append mantığı kullanılır.
        pass