cat <<EOF > /home/goldtracker/app.py
import streamlit as st
import pandas as pd
import yfinance as yf
from datetime import datetime
import os

DATA_FILE = '/app/data/inventory.csv'
st.set_page_config(page_title="Gold", layout="wide")

def get_price():
    try: return yf.Ticker("XAUEUR=X").history(period="1d")['Close'].iloc[-1]
    except: return 0.0

st.title("🪙 Gold Tracker")
price = get_price()
st.metric("Goldpreis / oz", f"{price:.2f} €")

if not os.path.exists(DATA_FILE):
    pd.DataFrame(columns=["Datum", "Art", "Name", "Gewicht", "Einheit", "Preis", "Anzahl"]).to_csv(DATA_FILE, index=False)
df = pd.read_csv(DATA_FILE)

with st.sidebar:
    with st.form("add"):
        dt = st.date_input("Datum")
        typ = st.selectbox("Typ", ["Münze", "Barren"])
        nam = st.text_input("Name")
        anz = st.number_input("Anzahl", 1)
        gew = st.number_input("Gewicht", 1.0)
        einh = st.selectbox("Einh", ["oz", "g"])
        pr = st.number_input("Preis Gesamt", 0.0)
        if st.form_submit_button("Save"):
            new = pd.DataFrame([{"Datum":dt,"Art":typ,"Name":nam,"Gewicht":gew,"Einheit":einh,"Preis":pr,"Anzahl":anz}])
            pd.concat([df, new]).to_csv(DATA_FILE, index=False)
            st.rerun()

st.dataframe(df, use_container_width=True)
EOF
