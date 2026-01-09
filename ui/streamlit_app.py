import os
import sys
import streamlit as st


current_dir = os.path.dirname(os.path.abspath(__file__)) # ui klasörü
root_dir = os.path.dirname(current_dir) # Proje ana dizini
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)


from PIL import Image
from datetime import datetime
from collections import Counter
import random

try:
    from config.settings import IMAGES_DIR
    from data.database_manager import DataManager
except ImportError as e:
    st.error(f"Modül yükleme hatası: {e}. Lütfen klasör yapısını ve __init__.py dosyalarını kontrol edin.")
    st.stop()

db = DataManager()

st.set_page_config(page_title="Kürasyon Paneli", layout="centered", page_icon="🎨")

def get_asset_name(file_name, all_imgs):
    """Görsel ismini listedeki sırasına göre formatlar."""
    try:
        idx = all_imgs.index(file_name) + 1
        return f"Eser #{idx:03d}"
    except:
        return "Bilinmeyen Eser"

def main():
    if "user_id" not in st.session_state:
        st.session_state.user_id = None
    if "nickname" not in st.session_state:
        st.session_state.nickname = None

    st.sidebar.title("👤 Katılımcı Paneli")

    if st.session_state.user_id is None:
        st.sidebar.info("Hoş geldiniz! Lütfen isminizi girin.")
        name_input = st.sidebar.text_input("İsminiz:")
        
        if st.sidebar.button("Giriş Yap 🚀"):
            if name_input:
                name_clean = name_input.strip()
                users = db.get_users()
                
                if name_clean in users:
                    st.session_state.user_id = users[name_clean]
                else:
                    new_id = max(users.values(), default=0) + 1
                    users[name_clean] = new_id
                    db.save_users(users)
                    st.session_state.user_id = new_id
                
                st.session_state.nickname = name_clean
                st.rerun()
        st.stop()
    else:
        st.sidebar.success(f"Katılımcı: {st.session_state.nickname} (ID: {st.session_state.user_id})")
        if st.sidebar.button("Çıkış Yap"):
            st.session_state.user_id = None
            st.session_state.nickname = None
            st.rerun()

    tab_vote, tab_stats = st.tabs(["🎮 Seçim Yap", "📊 Değerlendirmelerim"])

    with tab_vote:
        render_voting_section()

    with tab_stats:
        render_stats_section()

st.set_page_config(page_title="Görsel Oylama", layout="wide") 

def render_voting_section():
    # Görselleri al
    all_imgs = sorted([f for f in os.listdir(IMAGES_DIR) if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))])
    
    if len(all_imgs) < 2:
        st.warning("Oylama için en az 2 görsel gerekli.")
        return

    if 'pair' not in st.session_state or st.session_state.pair is None:
        st.session_state.pair = random.sample(all_imgs, 2)

    img_a, img_b = st.session_state.pair

    # --- SİMETRİ VE BÜYÜKLÜK İÇİN CSS ---
    st.markdown("""
        <style>
        [data-testid="stImage"] img {
            height: 450px; /* Tüm resimleri aynı yüksekliğe sabitler */
            object-fit: cover; /* Resmi bozmadan alanı doldurur */
            border-radius: 15px; /* Köşeleri yuvarlar, daha şık durur */
        }
        .stButton button {
            height: 60px; /* Butonları da büyütelim */
            font-size: 20px !important;
        }
        </style>
    """, unsafe_allow_html=True)

    # --- MERKEZİ DİZİLİM ---
    # 0.5 - 4 - 0.5 - 4 - 0.5 oranları: Yanlarda minik boşluk, ortada dev görseller
    spacer1, col1, spacer2, col2, spacer3 = st.columns([0.5, 4, 0.5, 4, 0.5])
    
    with col1:
        st.image(Image.open(os.path.join(IMAGES_DIR, img_a)), use_container_width=True)
        if st.button(" İlki Daha İyi", use_container_width=True):
            save_and_next(img_a, img_b, "A")
            
    with col2:
        st.image(Image.open(os.path.join(IMAGES_DIR, img_b)), use_container_width=True)
        if st.button(" İkincisi Daha İyi", use_container_width=True):
            save_and_next(img_a, img_b, "B")

    # --- ALT BUTONLAR (ORTALANMIŞ) ---
    st.write("###") # Biraz boşluk
    _, c_mid, _ = st.columns([2, 6, 2]) # Alt butonları çok yaymamak için
    with c_mid:
        sub_col1, sub_col2 = st.columns(2)
        with sub_col1:
            if st.button("🌟 İkisi de İyi", use_container_width=True):
                save_and_next(img_a, img_b, "Both Good")
        with sub_col2:
            if st.button("❌ İkisi de Kötü", use_container_width=True):
                save_and_next(img_a, img_b, "Both Bad")
def save_and_next(img_a, img_b, result):
    db.save_choice(
        user_id=st.session_state.user_id,
        img_a=img_a,
        img_b=img_b,
        result=result
    )
    st.session_state.pair = None
    st.rerun()

def render_stats_section():
    st.title("📊 Geçmiş Seçimlerin")
    choices = db.get_choices()
    all_imgs = sorted([f for f in os.listdir(IMAGES_DIR) if f.lower().endswith((".png", ".jpg", ".jpeg"))])
    
    my_choices = [c for c in choices if str(c.get("user_id")) == str(st.session_state.user_id)]

    if not my_choices:
        st.info("Henüz seçim yapmadınız.")
        return

    st.metric("Toplam Oy", len(my_choices))
    
    with st.expander("Son Seçimlerini Gör"):
        for c in reversed(my_choices[-10:]):
            st.write(f"🕒 {c['timestamp'][:16]} | Sonuç: **{c['result']}**")

if __name__ == "__main__":
    main()