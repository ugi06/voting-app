import os
import sys
import streamlit as st
import random
import time as t
from PIL import Image
from datetime import datetime
from collections import Counter

# --- DIZIN AYARLARI ---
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

# --- SAYFA AYARLARI (En Üstte Olmalı) ---
st.set_page_config(page_title="Görsel Oylama & Kürasyon", layout="wide", page_icon="🎨")

db = DataManager()

def get_asset_name(file_name, all_imgs):
    try:
        idx = all_imgs.index(file_name) + 1
        return f"Eser #{idx:03d}"
    except:
        return "Bilinmeyen Eser"


def load_custom_css():
    st.markdown("""
        <style>
        /* Resimlerin kapsayıcıya sığması ve kesilmemesi için */
        div[data-testid="stImage"] img {
            height: 400px; 
            object-fit: contain !important;
            width: 100%;
            background-color: #f5f5f5;
            border-radius: 8px;
        }
        /* Mobilde yükseklik ayarı */
        @media (max-width: 768px) {
            div[data-testid="stImage"] img {
                height: 250px !important;
            }
        }
        </style>
    """, unsafe_allow_html=True)

@st.cache_data(ttl=30) # 30 saniyede bir veritabanını hatırla
def get_smart_pair(all_imgs):
    # Geçmiş oyları çek
    choices = db.get_choices()
    
    # Her resim kaç kere görüntülenmiş say
    view_counts = {img: 0 for img in all_imgs}
    for c in choices:
        # Eski veri yapısında hata almamak için kontrol
        a = c.get('img_a') or c.get('1') # Sütun isimlendirmesine göre değişebilir
        b = c.get('img_b') or c.get('2')
        if a in view_counts: view_counts[a] += 1
        if b in view_counts: view_counts[b] += 1
    
    # En az görüntülenen sayısını bul
    if not view_counts: return random.sample(all_imgs, 2)
    
    min_val = min(view_counts.values())
    
    # Havuz: En az görüntülenenler ve onların +1 fazlası (çeşitlilik için)
    pool = [img for img, cnt in view_counts.items() if cnt <= min_val + 1]
    
    # Havuzda yeterli resim yoksa tüm listeye dön
    if len(pool) < 2:
        pool = all_imgs
        
    return random.sample(pool, 2)


def render_login_screen():
    # Sayfayı ortalamak için kolon yapısı
    c1, c2, c3 = st.columns([1, 2, 1])
    
    with c2: # Orta kolon
        st.title("Sanat Kürasyon Projesi")
        
        # --- ADIM 1: Hangi Aşamadayız? ---
        # Eğer henüz bir aşama yoksa, varsayılan olarak 'check_nick' (Rumuz Kontrol) olsun.
        if 'login_step' not in st.session_state:
            st.session_state.login_step = 'check_nick'

        # --- SENARYO A: SADECE RUMUZ SORMA ---
        if st.session_state.login_step == 'check_nick':
            st.markdown("Devam etmek için lütfen rumuzunuzu giriniz.")
            
            with st.form("nick_form"):
                nick_input = st.text_input("Rumuz / Takma Ad:")
                check_btn = st.form_submit_button("Devam Et")
                
                if check_btn and nick_input:
                    # Veritabanından kullanıcıyı sor
                    user_info = db.get_user_info(nick_input)
                    
                    if user_info:
                        # Kullanıcı bulundu. Bilgileri tam mı?
                        # (Hem yaş hem cinsiyet dolu olmalı)
                        if user_info.get('age_range') and user_info.get('gender'):
                            # HER ŞEY TAMAM -> DİREKT GİRİŞ
                            st.session_state.user_id = user_info['user_id']
                            st.session_state.nickname = user_info['nickname']
                            st.success(f"Tekrar hoşgeldin, {user_info['nickname']}!")
                            t.sleep(1) # 'time' yerine 't' kullanıyoruz
                            try:
                                st.rerun()
                            except:
                                st.experimental_rerun()
                        else:
                            # KULLANICI VAR AMA BİLGİ EKSİK -> GÜNCELLEME EKRANINA GİT
                            st.session_state.temp_nick = user_info['nickname']
                            st.session_state.login_step = 'update_profile'
                            st.rerun()
                    else:
                        # KULLANICI YOK -> YENİ KAYIT EKRANINA GİT
                        st.session_state.temp_nick = nick_input
                        st.session_state.login_step = 'register_new'
                        st.rerun()

        # --- SENARYO B: ESKİ KULLANICI GÜNCELLEME (UPDATE) ---
        elif st.session_state.login_step == 'update_profile':
            st.warning(f"Hoşgeldin {st.session_state.temp_nick}, proje güncellendiği için eksik demografik bilgileri tamamlamalıyız.")
            
            with st.form("update_form"):
                st.write(f"Rumuz: **{st.session_state.temp_nick}**")
                age = st.selectbox("Yaş Aralığı", ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"])
                gender = st.selectbox("Cinsiyet", ["Kadın", "Erkek", "Belirtmek İstemiyorum"])
                
                st.markdown("---")
                with st.expander("📝 KVKK ve Aydınlatma Metni"):
                    st.markdown("""
                    ### KİŞİSEL VERİLERİN KORUNMASI VE İŞLENMESİ HAKKINDA AYDINLATMA VE AÇIK RIZA METNİ
                    
                    Bu proje, üretken sanat (Generative Art) eserlerinin topluluk tercihlerine göre değerlendirilmesi amacıyla yürütülen bağımsız bir araştırma ve geliştirme çalışmasıdır. Veri Sorumlusu sıfatıyla proje ekibi olarak, 6698 sayılı Kişisel Verilerin Korunması Kanunu ("KVKK") uyarınca kişisel verilerinizi aşağıda açıklanan kapsamda işliyoruz.

                    **1. İŞLENEN KİŞİSEL VERİLERİNİZ**
                    Sisteme kayıt ve kullanım esnasında şu verileriniz işlenmektedir:
                    * **Kimlik/İletişim Bilgisi:** Rumuz (Nickname). (Gerçek adınızı kullanmak zorunda değilsiniz).
                    * **Demografik Veriler:** Yaş Aralığı ve Cinsiyet bilgileri.
                    * **İşlem Güvenliği ve Davranış:** Sisteme giriş zamanı, oylama tercihleriniz (Seçilen A/B görseli), IP adresi (otomatik sistem logları).

                    **2. VERİLERİN İŞLENME AMACI**
                    Toplanan verileriniz şu amaçlarla işlenecektir:
                    * Sanat eserlerinin beğeni oranlarının demografik gruplara (Yaş, Cinsiyet) göre analiz edilmesi ve raporlanması (Profilleme).
                    * Eserlerin "Nadirliğinin" (Rarity) ve piyasa değerinin topluluk oylarıyla belirlenmesi.
                    * Aynı kullanıcının mükerrer oy kullanmasını engellemek ve sistem güvenliğini sağlamak.
                    
                    **3. VERİLERİN AKTARILMASI (YURT DIŞI İZNİ)**
                    Projenin teknik altyapısı **Google Cloud** ve veritabanı olarak **Google Sheets** üzerinde çalışmaktadır. Bu nedenle, sisteme girdiğiniz veriler, sunucuları yurt dışında bulunan Google Inc. altyapısında saklanmaktadır. **Bu metni onaylayarak, verilerinizin hizmetin sağlanabilmesi amacıyla yurt dışına aktarılmasını ve orada saklanmasını kabul etmiş sayılırsınız.**

                    **4. HAKLARINIZ**
                    KVKK’nın 11. maddesi uyarınca; verilerinizin işlenip işlenmediğini öğrenme, işlenmişse bilgi talep etme, verilerinizin silinmesini isteme ve aleyhinize çıkan analiz sonuçlarına itiraz etme hakkına sahipsiniz.
                    
                    *Bu proje ticari bir kar amacı gütmeyen, deneysel bir yazılım çalışmasıdır.*
                    """)
                
                kvkk = st.checkbox("Aydınlatma metnini okudum, kabul ediyorum.")
                
                update_btn = st.form_submit_button("Bilgileri Güncelle ve Gir")
                
                if update_btn:
                    if kvkk:
                        # Güncelleme fonksiyonunu çağır
                        db.update_user_profile(st.session_state.temp_nick, age, gender)
                        
                        # ID bilgisini tekrar çekip içeri al
                        u_info = db.get_user_info(st.session_state.temp_nick)
                        st.session_state.user_id = u_info['user_id']
                        st.session_state.nickname = u_info['nickname']
                        
                        st.success("Bilgiler güncellendi, giriş yapılıyor...")
                        t.sleep(1)
                        st.rerun()
                    else:
                        st.error("Lütfen KVKK metnini onaylayınız.")

        # --- SENARYO C: YENİ KULLANICI KAYDI (REGISTER) ---
        elif st.session_state.login_step == 'register_new':
            st.info(f"Merhaba **{st.session_state.temp_nick}**, seni ilk kez görüyoruz. Kaydını oluşturalım.")
            
            with st.form("register_form"):
                st.write(f"Kullanılacak Rumuz: **{st.session_state.temp_nick}**")
                age = st.selectbox("Yaş Aralığı", ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"])
                gender = st.selectbox("Cinsiyet", ["Kadın", "Erkek", "Belirtmek İstemiyorum"])
                
                st.markdown("---")
                with st.expander("📝 KVKK ve Aydınlatma Metni"):
                    st.markdown("""
                    ### KİŞİSEL VERİLERİN KORUNMASI VE İŞLENMESİ HAKKINDA AYDINLATMA VE AÇIK RIZA METNİ
                    
                    Bu proje, üretken sanat (Generative Art) eserlerinin topluluk tercihlerine göre değerlendirilmesi amacıyla yürütülen bağımsız bir araştırma ve geliştirme çalışmasıdır. Veri Sorumlusu sıfatıyla proje ekibi olarak, 6698 sayılı Kişisel Verilerin Korunması Kanunu ("KVKK") uyarınca kişisel verilerinizi aşağıda açıklanan kapsamda işliyoruz.

                    **1. İŞLENEN KİŞİSEL VERİLERİNİZ**
                    Sisteme kayıt ve kullanım esnasında şu verileriniz işlenmektedir:
                    * **Kimlik/İletişim Bilgisi:** Rumuz (Nickname). (Gerçek adınızı kullanmak zorunda değilsiniz).
                    * **Demografik Veriler:** Yaş Aralığı ve Cinsiyet bilgileri.
                    * **İşlem Güvenliği ve Davranış:** Sisteme giriş zamanı, oylama tercihleriniz (Seçilen A/B görseli), IP adresi (otomatik sistem logları).

                    **2. VERİLERİN İŞLENME AMACI**
                    Toplanan verileriniz şu amaçlarla işlenecektir:
                    * Sanat eserlerinin beğeni oranlarının demografik gruplara (Yaş, Cinsiyet) göre analiz edilmesi ve raporlanması (Profilleme).
                    * Eserlerin "Nadirliğinin" (Rarity) ve piyasa değerinin topluluk oylarıyla belirlenmesi.
                    * Aynı kullanıcının mükerrer oy kullanmasını engellemek ve sistem güvenliğini sağlamak.
                    
                    **3. VERİLERİN AKTARILMASI (YURT DIŞI İZNİ)**
                    Projenin teknik altyapısı **Google Cloud** ve veritabanı olarak **Google Sheets** üzerinde çalışmaktadır. Bu nedenle, sisteme girdiğiniz veriler, sunucuları yurt dışında bulunan Google Inc. altyapısında saklanmaktadır. **Bu metni onaylayarak, verilerinizin hizmetin sağlanabilmesi amacıyla yurt dışına aktarılmasını ve orada saklanmasını kabul etmiş sayılırsınız.**

                    **4. HAKLARINIZ**
                    KVKK’nın 11. maddesi uyarınca; verilerinizin işlenip işlenmediğini öğrenme, işlenmişse bilgi talep etme, verilerinizin silinmesini isteme ve aleyhinize çıkan analiz sonuçlarına itiraz etme hakkına sahipsiniz.
                    
                    *Bu proje ticari bir kar amacı gütmeyen, deneysel bir yazılım çalışmasıdır.*
                    """)
                
                kvkk = st.checkbox("Aydınlatma metnini okudum, kabul ediyorum.")
                
                reg_btn = st.form_submit_button("Kaydı Tamamla ve Gir 🚀")
                
                if reg_btn:
                    if kvkk:
                        # Yeni kayıt fonksiyonunu çağır
                        new_uid = db.register_user(st.session_state.temp_nick, age, gender)
                        
                        if new_uid:
                            st.session_state.user_id = new_uid
                            st.session_state.nickname = st.session_state.temp_nick
                            st.success("Kayıt Başarılı! Yönlendiriliyorsunuz...")
                            t.sleep(1)
                            st.rerun()
                    else:
                        st.error("Lütfen KVKK metnini onaylayınız.")
                    

def main():
    # CSS'i yükle
    load_custom_css()

    # Session State Kontrolleri
    if "user_id" not in st.session_state:
        st.session_state.user_id = None

    # --- AKIŞ KONTROLÜ ---
    
    # 1. Kullanıcı Giriş Yapmamışsa -> Login Ekranı
    if st.session_state.user_id is None:
        render_login_screen()
        return  # Fonksiyonu burada kes, aşağıya inme.

    # 2. Kullanıcı Giriş Yapmışsa -> Ana Uygulama (Tab Yapısı)
    
    # Üst bar (Kullanıcı bilgisi ve Çıkış)
    col_info, col_logout = st.columns([8, 2])
    col_info.info(f"👤 Kullanıcı: **{st.session_state.nickname}**")
    
    if col_logout.button("Çıkış Yap", key="logout_top"):
        # Hafızadaki tüm giriş ve aşama bilgilerini siliyoruz
        keys_to_clear = ['user_id', 'nickname', 'temp_nick', 'login_step', 'pair']
        for key in keys_to_clear:
            if key in st.session_state:
                del st.session_state[key]
        
        # Sayfayı en başa (tertemiz hale) döndürüyoruz
        st.rerun()

    # Sekmeler
    tab1, tab2, tab3 = st.tabs(["📸 Oylama Ekranı", "📊 İstatistiklerim", "ℹ️ Hakkında"])
    
    with tab1:
        render_voting_section() # Mevcut fonksiyonunuzu buraya bağlıyoruz
    
    with tab2:
        render_stats_section() # Mevcut fonksiyonunuzu buraya bağlıyoruz
        
    with tab3:
        render_about_section()
 

def render_about_section():
    st.title("Projemize Hoş Geldiniz")
    col1, col2 = st.columns([3, 2])
    
    with col1:
        st.markdown("""
        ### Estetik Bir Keşif Yolculuğu
        Bu platform, görsel tercihlerimizi ve estetik algılarımızı daha iyi anlamak için tasarlanmış bir kürasyon alanıdır. 
        Burada yapacağınız her seçim, hangi formların ve renklerin insan ruhunda daha güçlü bir karşılık bulduğunu anlamamıza yardımcı olur.
        
        ### Nasıl Katkıda Bulunabilirsiniz?
        - **Giriş Yapın:** Sol menüden kendinize bir rumuz belirleyin.
        - **Kıyaslayın:** 'Seçim Ekranı' sekmesinde karşınıza çıkan iki görselden size daha yakın geleni işaretleyin.
        - **Şekillendirin:** Tercihleriniz, ileride oluşturacağımız yeni serilerin ve tasarımların temelini oluşturacak.
        
        *Katılımınız bizim için çok değerli. İyi keşifler!*
        """)
        if st.session_state.user_id is None:
            st.info("💡 Başlamak için sol menüdeki **Katılımcı Paneli** üzerinden giriş yapabilirsiniz.")
        st.divider()
        st.caption("© 2026 Tüm Hakları Saklıdır.")

def render_voting_section():
    all_imgs = sorted([f for f in os.listdir(IMAGES_DIR) if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))])
    if len(all_imgs) < 2:
        st.warning("Oylama için en az 2 görsel gerekli.")
        return

    if 'pair' not in st.session_state or st.session_state.pair is None:
        st.session_state.pair = get_smart_pair(all_imgs)
    
    img_a, img_b = st.session_state.pair

    st.markdown("""
        <style>
        [data-testid="stImage"] img {
            height: 450px; 
            object-fit: cover;
            border-radius: 15px;
        }
        .stButton button {
            height: 60px;
            font-size: 20px !important;
        }
        </style>
    """, unsafe_allow_html=True)

    spacer1, col1, spacer2, col2, spacer3 = st.columns([0.5, 4, 0.5, 4, 0.5])
    
    with col1:
        st.image(Image.open(os.path.join(IMAGES_DIR, img_a)), use_container_width=True)
        if st.button(" .✅:: ", use_container_width=True, key="btn_a"):
            save_and_next(img_a, img_b, "A")
            
    with col2:
        st.image(Image.open(os.path.join(IMAGES_DIR, img_b)), use_container_width=True)
        if st.button(" ::✅. ", use_container_width=True, key="btn_b"):
            save_and_next(img_a, img_b, "B")

    st.write("###") 
    _, c_mid, _ = st.columns([2, 6, 2]) 
    with c_mid:
        sub_col1, sub_col2 = st.columns(2)
        with sub_col1:
            if st.button("✅ İkisi de İyi ✅", use_container_width=True):
                save_and_next(img_a, img_b, "Both Good")
        with sub_col2:
            if st.button("❌ İkisi de Kötü ❌", use_container_width=True):
                save_and_next(img_a, img_b, "Both Bad")

def save_and_next(img_a, img_b, result):
    db.save_choice(
        user_id=st.session_state.user_id,
        img_a=img_a,
        img_b=img_b,
        result=result
    )
    st.session_state.pair = None
    st.rerun()

def render_stats_section():
    st.title("📊 Geçmiş Seçimlerin")
    choices = db.get_choices()
    my_choices = [c for c in choices if str(c.get("user_id")) == str(st.session_state.user_id)]

    if not my_choices:
        st.info("Henüz seçim yapmadınız.")
        return

    st.metric("Toplam Oy", len(my_choices))
    with st.expander("Son Seçimlerini Gör"):
        for c in reversed(my_choices[-10:]):
            st.write(f"🕒 {c['timestamp'][:16]} | Sonuç: **{c['result']}**")

def render_about_section():
    st.markdown("## 🧬 Algoritmik Sanat ve Kolektif Kürasyon")
    
    st.write("""
    Bu proje, sanatın değerinin  **topluluğun kolektif zekası** tarafından belirlendiği deneysel bir kürasyon platformudur.
    """)
    
    st.markdown("---")

    # 1. Bölüm: Nasıl Çalışır (Teknoloji)
    c1, c2 = st.columns([1, 2])
    with c1:
        st.info("**🛠️ Nasıl Üretildi?**")
    with c2:
        st.write("""
        Gördüğünüz her görsel, **Python** tabanlı üretken (generative) algoritmalarla; 
        fraktal geometri, kaos teorisi ve rastgelelik parametreleri (`angle_amp`, `step`, `n_sides`) 
        kullanılarak "sıfırdan" hesaplanmıştır. Hiçbir görsel bir diğerinin kopyası değildir.
        """)

    st.markdown("### 🏆 Nadirlik ve Değer Sistemi (Tier System)")
    st.write("""
    Sizin oylarınız, eserlerin kaderini belirler. Arka planda çalışan algoritma, 
    her eserin **Kazanma Oranını (Win Rate)** hesaplar ve onları aşağıdaki sınıflara ayırır:
    """)

    # Tier Sistemini Görselleştirelim
    # settings.py'deki kurallara atıfta bulunuyoruz
    col_t1, col_t2, col_t3 = st.columns(3)
    
    with col_t1:
        st.markdown("""
        <div style="background-color:#FFF8E1; padding:15px; border-radius:10px; border:2px solid #FFD700; text-align:center;">
            <h3 style="color:#B8860B; margin:0;">LEGENDARY</h3>
            <p style="font-size:12px;">Efsanevi Sınıf</p>
            <h2 style="margin:0;">%90+</h2>
            <p>Kazanma Oranı</p>
        </div>
        """, unsafe_allow_html=True)
        
    with col_t2:
        st.markdown("""
        <div style="background-color:#F3E5F5; padding:15px; border-radius:10px; border:2px solid #9C27B0; text-align:center;">
            <h3 style="color:#6A1B9A; margin:0;">EPIC</h3>
            <p style="font-size:12px;">Destansı Sınıf</p>
            <h2 style="margin:0;">%75+</h2>
            <p>Kazanma Oranı</p>
        </div>
        """, unsafe_allow_html=True)

    with col_t3:
        st.markdown("""
        <div style="background-color:#E3F2FD; padding:15px; border-radius:10px; border:2px solid #2196F3; text-align:center;">
            <h3 style="color:#0D47A1; margin:0;">RARE</h3>
            <p style="font-size:12px;">Nadir Sınıf</p>
            <h2 style="margin:0;">%50+</h2>
            <p>Kazanma Oranı</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.caption("© 2026 Generative Art Voting Project | Developed with Python & Streamlit")

if __name__ == "__main__":
    main()