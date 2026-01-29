import streamlit as st

def init_session():
    """Session state değişkenlerini başlatır."""
    if "user_id" not in st.session_state:
        st.session_state.user_id = None
        
    if "lang_code" not in st.session_state:
        # Varsayılan dil (İsterseniz tarayıcı diline göre logic eklenebilir)
        st.session_state.lang_code = "TR" 
        
    if "login_step" not in st.session_state:
        st.session_state.login_step = 'check_nick'
        
    if "pair" not in st.session_state:
        st.session_state.pair = None