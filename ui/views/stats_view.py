import streamlit as st
import os
from ui.utils.helpers import load_image_cached
from config.settings import IMAGES_DIR

def render_stats_section(txt, db):
    st.header(txt["tab_stats"])
    user_id = st.session_state.user_id
    
    vote_count = db.get_user_vote_count(user_id)
    try:
        agreement_rate = db.get_user_agreement_rate(user_id) 
    except AttributeError:
        agreement_rate = 0.5
        
    if vote_count < 10:
        label = "Yeni Başlayan 🌱"
        desc = "Henüz yolun başındasın, stilini keşfetmek için oylamaya devam et."
        color = "off"
    elif agreement_rate > 0.70:
        label = "Trend Avcısı 🔥"
        desc = "Toplulukla aynı frekanstasın. Popüler olanı gözünden tanıyorsun."
        color = "normal"
    elif agreement_rate < 0.40:
        label = "Aykırı Ruh 🦄"
        desc = "Sürüden ayrılan bir zevkin var. Herkesin sevdiğini değil, özel olanı buluyorsun."
        color = "inverse"
    else:
        label = "Dengeli Estet ⚖️"
        desc = "Hem genel beğeniyi yakalıyor hem de kendine has tercihler yapıyorsun."
        color = "normal"

    c1, c2, c3 = st.columns(3)
    c1.metric("Toplam Oy", vote_count)
    c2.metric("Topluluk Uyumu", f"%{int(agreement_rate*100)}", label, delta_color=color)
    c3.info(f"**Analiz:** {desc}")
    
    st.markdown("---")

    st.subheader("Sanat Galerisi: Sen ve Diğerleri")
    col_user, col_comm = st.columns(2)
    
    with col_user:
        st.markdown("### 👤 Senin Seçtiklerin")
        try:
            user_picks = db.get_user_top_picks(user_id, limit=2) 
        except AttributeError:
            user_picks = []

        if user_picks:
            for img in user_picks:
                path = os.path.join(IMAGES_DIR, img)
                if os.path.exists(path):
                    st.image(load_image_cached(path), caption="Tercihin", use_container_width=True)
        else:
            st.caption("Veri için oylama yapmalısın.")

    with col_comm:
        st.markdown("### 🌍 Topluluğun Gözdeleri")
        try:
            comm_picks = db.get_community_top_picks(limit=2)
        except AttributeError:
            comm_picks = []

        if comm_picks:
            for img in comm_picks:
                path = os.path.join(IMAGES_DIR, img)
                if os.path.exists(path):
                    st.image(load_image_cached(path), caption="Topluluk Favorisi", use_container_width=True)
        else:
            st.caption("Veri toplanıyor...")