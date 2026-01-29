import os
import sys
import streamlit as st

# 1. Path Ayarları: Ana proje klasörünü (ui'ın bir üstü) sys.path'e ekle
# Böylece 'data' ve 'config' klasörlerine erişebiliriz.
current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

# 2. Modül Importları
from config.settings import IMAGES_DIR
from data.database_manager import DataManager

# UI Modülleri
from ui.utils.styles import load_custom_css
from ui.utils.helpers import load_language_pack
from ui.core.session_mgr import init_session
from ui.views import auth_view, voting_view, stats_view, about_view

# Sayfa Konfigürasyonu (En başta olmalı)
st.set_page_config(page_title="Node & Brush", layout="wide", page_icon="🎨")

def main():
    try:
        # A. Başlangıç Yüklemeleri
        load_custom_css()
        db = DataManager()
        lang_pack = load_language_pack(root_dir)
        init_session() # Session state'i başlat
        
        # B. Kullanıcı Giriş Kontrolü
        if st.session_state.user_id is None:
            auth_view.render_login_screen(db, lang_pack)
            return

        # C. Ana Ekran (Giriş Yapıldıysa)
        current_lang = st.session_state.lang_code
        txt = lang_pack[current_lang]
        
        # Üst Bilgi Barı
        col_info, col_logout = st.columns([8, 2])
        col_info.info(f"👤 {st.session_state.nickname}")
        
        if col_logout.button("Exit / Çıkış", key="logout_main"):
            # Çıkış işlemi: State'i temizle
            keys_to_clear = ['user_id', 'nickname', 'temp_nick', 'login_step', 'pair']
            for key in keys_to_clear:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()

        # D. Resim Klasörü Kontrolü
        if not os.path.exists(IMAGES_DIR):
            st.error(f"HATA: Resim klasörü bulunamadı: {IMAGES_DIR}")
            st.stop()
            
        all_imgs = [f for f in os.listdir(IMAGES_DIR) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]

        if not all_imgs:
            st.warning("Klasörde hiç resim bulunamadı!")

        # E. Sekmeler ve View Çağrıları
        tab1, tab2, tab3 = st.tabs([txt["tab_vote"], txt["tab_stats"], txt["tab_about"]])
        
        with tab1:
            voting_view.render_voting_section(txt, all_imgs, db)
            
        with tab2:
            stats_view.render_stats_section(txt, db)
            
        with tab3:
            about_view.render_about_section(txt)

    except Exception as e:
        st.error("Uygulama çalışırken beklenmedik bir hata oluştu.")
        st.exception(e)

if __name__ == "__main__":
    main()