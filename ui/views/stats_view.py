import streamlit as st
import os
from ui.utils.helpers import load_image_cached
from config.settings import IMAGES_DIR

def render_stats_section(txt,db):
    st.header(txt["tab_stats"])
    
    user_id = st.session_state.user_id
    vote_count = db.get_user_vote_count(user_id)
    
    try:
        agreement_rate = db.get_user_agreement_rate(user_id)
    except AttributeError:
        agreement_rate = 0.50 
        
    if vote_count < 10:
        label = txt["label_newbie"]
        desc = txt["desc_newbie"]
        delta_color = "off"
    elif agreement_rate > 0.70:
        label = txt["label_popular"]
        desc = txt["desc_popular"]
        delta_color = "normal"
    elif agreement_rate < 0.40:
        label = txt["label_unique"]
        desc = txt["desc_unique"]
        delta_color = "inverse" 
    else:
        label = txt["label_balanced"]
        desc = txt["desc_balanced"]
        delta_color = "normal"

    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(label=txt["vote_stats_count"], value=vote_count)
    
    with col2:
        st.metric(
            label=txt.get("stat_conformity_label", "Community Sync"), 
            value=f"%{int(agreement_rate*100)}", 
            delta=label,
            delta_color=delta_color
        )
        
    with col3:
        st.info(f"**{txt.get('stat_analysis_label', 'Analysis')}:** {desc}")

    st.markdown("---")

    st.subheader(txt.get("stat_gallery_title", "Gallery"))
    
    c_user, c_comm = st.columns(2)
    
    with c_user:
        st.markdown(f"### {txt.get('stat_user_picks', 'Your Picks')}")
        try:
            user_picks = db.get_user_top_picks(user_id, limit=2)
        except AttributeError:
            user_picks = [] 
            
        if user_picks:
            for img_name in user_picks:
                path = os.path.join(IMAGES_DIR, img_name)
                if os.path.exists(path):
                    st.image(load_image_cached(path), caption="User Choice", use_container_width=True)
        else:
            st.warning("No data yet.")

    with c_comm:
        st.markdown(f"### {txt.get('stat_comm_picks', 'Community Favorites')}")
        try:
            comm_picks = db.get_community_top_picks(limit=2)
        except AttributeError:
            comm_picks = []
            
        if comm_picks:
            for img_name in comm_picks:
                path = os.path.join(IMAGES_DIR, img_name)
                if os.path.exists(path):
                    st.image(load_image_cached(path), caption="Top Rated", use_container_width=True)
        else:
            st.info("Calculating...")