import streamlit as st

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
    
    # Tier Kartları (HTML kullanımı olduğu için burası View katmanına aittir)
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