import streamlit as st
import os
from ui.utils.helpers import load_image_cached
from config.settings import IMAGES_DIR

def render_stats_section(txt, db):
    st.header(txt["tab_stats"])
    
    user_id = st.session_state.user_id
    vote_count = db.get_user_vote_count(user_id)
    
    # --- 1. RÜTBE VE İLERLEME HESAPLAMA (Burayı Ekledik) ---
    # Hedefler: 0-50 (Gözlemci), 50-200 (Eleştirmen), 200+ (Vizyoner)
    if vote_count < 50:
        rank_title = txt["rank_title_1"] 
        next_goal = 50
        # İlerleme %'si (0.0 ile 1.0 arası)
        progress_val = vote_count / 50
    elif vote_count < 200:
        rank_title = txt["rank_title_2"]
        next_goal = 200
        # 50 ile 200 arasındaki ilerlemeyi hesapla
        progress_val = (vote_count - 50) / 150
    else:
        rank_title = txt["rank_title_3"]
        next_goal = None
        progress_val = 1.0

    # --- 2. KİŞİLİK ANALİZİ (Mevcut Yapı) ---
    try:
        agreement_rate = db.get_user_agreement_rate(user_id)
    except AttributeError:
        agreement_rate = 0.50

    if vote_count < 5:
        label_style = txt["label_newbie"]
        desc_style = txt["desc_newbie"]
        delta_color = "off"
    elif agreement_rate > 0.70:
        label_style = txt["label_popular"]
        desc_style = txt["desc_popular"]
        delta_color = "normal"
    elif agreement_rate < 0.40:
        label_style = txt["label_unique"]
        desc_style = txt["desc_unique"]
        delta_color = "inverse"
    else:
        label_style = txt["label_balanced"]
        desc_style = txt["desc_balanced"]
        delta_color = "normal"

    # --- 3. EKRANA ÇİZME (GÖRSELLEŞTİRME) ---
    
    # A) Metrikler
    c1, c2, c3 = st.columns(3)
    c1.metric(txt["vote_stats_count"], vote_count)
    # Rütbeyi burada gösteriyoruz
    c2.metric(txt["rank_label"], rank_title) 
    c3.metric(txt.get("stat_conformity_label", "Uyum"), f"%{int(agreement_rate*100)}", label_style, delta_color=delta_color)

    # B) İLERLEME ÇUBUĞU (Kritik Ekleme)
    # Metriklerin hemen altına bir boşluk ve bar ekliyoruz
    st.write("") 
    if next_goal:
        remaining = next_goal - vote_count
        # Örn: "Sonraki rütbeye kalan oy: 12"
        st.caption(f"🎯 **{txt['rank_next_msg']} {remaining}**")
        st.progress(progress_val)
    else:
        st.success(f"🎉 {txt['rank_max_msg']}")

    st.info(f"💡 **{txt.get('stat_analysis_label', 'Analiz')}:** {desc_style}")
    
    st.markdown("---")

    # C) Galeri (Sen vs Topluluk)
    st.subheader(txt.get("stat_gallery_title", "Galeri"))
    col_user, col_comm = st.columns(2)
    
    with col_user:
        st.markdown(f"### {txt.get('stat_user_picks', 'Senin Seçimlerin')}")
        try:
            user_picks = db.get_user_top_picks(user_id, limit=2)
        except: user_picks = []

        if user_picks:
            for img in user_picks:
                path = os.path.join(IMAGES_DIR, img)
                if os.path.exists(path):
                    st.image(load_image_cached(path), caption="⭐", use_container_width=True)
        else:
            st.caption("Veri yok.")

    with col_comm:
        st.markdown(f"### {txt.get('stat_comm_picks', 'Topluluk Favorileri')}")
        try:
            comm_picks = db.get_community_top_picks(limit=2)
        except: comm_picks = []

        if comm_picks:
            for img in comm_picks:
                path = os.path.join(IMAGES_DIR, img)
                if os.path.exists(path):
                    st.image(load_image_cached(path), caption="🔥", use_container_width=True)
        else:
            st.caption("Veri yok.")