import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
from datetime import datetime

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="Taş Ocağı Bulut ERP", layout="wide")

# --- GOOGLE SHEETS BAĞLANTISI ---
# Not: Bağlantı ayarlarını Streamlit Dashboard üzerinden yapacağız
conn = st.connection("gsheets", type=GSheetsConnection)

def verileri_oku(sekme):
    return conn.read(worksheet=sekme, ttl="0") # ttl=0 veriyi her seferinde canlı çeker

# --- YAN MENÜ ---
st.sidebar.title("🚛 Taş Ocağı ERP (Google Bulut)")
menu = ["📊 Dashboard", "⚖️ Kantar Girişi", "👥 Cari Yönetimi"]
choice = st.sidebar.selectbox("Menü", menu)

if choice == "📊 Dashboard":
    st.title("İşletme Genel Özeti")
    kantar_df = verileri_oku("kantar")
    
    col1, col2, col3 = st.columns(3)
    if not kantar_df.empty:
        with col1:
            st.metric("Toplam Sevk (Ton)", f"{kantar_df['net'].sum():.2f}")
        with col2:
            st.metric("Kayıtlı Sevkiyat", len(kantar_df))
        
        st.subheader("Son 10 Sevkiyat")
        st.dataframe(kantar_df.tail(10), use_container_width=True)

elif choice == "⚖️ Kantar Girişi":
    st.title("Kantar Tartım Girişi")
    cariler_df = verileri_oku("cariler")
    
    with st.form("kantar_form"):
        cari = st.selectbox("Müşteri Seçin", cariler_df['isim'].tolist() if not cariler_df.empty else [])
        plaka = st.text_input("Plaka")
        malzeme = st.selectbox("Malzeme", ["0-5 Mıcır", "Agrega", "Balast"])
        brut = st.number_input("Brüt (kg)", step=10.0)
        tara = st.number_input("Tara (kg)", step=10.0)
        
        if st.form_submit_button("Kaydet ve Google Bulut'a Gönder"):
            net = (brut - tara) / 1000
            yeni_veri = pd.DataFrame([{
                "id": datetime.now().strftime("%Y%m%d%H%M%S"),
                "cari_isim": cari,
                "plaka": plaka.upper(),
                "malzeme": malzeme,
                "brut": brut,
                "tara": tara,
                "net": net,
                "tarih": datetime.now().strftime("%Y-%m-%d %H:%M")
            }])
            
            # Google Sheets'e ekle
            mevcut_kantar = verileri_oku("kantar")
            guncel_kantar = pd.concat([mevcut_kantar, yeni_veri], ignore_index=True)
            conn.update(worksheet="kantar", data=guncel_kantar)
            st.success("İşlem Başarılı! Veri Google E-Tablolar'a kaydedildi.")

elif choice == "👥 Cari Yönetimi":
    st.title("Müşteri Kayıtları")
    yeni_cari = st.text_input("Yeni Firma Adı")
    if st.button("Kaydet"):
        mevcut_cariler = verileri_oku("cariler")
        yeni_satir = pd.DataFrame([{"isim": yeni_cari, "bakiye": 0}])
        guncel_cariler = pd.concat([mevcut_cariler, yeni_satir], ignore_index=True)
        conn.update(worksheet="cariler", data=guncel_cariler)
        st.success("Yeni cari eklendi.")
        st.rerun()
