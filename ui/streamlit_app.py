import os
import sys
import streamlit as st

current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from config.settings import IMAGES_DIR
from data.database_manager import DataManager
from ui.utils.styles import load_custom_css
from ui.utils.helpers import load_language_pack
from ui.core.session_mgr import init_session
from ui.views import auth_view, voting_view, stats_view, about_view

st.set_page_config(page_title="Node & Brush", layout="wide", page_icon="🎨")

def main():
    try:
        load_custom_css()
        db = DataManager()
        lang_pack = load_language_pack(root_dir)
        init_session()
        
        if st.session_state.user_id is None:
            auth_view.render_login_screen(db, lang_pack)
            return

        current_lang = st.session_state.lang_code
        txt = lang_pack[current_lang]
        
        c1, c2 = st.columns([8, 2])
        c1.info(f"👤 {st.session_state.nickname}")
        if c2.button(txt["btn_exit"], key="main_exit"):
            for k in ['user_id', 'nickname', 'temp_nick', 'login_step', 'pair']:
                if k in st.session_state: del st.session_state[k]
            st.rerun()

        if not os.path.exists(IMAGES_DIR):
            st.error(f"Resim klasörü yok: {IMAGES_DIR}")
            st.stop()
        all_imgs = [f for f in os.listdir(IMAGES_DIR) if f.lower().endswith(('.png','.jpg','.jpeg'))]

        t_about, t_stats, t_vote = st.tabs([txt["tab_about"], txt["tab_stats"], txt["tab_vote"]])
        
        with t_about:
            about_view.render_about_section(txt)
            
        with t_stats:
            stats_view.render_stats_section(txt, db, all_imgs)
            
        with t_vote:
            voting_view.render_voting_section(txt, all_imgs, db)

    except Exception as e:
        st.error("Bir hata oluştu:")
        st.exception(e)

if __name__ == "__main__":
    main()