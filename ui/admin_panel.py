import streamlit as st
import pandas as pd
import plotly.express as px
import os
import sys
import json
import zipfile
from io import BytesIO
from datetime import datetime

current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from data.database_manager import DataManager
from config.settings import IMAGES_DIR, TIER_RULES

db = DataManager()
st.set_page_config(page_title="Admin Control Tower", layout="wide")

def load_data():
    choices = db.get_choices()
    if not choices: return pd.DataFrame()
    df = pd.DataFrame(choices)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

def get_tier_info(win_rate):
    rate = win_rate if win_rate <= 1 else win_rate / 100
    if rate >= 0.90: return "Legendary", TIER_RULES["Legendary"]
    elif rate >= 0.75: return "Epic", TIER_RULES["Epic"]
    elif rate >= 0.50: return "Rare", TIER_RULES["Rare"]
    elif rate >= 0.25: return "Common", TIER_RULES["Common"]
    else: return "Draft", TIER_RULES["Draft"]

def main():
    st.title("🛡️ Strateji ve İhracat (Export) Merkezi")
    df = load_data()

    if df.empty:
        st.warning("Veritabanı boş. Analiz için oylama verisi gerekiyor.")
        return

    total_votes = len(df)
    all_im = pd.concat([df['img_a'], df['img_b']]).unique()
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Toplam Karar", total_votes)
    m2.metric("Aktif Kullanıcı", df['user_id'].nunique())
    m3.metric("Motor Verimliliği", f"%{(len(df[df['result']!='both_bad'])/total_votes)*100:.1f}")
    m4.metric("Havuz", len(all_im))

    tab_overview, tab_gallery, tab_finance, tab_export = st.tabs([
        "📊 Genel Bakış", "🏆 Görsel Kontrol", "💰 Finans & Tier", "📤 Dışa Aktar (Export)"
    ])

    with tab_overview:
        c1, c2 = st.columns(2)
        with c1: st.plotly_chart(px.pie(df, names='result', hole=0.4, title="Oy Dağılımı"), use_container_width=True)
        with c2: 
            df_trend = df.set_index('timestamp').resample('H').size().reset_index(name='Adet')
            st.plotly_chart(px.line(df_trend, x='timestamp', y='Adet', title="Trafik"), use_container_width=True)

    with tab_gallery:
        selected_nft = st.selectbox("İncelemek için resim seçin:", all_im)
        if selected_nft:
            col_img, col_stats = st.columns(2)
            with col_img:
                img_p = os.path.join(IMAGES_DIR, selected_nft)
                if os.path.exists(img_p): st.image(img_p, use_container_width=True)
            with col_stats:
                wins = len(df[((df['img_a']==selected_nft)&(df['result']=='A')) | ((df['img_b']==selected_nft)&(df['result']=='B'))])
                total = len(df[(df['img_a']==selected_nft) | (df['img_b']==selected_nft)])
                wr = (wins/total) if total > 0 else 0
                t_name, _ = get_tier_info(wr)
                st.metric("Win Rate", f"%{wr*100:.1f}")
                st.write(f"**Durum:** {t_name} Tier")

    analysis = []
    for im in all_im:
        wins = len(df[((df['img_a']==im)&(df['result']=='A')) | ((df['img_b']==im)&(df['result']=='B'))])
        total = len(df[(df['img_a']==im) | (df['img_b']==im)])
        wr = (wins/total) if total > 0 else 0
        t_name, rules = get_tier_info(wr)
        analysis.append({
            "image": im, "Win Rate": wr, "Tier": t_name,
            "Price": rules["price"], "Royalty": rules["royalty"],
            "Copies": rules["copies"], "Sale_Type": rules["sale_type"]
        })
    finance_df = pd.DataFrame(analysis).sort_values(by="Win Rate", ascending=False)

    with tab_finance:
        st.subheader("💵 Pazar Değerleme Tablosu")
        st.dataframe(finance_df, use_container_width=True)

    with tab_export:
        st.subheader("📤 Veri ve Metadata İhracatı")
        
        col_ex1, col_ex2 = st.columns(2)
        
        with col_ex1:
            st.markdown("### 1. Finansal Raporu İndir")
            st.write("Tüm resimlerin performans ve fiyat listesini Excel/CSV olarak alabilirsiniz.")
            csv_data = finance_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 CSV Olarak İndir",
                data=csv_data,
                file_name=f"im_market_report_{datetime.now().strftime('%Y%m%d')}.csv",
                mime='text/csv',
            )

        with col_ex2:
            st.markdown("### 2. Standart Metadata (JSON) Export")
            st.write("Pazara yüklemek için tüm resimlere kimlik kartı oluştur.")
            
            if st.button("🚀 Tüm Metadata Dosyalarını Hazırla (ZIP)"):
                zip_buffer = BytesIO()
                with zipfile.ZipFile(zip_buffer, "a", zipfile.ZIP_DEFLATED, False) as zip_file:
                    for _, row in finance_df.iterrows():
                        metadata = {
                            "name": row['NFT'],
                            "description": f"Bu eser oylama sisteminde %{row['Win Rate']*100:.1f} başarı yakalamıştır.",
                            "image": f"ipfs://YOUR_CID/{row['NFT']}",
                            "attributes": [
                                {"trait_type": "Tier", "value": row['Tier']},
                                {"trait_type": "Price", "value": f"{row['Price']} ETH"},
                                {"trait_type": "Win Rate", "value": f"{row['Win Rate']*100:.1f}"}
                            ]
                        }
                        json_name = row['NFT'].replace('.png', '.json')
                        zip_file.writestr(json_name, json.dumps(metadata, indent=4))
                
                st.download_button(
                    label="📂 Metadata ZIP İndir",
                    data=zip_buffer.getvalue(),
                    file_name="ntf_metadata_package.zip",
                    mime="application/zip"
                )
        
        st.markdown("---")
        st.info("""...""")

if __name__ == "__main__":
    main()