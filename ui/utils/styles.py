import streamlit as st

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