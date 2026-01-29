import streamlit as st

def render_stats_section(txt, db):
    st.header(txt["tab_stats"])
    
    user_id = st.session_state.user_id
    vote_count = db.get_user_vote_count(user_id)
    
    # Rütbe Mantığı (View içinde görselleştirme mantığı olarak kalabilir)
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