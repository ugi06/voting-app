import os
import sys
import streamlit as st
import random
import time
import json
from PIL import Image
from datetime import datetime
from collections import Counter

@st.cache_data(show_spinner=False)
def load_image_cached(image_path):
    # Resmi diskten bir kere okur, sonra hafızadan getirir
    return Image.open(image_path)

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

st.set_page_config(page_title="Art Curation", layout="wide", page_icon="🎨")

db = DataManager()

@st.cache_data
def load_language_pack():
    config_path = os.path.join(root_dir, 'config', 'lang.json')
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        st.error("Language file (lang.json) not found in config folder!")
        st.stop()

LANG_PACK = load_language_pack()

def load_custom_css():
    st.markdown("""
        <style>
        div[data-testid="stImage"] img {
            height: 400px; 
            object-fit: contain !important;
            width: 100%;
            background-color: #f5f5f5;
            border-radius: 8px;
        }
        @media (max-width: 768px) {
            div[data-testid="stImage"] img {
                height: 250px !important;
            }
        }
        </style>
    """, unsafe_allow_html=True)

def get_smart_pair(all_imgs):
    choices = db.get_choices()
    view_counts = {img: 0 for img in all_imgs}
    for c in choices:
        a = c.get('img_a') or c.get('1')
        b = c.get('img_b') or c.get('2')
        if a in view_counts: view_counts[a] += 1
        if b in view_counts: view_counts[b] += 1
    
    if not view_counts: return random.sample(all_imgs, 2)
    min_val = min(view_counts.values())
    pool = [img for img, cnt in view_counts.items() if cnt <= min_val + 1]
    if len(pool) < 2: pool = all_imgs
    return random.sample(pool, 2)

def save_and_next(img_a, img_b, result):
    db.save_choice(
        user_id=st.session_state.user_id,
        img_a=img_a,
        img_b=img_b,
        result=result
    )
    st.session_state.pair = None


def render_login_screen():
    c1, c2, c3 = st.columns([1, 2, 1])
    
    with c2:
        if 'lang_code' not in st.session_state:
            st.session_state.lang_code = "TR"
            
        sel_lang = st.radio("Language / Dil:", ["🇹🇷 Türkçe", "🇬🇧 English"], horizontal=True)
        current_lang = "TR" if "Türkçe" in sel_lang else "EN"
        st.session_state.lang_code = current_lang
        
        txt = LANG_PACK[current_lang]
        
        st.markdown("---")
        st.title(txt["login_title"])
        
        if 'login_step' not in st.session_state:
            st.session_state.login_step = 'check_nick'

        if st.session_state.login_step == 'check_nick':
            st.markdown(txt["login_subtitle"])
            with st.form("nick_form"):
                nick_input = st.text_input(txt["lbl_nick"])
                check_btn = st.form_submit_button(txt["btn_continue"])
                
                if check_btn and nick_input:
                    user_info = db.get_user_info(nick_input)
                    if user_info:
                        if user_info.get('age_range') and user_info.get('gender'):
                            # TAMAMEN KAYITLI
                            st.session_state.user_id = user_info['user_id']
                            st.session_state.nickname = user_info['nickname']
                            st.success(f"{txt['btn_login_success']} {user_info['nickname']}")
                            time.sleep(1) 
                            st.rerun()
                        else:
                            # BİLGİ EKSİK
                            st.session_state.temp_nick = user_info['nickname']
                            st.session_state.login_step = 'update_profile'
                            st.rerun()
                    else:
                        # YENİ KULLANICI
                        st.session_state.temp_nick = nick_input
                        st.session_state.login_step = 'register_new'
                        st.rerun()

        elif st.session_state.login_step in ['update_profile', 'register_new']:
            is_register = st.session_state.login_step == 'register_new'
            btn_text = txt["btn_register"] if is_register else txt["btn_update"]
            
            st.info(f"User: **{st.session_state.temp_nick}**")
            
            with st.form("detail_form"):
                age = st.selectbox(txt["lbl_age"], ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"])
                gender = st.selectbox(txt["lbl_gender"], txt["gender_opts"])
                
                with st.expander(txt["kvkk_expander"]):
                    st.markdown(txt["kvkk_text"])
                
                kvkk = st.checkbox(txt["kvkk_check"])
                submit_btn = st.form_submit_button(btn_text)
                
                if submit_btn:
                    if kvkk:
                        if is_register:
                            new_uid = db.register_user(st.session_state.temp_nick, age, gender)
                        else:
                            db.update_user_profile(st.session_state.temp_nick, age, gender)
                            u_info = db.get_user_info(st.session_state.temp_nick)
                            new_uid = u_info['user_id'] if u_info else None
                            
                        if new_uid:
                            st.session_state.user_id = new_uid
                            st.session_state.nickname = st.session_state.temp_nick
                            st.success(txt["btn_login_success"])
                            
                            time.sleep(1)
                            st.rerun()
                    else:
                        st.error(txt["kvkk_warning"])

def render_voting_section(txt, all_imgs):
    if len(all_imgs) < 2:
        st.warning(txt["err_no_images"])
        return

    if 'pair' not in st.session_state or st.session_state.pair is None:
        st.session_state.pair = get_smart_pair(all_imgs)

    img_a, img_b = st.session_state.pair

    col1, col2 = st.columns(2)
    
    with col1:
        st.image(load_image_cached(os.path.join(IMAGES_DIR, img_a)), use_container_width=True, caption="A")
        st.button(
            txt["vote_btn_a"], 
            use_container_width=True, 
            key="btn_a",
            on_click=save_and_next, 
            args=(img_a, img_b, "A")
        )

    with col2:
        st.image(load_image_cached(os.path.join(IMAGES_DIR, img_a)), use_container_width=True, caption="B")
        st.button(
            txt["vote_btn_b"], 
            use_container_width=True, 
            key="btn_b",
            on_click=save_and_next,
            args=(img_a, img_b, "B")
        )

    st.markdown("---")
    
    c_mid = st.container()
    with c_mid:
        st.button(
            txt["vote_both_good"], 
            use_container_width=True,
            key="btn_both_good",
            on_click=save_and_next,
            args=(img_a, img_b, "Both Good")
        )
        
        st.button(
            txt["vote_both_bad"], 
            use_container_width=True,
            key="btn_both_bad",
            on_click=save_and_next,
            args=(img_a, img_b, "Both Bad")
        )

def render_stats_section(txt):
    st.header(txt["tab_stats"])
    
    user_id = st.session_state.user_id
    vote_count = db.get_user_vote_count(user_id)
    
    if vote_count < 50:
        rank = txt["rank_title_1"]
        msg = txt["rank_msg_1"]
        next_rank = 50
        progress = vote_count / 50
    elif vote_count < 200:
        rank = txt["rank_title_2"]
        msg = txt["rank_msg_2"]
        next_rank = 200
        progress = (vote_count - 50) / 150
    else:
        rank = txt["rank_title_3"]
        msg = txt["rank_msg_3"]
        next_rank = 1000 
        progress = 1.0

    col1, col2 = st.columns(2)
    
    with col1:
        st.metric(label=txt["vote_stats_count"], value=vote_count)
    
    with col2:
        st.metric(label=txt["rank_label"], value=rank)

    st.markdown("---")
    
    if vote_count < 200:
        st.write(f"{txt['rank_next_msg']} **{next_rank - vote_count}**")
        st.progress(progress)
    else:
        st.success(txt["rank_max_msg"])
        
    st.info(f"💡 **Info:** {msg}")

def render_about_section(txt):
    st.markdown(f"## {txt['about_title']}")
    st.write(txt['about_intro'])
    st.markdown("---")

    c1, c2 = st.columns([1, 2])
    with c1:
        st.info(f"**{txt['about_tech_title']}**")
    with c2:
        st.write(txt['about_tech_desc'])

    st.markdown(f"### 🏆 {txt['tier_class_label']}")
    
    col_t1, col_t2, col_t3 = st.columns(3)
    
    with col_t1:
        st.markdown(f"""
        <div style="background-color:#FFF8E1; color:#333333; padding:15px; border-radius:10px; border:2px solid #FFD700; text-align:center;">
            <h3 style="color:#B8860B; margin:0;">{txt['tier_legendary']}</h3>
            <h2 style="margin:0; color:#333333;">%90+</h2>
            <p style="color:#333333;">{txt['tier_rate_label']}</p>
            <hr style="border-top: 1px solid #B8860B;">
            <p style="font-size:11px; color:#333333;">{txt['tier_desc_legendary']}</p>
        </div>
        """, unsafe_allow_html=True)
        
    with col_t2:
        st.markdown(f"""
        <div style="background-color:#F3E5F5; color:#333333; padding:15px; border-radius:10px; border:2px solid #9C27B0; text-align:center;">
            <h3 style="color:#6A1B9A; margin:0;">{txt['tier_epic']}</h3>
            <h2 style="margin:0; color:#333333;">%75+</h2>
            <p style="color:#333333;">{txt['tier_rate_label']}</p>
            <hr style="border-top: 1px solid #9C27B0;">
            <p style="font-size:11px; color:#333333;">{txt['tier_desc_epic']}</p>
        </div>
        """, unsafe_allow_html=True)

    with col_t3:
        st.markdown(f"""
        <div style="background-color:#E3F2FD; color:#333333; padding:15px; border-radius:10px; border:2px solid #2196F3; text-align:center;">
            <h3 style="color:#0D47A1; margin:0;">{txt['tier_rare']}</h3>
            <h2 style="margin:0; color:#333333;">%50+</h2>
            <p style="color:#333333;">{txt['tier_rate_label']}</p>
            <hr style="border-top: 1px solid #2196F3;">
            <p style="font-size:11px; color:#333333;">{txt['tier_desc_rare']}</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(f"### {txt['about_burn_title']}")
    st.warning(txt['about_burn_desc'])

def main():
    try:
        # 1. Önce CSS ve Session kontrollerini yapalım
        load_custom_css()

        if "user_id" not in st.session_state:
            st.session_state.user_id = None

        if st.session_state.user_id is None:
            render_login_screen()
            return

        lang_code = st.session_state.get('lang_code', 'TR')
        t = LANG_PACK[lang_code]

        col_info, col_logout = st.columns([8, 2])
        col_info.info(f"👤 {st.session_state.nickname}")
        
        if col_logout.button("Exit / Çıkış", key="logout_top"):
            keys_to_clear = ['user_id', 'nickname', 'temp_nick', 'login_step', 'pair']
            for key in keys_to_clear:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()

        # --- KRİTİK NOKTA: Resim Listesi ---
        # Bu satır render_voting_section çağrılmadan ÖNCE olmalı
        # Ayrıca klasörün varlığını kontrol ediyoruz ki 500 hatası vermesin
        if not os.path.exists(IMAGES_DIR):
            st.error(f"HATA: Resim klasörü bulunamadı: {IMAGES_DIR}")
            st.stop()
            
        all_imgs = [f for f in os.listdir(IMAGES_DIR) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]

        if not all_imgs:
            st.warning("Klasörde hiç resim bulunamadı!")

        # Sekmeler
        tab1, tab2, tab3 = st.tabs([t["tab_vote"], t["tab_stats"], t["tab_about"]])
        
        with tab1:
            # Listeyi parametre olarak gönderiyoruz
            render_voting_section(t, all_imgs)
            
        with tab2:
            render_stats_section(t)
        with tab3:
            render_about_section(t)

    except Exception as e:
        # HATA YAKALAYICI:
        # Uygulama çökmek yerine hatayı buraya yazacak
        st.error("Uygulama çalışırken bir hata oluştu:")
        st.exception(e)

if __name__ == "__main__":
    main()