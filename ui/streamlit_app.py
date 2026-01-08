import os
import sys
import streamlit as st
import random
from PIL import Image
from datetime import datetime
from collections import Counter
from config.settings import IMAGES_DIR
from data.database_manager import DataManager

current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)


db = DataManager()
st.set_page_config(page_title="Görsel Karşılaştırma", layout="centered")

def main():
    users = db.get_users()
    if "user_id" not in st.session_state:
        st.session_state.user_id = None

    st.sidebar.title("👤 Kullanıcı Paneli")

    if st.session_state.user_id is None:
        nickname = st.sidebar.text_input("Kullanıcı adınızı girin:")
        if st.sidebar.button("Giriş Yap"):
            nickname = nickname.strip()
            if nickname:
                if nickname in users:
                    st.session_state.user_id = users[nickname]
                else:
                    new_id = max(users.values(), default=0) + 1
                    users[nickname] = new_id
                    db.save_users(users)
                    st.session_state.user_id = new_id
                st.rerun()
        st.warning("Lütfen devam etmek için giriş yapın.")
        st.stop()
    else:
        st.sidebar.success(f"Hoş geldin! ID: {st.session_state.user_id}")
        if st.sidebar.button("Çıkış Yap"):
            st.session_state.user_id = None
            st.session_state.pair = None
            st.rerun()

    tab_vote, tab_stats = st.tabs(["🎮 Görsel Oyla", "📊 İstatistiklerim"])

    with tab_vote:
        render_voting_section()

    with tab_stats:
        render_stats_section()

def render_voting_section():
    all_imgs = [f for f in os.listdir(IMAGES_DIR) if f.endswith(".png")]
    if len(all_imgs) < 2:
        st.info("Yeterli görsel yok. Önce üretim yapın.")
        return

    if 'pair' not in st.session_state or st.session_state.pair is None:
        st.session_state.pair = random.sample(all_imgs, 2)

    img_a, img_b = st.session_state.pair

    st.title("🎨 Görsel Karşılaştırma")
    st.subheader("Seçenek A")
    st.image(Image.open(os.path.join(IMAGES_DIR, img_a)), use_container_width=True)
    st.markdown("---") 
    st.subheader("Seçenek B")
    st.image(Image.open(os.path.join(IMAGES_DIR, img_b)), use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("⬆️ A Daha İyi", use_container_width=True):
            save_choice(img_a, img_b, "A")
        if st.button("✅ İkisi de Başarılı", use_container_width=True):
            save_choice(img_a, img_b, "both_good")
    with col2:
        if st.button("⬇️ B Daha İyi", use_container_width=True):
            save_choice(img_a, img_b, "B")
        if st.button("❌ İkisi de Zayıf", use_container_width=True):
            save_choice(img_a, img_b, "both_bad")

def render_stats_section():
    st.title("📊 Senin Seçimlerin")
    choices = db.get_choices()
    my_choices = [c for c in choices if c["user_id"] == st.session_state.user_id]

    if not my_choices:
        st.info("Henüz oylama yapmadın. Biraz görsel oylayarak başlayabilirsin!")
        return

    won_images = []
    for c in my_choices:
        if c["result"] == "A": won_images.append(c["img_a"])
        elif c["result"] == "B": won_images.append(c["img_b"])
    
    if won_images:
        most_common_img, count = Counter(won_images).most_common(1)[0]
        st.subheader(f"🌟 En Sevdiğin Görüntü (Bu görsele {count} kez oy verdin)")
        st.image(Image.open(os.path.join(IMAGES_DIR, most_common_img)), use_container_width=True)
    
    st.markdown("---")
    st.subheader("📜 Son Oylamaların")

    for c in reversed(my_choices[-10:]):
        res_text = {
            "A": "A'yı seçtin",
            "B": "B'yi seçtin",
            "both_good": "İkisini de beğendin",
            "both_bad": "İkisini de beğenmedin"
        }.get(c["result"], c["result"])
        
        st.write(f"🕒 **{c['timestamp'][:16].replace('T', ' ')}** -> {res_text}")

def save_choice(img_a, img_b, result):
    choices = db.get_choices()
    choices.append({
        "user_id": st.session_state.user_id,
        "img_a": img_a,
        "img_b": img_b,
        "result": result,
        "timestamp": datetime.now().isoformat()
    })
    db.save_choices(choices)
    st.session_state.pair = None
    st.rerun()

if __name__ == "__main__":
    main()