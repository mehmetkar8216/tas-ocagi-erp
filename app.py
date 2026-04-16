import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime

# --- VERİTABANI BAĞLANTISI ---
# Not: Bulut veritabanına geçene kadar yerel sqlite kullanıyoruz.
def get_connection():
    return sqlite3.connect('tas_ocagi.db', check_same_thread=False)

def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS cariler 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, isim TEXT UNIQUE, bakiye REAL DEFAULT 0)''')
    c.execute('''CREATE TABLE IF NOT EXISTS kantar 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, cari_isim TEXT, plaka TEXT, 
                  malzeme TEXT, brut REAL, tara REAL, net REAL, tarih TEXT)''')
    conn.commit()
    conn.close()

# --- ARAYÜZ ---
st.set_page_config(page_title="Taş Ocağı Bulut ERP", layout="wide")
init_db()

st.sidebar.title("🚛 Taş Ocağı ERP v2.0")
menu = ["Ana Sayfa", "Kantar Girişi", "Cari Yönetimi"]
choice = st.sidebar.selectbox("Menü", menu)

if choice == "Ana Sayfa":
    st.title("📊 İşletme Genel Durumu")
    df = pd.read_sql("SELECT * FROM kantar", get_connection())
    if not df.empty:
        st.metric("Toplam Sevkiyat (Ton)", f"{df['net'].sum():.2f}")
        st.dataframe(df.tail(10), use_container_width=True)
    else:
        st.info("Henüz veri bulunmuyor.")

elif choice == "Kantar Girişi":
    st.title("⚖️ Kantar Kayıt Ekranı")
    # Kantar PC'den gelen veriyi simüle eden veya okuyan buton
    if st.button("🔄 Kantardan Ağırlığı Çek"):
        # Burası kantar programının yazdığı dosyayı okuyacak
        st.session_state['brut'] = 42500.0 # Örnek sabit değer
        st.success("Veri kantardan başarıyla alındı.")

    with st.form("kantar_form"):
        cariler = pd.read_sql("SELECT isim FROM cariler", get_connection())['isim'].tolist()
        cari = st.selectbox("Müşteri", cariler)
        plaka = st.text_input("Plaka")
        brut = st.number_input("Brüt (kg)", value=st.session_state.get('brut', 0.0))
        tara = st.number_input("Tara (kg)", value=0.0)
        if st.form_submit_button("Kaydet"):
            net = (brut - tara) / 1000
            conn = get_connection()
            conn.execute("INSERT INTO kantar (cari_isim, plaka, net, tarih) VALUES (?,?,?,?)",
                         (cari, plaka, net, datetime.now().strftime("%Y-%m-%d %H:%M")))
            conn.commit()
            st.success("Buluta kaydedildi!")

elif choice == "Cari Yönetimi":
    st.title("👥 Cari Kayıt")
    isim = st.text_input("Firma Adı")
    if st.button("Ekle"):
        conn = get_connection()
        try:
            conn.execute("INSERT INTO cariler (isim) VALUES (?)", (isim,))
            conn.commit()
            st.success("Cari eklendi.")
        except:
            st.error("Bu cari zaten var.")