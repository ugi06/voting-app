import streamlit as st

def init_session():
    if "user_id" not in st.session_state:
        st.session_state.user_id = None
        
    if "lang_code" not in st.session_state:
        st.session_state.lang_code = "EN" 
        
    if "login_step" not in st.session_state:
        st.session_state.login_step = 'check_nick'
        
    if "pair" not in st.session_state:
        st.session_state.pair = None