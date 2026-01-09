import os
import sys
import streamlit as st
import random
from PIL import Image
from datetime import datetime
from collections import Counter

# --- DIZIN AYARLARI ---
current_dir = os.path.dirname(os.path.abspath(__file__)) 
root_dir = os.path.dirname(current_dir) 
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

try:
    from config.settings import IMAGES_DIR
    from data.database_manager import DataManager
except ImportError as e:
    st.error(f"Modül yükleme hatası: {e}. Lütfen klasör yapısını kontrol edin.")
    st.stop()

# --- SAYFA AYARLARI (En Üstte Olmalı) ---
st.set_page_config(page_title="Görsel Oylama & Kürasyon", layout="wide", page_icon="🎨")

db = DataManager()

def get_asset_name(file_name, all_imgs):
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

    # --- SIDEBAR (YAN MENÜ) ---
    st.sidebar.title("🎨 Proje Menüsü")
    
    # Sayfa Seçimi (Hakkımızda ilk sırada)
    menu_choice = st.sidebar.radio("Git:", ["📖 Hakkımızda", "🎮 Seçim Ekranı", "📊 Değerlendirmelerim"])
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("👤 Katılımcı Paneli")

    # Giriş/Çıkış Mantığı Sidebar'da Kalmaya Devam Ediyor
    if st.session_state.user_id is None:
        st.sidebar.info("Oylama için giriş yapın.")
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
    else:
        st.sidebar.success(f"Katılımcı: {st.session_state.nickname}")
        if st.sidebar.button("Çıkış Yap"):
            st.session_state.user_id = None
            st.session_state.nickname = None
            st.rerun()

    # --- SAYFA YÖNETİMİ ---
    if menu_choice == "📖 Hakkımızda":
        render_about_section()
    
    elif menu_choice == "🎮 Seçim Ekranı":
        if st.session_state.user_id is None:
            st.warning("⚠️ Oylamaya başlamak için lütfen sol taraftaki panelden giriş yapın.")
            render_about_section() # Giriş yapmamışsa yine de tanıtımı görsün
        else:
            render_voting_section()

    elif menu_choice == "📊 Değerlendirmelerim":
        if st.session_state.user_id is None:
            st.warning("⚠️ İstatistiklerinizi görmek için giriş yapmalısınız.")
        else:
            render_stats_section()

def render_about_section():
    st.title("Projemize Hoş Geldiniz")
    col1, col2 = st.columns([3, 2])
    
    with col1:
        st.markdown("""
        ### Estetik Bir Keşif Yolculuğu
        Bu platform, görsel tercihlerimizi ve estetik algılarımızı daha iyi anlamak için tasarlanmış bir kürasyon alanıdır. 
        Burada yapacağınız her seçim, hangi formların ve renklerin insan ruhunda daha güçlü bir karşılık bulduğunu anlamamıza yardımcı olur.
        
        ### Nasıl Katkıda Bulunabilirsiniz?
        - **Giriş Yapın:** Sol menüden kendinize bir rumuz belirleyin.
        - **Kıyaslayın:** 'Seçim Ekranı' sekmesinde karşınıza çıkan iki görselden size daha yakın geleni işaretleyin.
        - **Şekillendirin:** Tercihleriniz, ileride oluşturacağımız yeni serilerin ve tasarımların temelini oluşturacak.
        
        *Katılımınız bizim için çok değerli. İyi keşifler!*
        """)
        if st.session_state.user_id is None:
            st.info("💡 Başlamak için sol menüdeki **Katılımcı Paneli** üzerinden giriş yapabilirsiniz.")
    
    with col2:
        # Placeholder estetik bir görsel
        st.image("https://images.unsplash.com/photo-1550684848-fac1c5b4e853?auto=format&fit=crop&q=80&w=800", caption="Estetik Algı ve Seçim")

def render_voting_section():
    all_imgs = sorted([f for f in os.listdir(IMAGES_DIR) if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))])
    if len(all_imgs) < 2:
        st.warning("Oylama için en az 2 görsel gerekli.")
        return

    if 'pair' not in st.session_state or st.session_state.pair is None:
        st.session_state.pair = random.sample(all_imgs, 2)

    img_a, img_b = st.session_state.pair

    st.markdown("""
        <style>
        [data-testid="stImage"] img {
            height: 450px; 
            object-fit: cover;
            border-radius: 15px;
        }
        .stButton button {
            height: 60px;
            font-size: 20px !important;
        }
        </style>
    """, unsafe_allow_html=True)

    spacer1, col1, spacer2, col2, spacer3 = st.columns([0.5, 4, 0.5, 4, 0.5])
    
    with col1:
        st.image(Image.open(os.path.join(IMAGES_DIR, img_a)), use_container_width=True)
        if st.button(" .✅:: ", use_container_width=True, key="btn_a"):
            save_and_next(img_a, img_b, "A")
            
    with col2:
        st.image(Image.open(os.path.join(IMAGES_DIR, img_b)), use_container_width=True)
        if st.button(" ::✅. ", use_container_width=True, key="btn_b"):
            save_and_next(img_a, img_b, "B")

    st.write("###") 
    _, c_mid, _ = st.columns([2, 6, 2]) 
    with c_mid:
        sub_col1, sub_col2 = st.columns(2)
        with sub_col1:
            if st.button("✅ İkisi de İyi ✅", use_container_width=True):
                save_and_next(img_a, img_b, "Both Good")
        with sub_col2:
            if st.button("❌ İkisi de Kötü ❌", use_container_width=True):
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