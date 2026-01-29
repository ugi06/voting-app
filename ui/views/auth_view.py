import streamlit as st
import time

def render_login_screen(db, lang_pack):
    # Dil seçimi için state kontrolü
    if 'lang_code' not in st.session_state:
        st.session_state.lang_code = "TR"

    c1, c2, c3 = st.columns([1, 2, 1])
    
    with c2:
        # Dil Seçici
        sel_lang = st.radio("Language / Dil:", ["🇹🇷 Türkçe", "🇬🇧 English"], horizontal=True)
        current_lang = "TR" if "Türkçe" in sel_lang else "EN"
        st.session_state.lang_code = current_lang
        
        txt = lang_pack[current_lang]
        
        st.markdown("---")
        st.title(txt["login_title"])
        
        # Adım 1: Nickname Kontrol
        if st.session_state.login_step == 'check_nick':
            st.markdown(txt["login_subtitle"])
            with st.form("nick_form"):
                nick_input = st.text_input(txt["lbl_nick"])
                check_btn = st.form_submit_button(txt["btn_continue"])
                
                if check_btn and nick_input:
                    user_info = db.get_user_info(nick_input)
                    if user_info:
                        if user_info.get('age_range') and user_info.get('gender'):
                            # Kayıtlı Kullanıcı
                            st.session_state.user_id = user_info['user_id']
                            st.session_state.nickname = user_info['nickname']
                            st.success(f"{txt['btn_login_success']} {user_info['nickname']}")
                            time.sleep(1) 
                            st.rerun()
                        else:
                            # Bilgi Eksik
                            st.session_state.temp_nick = user_info['nickname']
                            st.session_state.login_step = 'update_profile'
                            st.rerun()
                    else:
                        # Yeni Kullanıcı
                        st.session_state.temp_nick = nick_input
                        st.session_state.login_step = 'register_new'
                        st.rerun()

        # Adım 2: Kayıt veya Güncelleme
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