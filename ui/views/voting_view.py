import streamlit as st
import os
from ui.utils.helpers import load_image_cached
from ui.core.algorithm import get_smart_pair
from config.settings import IMAGES_DIR

def save_and_next(img_a, img_b, result, db):
    """Callback: Oyu kaydeder ve sıradaki çift için state'i sıfırlar."""
    db.save_choice(
        user_id=st.session_state.user_id,
        img_a=img_a,
        img_b=img_b,
        result=result
    )
    st.session_state.pair = None

def render_voting_section(txt, all_imgs, db):
    if len(all_imgs) < 2:
        st.warning(txt["err_no_images"])
        return

    # Eğer bir çift seçili değilse, algoritmayı çağır
    if st.session_state.pair is None:
        st.session_state.pair = get_smart_pair(all_imgs, db)

    img_a, img_b = st.session_state.pair

    col1, col2 = st.columns(2)
    
    with col1:
        st.image(load_image_cached(os.path.join(IMAGES_DIR, img_a)), use_container_width=True, caption="A")
        st.button(
            txt["vote_btn_a"], 
            use_container_width=True, 
            key="btn_a",
            on_click=save_and_next, 
            args=(img_a, img_b, "A", db)
        )

    with col2:
        st.image(load_image_cached(os.path.join(IMAGES_DIR, img_b)), use_container_width=True, caption="B")
        st.button(
            txt["vote_btn_b"], 
            use_container_width=True, 
            key="btn_b",
            on_click=save_and_next,
            args=(img_a, img_b, "B", db)
        )

    st.markdown("---")
    
    # Eşitlik Butonları
    c_mid = st.container()
    with c_mid:
        st.button(
            txt["vote_both_good"], 
            use_container_width=True,
            key="btn_both_good",
            on_click=save_and_next,
            args=(img_a, img_b, "Both Good", db)
        )
        
        st.button(
            txt["vote_both_bad"], 
            use_container_width=True,
            key="btn_both_bad",
            on_click=save_and_next,
            args=(img_a, img_b, "Both Bad", db)
        )