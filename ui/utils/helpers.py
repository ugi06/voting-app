import os
import json
import streamlit as st
from PIL import Image

@st.cache_data(show_spinner=False)
def load_image_cached(image_path):
    # Resmi diskten bir kere okur, sonra hafızadan getirir
    return Image.open(image_path)

@st.cache_data
def load_language_pack(root_path):
    # config klasörünün yerini root_path üzerinden bulur
    config_path = os.path.join(root_path, 'config', 'lang.json')
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        st.error(f"Language file not found at: {config_path}")
        st.stop()