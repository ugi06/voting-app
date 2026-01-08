import os
import sys
import streamlit as st
import random
import json
from PIL import Image
from datetime import datetime
from collections import Counter
from config.settings import IMAGES_DIR
from data.database_manager import DataManager

# Proje kök dizinini sisteme ekle
current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

db = DataManager()

# Sayfa Yapılandırması
st.set_page_config(page_title="Kürasyon Paneli", layout="centered")

def get_asset_name(file_name, all_imgs):
    """Dosya ismini kullanıcıya 'Eser #001' formatında gösterir"""
    try:
        # Alfabetik sıraya göre sabit bir numara verir
        idx = all_imgs.index(file_name) + 1
        return f"Eser #{idx:03d}"
    except:
        return "Bilinmeyen Eser"

def main():
    # Session State (Oturum Bilgileri) Başlatma
    if "user_id" not in st.session_state:
        st.session_state.user_id = None
    if "nickname" not in st.session_state:
        st.session_state.nickname = None

    st.sidebar.title("👤 Katılımcı Paneli")

    # --- KULLANICI GİRİŞ SİSTEMİ ---
    if st.session_state.user_id is None:
        st.sidebar.info("Hoş geldiniz! Seçimlere başlamak için isminizi girin.")
        name_input = st.sidebar.text_input("İsminiz:", placeholder="Örn: me, rose, aliT...")
        
        if st.sidebar.button("Giriş Yap 🚀"):
            if name_input:
                name_clean = name_input.strip()
                
                # Mevcut kullanıcıları veritabanından/dosyadan çek
                # db.get_users() -> {"me": 1, "rose": 2, ...} formatında dönmeli
                users = db.get_users()
                
                if name_clean in users:
                    # Kullanıcı zaten varsa, kayıtlı olan sayısal ID'yi al
                    st.session_state.user_id = users[name_clean]
                else:
                    # Yeni kullanıcıysa: Mevcut en büyük ID'yi bul ve 1 artır
                    new_id = max(users.values(), default=0) + 1
                    users[name_clean] = new_id
                    
                    # Yeni kullanıcıyı veritabanına kaydet
                    db.save_users(users)
                    st.session_state.user_id = new_id
                
                st.session_state.nickname = name_clean
                st.rerun()
        st.stop() # Giriş yapılmadan geri kalan sayfayı gösterme
    else:
        # Giriş Yapılmış Ekranı
        st.sidebar.success(f"Katılımcı: {st.session_state.nickname}")
        st.sidebar.caption(f"Sayısal ID: {st.session_state.user_id}")
        
        if st.sidebar.button("Çıkış Yap / İsmi Değiştir"):
            st.session_state.user_id = None
            st.session_state.nickname = None
            st.session_state.pair = None
            st.rerun()

    # --- TABLAR (GÖRSEL ARAYÜZ) ---
    tab_vote, tab_stats = st.tabs(["🎮 Seçim Yap", "📊 Değerlendirmelerim"])

    with tab_vote:
        render_voting_section()

    with tab_stats:
        render_stats_section()

def render_voting_section():
    # Görselleri sabit bir sırada listele (Numaralandırma şaşmasın)
    all_imgs = sorted([f for f in os.listdir(IMAGES_DIR) if f.endswith(".png")])
    
    if len(all_imgs) < 2:
        st.info("Değerlendirilecek görsel bulunamadı.")
        return

    # İkili karşılaştırma çiftini seç (Session'da yoksa yeni seç)
    if 'pair' not in st.session_state or st.session_state.pair is None:
        st.session_state.pair = random.sample(all_imgs, 2)

    img_a, img_b = st.session_state.pair
    name_a = get_asset_name(img_a, all_imgs)
    name_b = get_asset_name(img_b, all_imgs)

    st.title("🎨 Koleksiyon Seçimi")
    st.write("Vizyonunuza en yakın olan tasarımı seçin.")
    
    # Görsel A Sergileme
    st.subheader(f"Seçenek A ({name_a})")
    st.image(Image.open(os.path.join(IMAGES_DIR, img_a)), use_container_width=True)
    
    st.markdown("---") 
    
    # Görsel B Sergileme
    st.subheader(f"Seçenek B ({name_b})")
    st.image(Image.open(os.path.join(IMAGES_DIR, img_b)), use_container_width=True)

    # Oylama Butonları
    col1, col2 = st.columns(2)
    with col1:
        if st.button(f"⬆️ {name_a} Daha İyi", use_container_width=True):
            save_choice(img_a, img_b, "A")
    with col2:
        if st.button(f"⬇️ {name_b} Daha İyi", use_container_width=True):
            save_choice(img_a, img_b, "B")

def render_stats_section():
    st.title("📊 Seçimlerin")
    all_imgs = sorted([f for f in os.listdir(IMAGES_DIR) if f.endswith(".png")])
    choices = db.get_choices()
    
    # Giriş yapan kullanıcının ID'sine göre oyları filtrele
    # Veri tipleri (string/int) çakışmaması için her iki tarafı da int'e zorluyoruz
    my_choices = [c for c in choices if int(c.get("user_id")) == int(st.session_state.user_id)]

    if not my_choices:
        st.info("Henüz bir seçim yapmadınız.")
        return

    # En çok kazanan görseli bulma (İstatistiksel Özet)
    won_images = []
    for c in my_choices:
        if c["result"] == "A": won_images.append(c["img_a"])
        elif c["result"] == "B": won_images.append(c["img_b"])
    
    if won_images:
        most_common_img, count = Counter(won_images).most_common(1)[0]
        m_name = get_asset_name(most_common_img, all_imgs)
        st.subheader(f"🌟 Favori Tasarımınız: {m_name}")
        st.image(Image.open(os.path.join(IMAGES_DIR, most_common_img)), width=300)
    
    st.markdown("---")
    st.subheader("📜 Son 10 Değerlendirmeniz")
    for c in reversed(my_choices[-10:]):
        res_text = {
            "A": f"A seçildi ({get_asset_name(c['img_a'], all_imgs)})",
            "B": f"B seçildi ({get_asset_name(c['img_b'], all_imgs)})"
        }.get(c["result"], c["result"])
        
        st.write(f"🕒 **{c['timestamp'][:16].replace('T', ' ')}** -> {res_text}")

def save_choice(img_a, img_b, result):
    # Veritabanına sayısal ID ile kaydet
    db.save_choice(
        user_id=int(st.session_state.user_id),
        img_a=img_a,
        img_b=img_b,
        result=result
    )
    st.session_state.pair = None
    st.rerun()

if __name__ == "__main__":
    main()