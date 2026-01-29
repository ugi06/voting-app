import streamlit as st
import os
from ui.utils.helpers import load_image_cached
from config.settings import IMAGES_DIR

def render_stats_section(txt, db, all_imgs):
    st.header(txt["tab_stats"])
    
    user_id = st.session_state.user_id
    vote_count = db.get_user_vote_count(user_id)
    n_images = len(all_imgs)
    
    # --- 1. KEŞİF ORANI HESAPLAMA ---
    # Matematiksel toplam olası benzersiz ikili eşleşme (N * (N-1) / 2)
    total_possible_pairs = (n_images * (n_images - 1)) // 2
    
    # Kullanıcının gördüğü benzersiz ikili eşleşmeleri hesapla
    all_choices = db.get_choices()
    user_unique_pairs = set()
    for row in all_choices:
        if str(row.get('user_id')) == str(user_id):
            img_a = row.get('img_a')
            img_b = row.get('img_b')
            # Çifti alfabetik sıralayarak tuple yapıyoruz (A-B ve B-A aynıdır)
            pair = tuple(sorted([img_a, img_b]))
            user_unique_pairs.add(pair)
    
    seen_pairs_count = len(user_unique_pairs)
    discovery_rate = (seen_pairs_count / total_possible_pairs) if total_possible_pairs > 0 else 0

    # --- 2. RÜTBE VE İLERLEME HESAPLAMA ---
    if vote_count < 50:
        rank_title = txt["rank_title_1"] 
        next_goal = 50
        progress_val = vote_count / 50
    elif vote_count < 200:
        rank_title = txt["rank_title_2"]
        next_goal = 200
        progress_val = (vote_count - 50) / 150
    else:
        rank_title = txt["rank_title_3"]
        next_goal = None
        progress_val = 1.0

    # --- 3. KİŞİLİK ANALİZİ ---
    try:
        agreement_rate = db.get_user_agreement_rate(user_id)
    except AttributeError:
        agreement_rate = 0.50

    if vote_count < 5:
        label_style, desc_style, delta_color = txt["label_newbie"], txt["desc_newbie"], "off"
    elif agreement_rate > 0.70:
        label_style, desc_style, delta_color = txt["label_popular"], txt["desc_popular"], "normal"
    elif agreement_rate < 0.40:
        label_style, desc_style, delta_color = txt["label_unique"], txt["desc_unique"], "inverse"
    else:
        label_style, desc_style, delta_color = txt["label_balanced"], txt["desc_balanced"], "normal"

    # --- 4. EKRANA ÇİZME (GÖRSELLEŞTİRME) ---
    
    # A) Metrik Paneli (Dörtlü sütun)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(txt["vote_stats_count"], vote_count)
    c2.metric(txt["rank_label"], rank_title) 
    c3.metric(txt.get("stat_user_unique_pairs", "Seen"), seen_pairs_count, f"/ {total_possible_pairs}")
    c4.metric(txt.get("stat_conformity_label", "Sync"), f"%{int(agreement_rate*100)}", label_style, delta_color=delta_color)

    # B) İlerleme Çubukları
    st.write("") 
    if next_goal:
        remaining = next_goal - vote_count
        st.caption(f"🎯 **{txt['rank_next_msg']} {remaining}**")
        st.progress(progress_val)
    else:
        st.success(f"🎉 {txt['rank_max_msg']}")

    # Keşif Oranı Çubuğu
    st.write(f"🌍 **{txt.get('stat_discovery_rate', 'Discovery')}: %{int(discovery_rate*100)}**")
    st.progress(discovery_rate)
    st.caption(txt.get("stat_discovery_desc", ""))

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
                    st.image(load_image_cached(path), use_container_width=True)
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
                    st.image(load_image_cached(path), use_container_width=True)
        else:
            st.caption("Veri yok.")