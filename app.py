import streamlit as st
import pandas as pd
import yfinance as yf
from datetime import datetime
import os

# --- KONFIGURATION ---
DATA_FILE = 'data/inventory.csv'
st.set_page_config(page_title="Mein Gold Tresor", page_icon="🪙", layout="wide")

# --- FUNKTIONEN ---
def get_gold_price_eur():
    try:
        # XAUEUR=X ist der Ticker für Gold in Euro
        ticker = yf.Ticker("XAUEUR=X")
        # Hole den letzten Preis
        hist = ticker.history(period="1d")
        if not hist.empty:
            return hist['Close'].iloc[-1]
    except:
        pass
    return 0.0

def load_data():
    if not os.path.exists(DATA_FILE):
        return pd.DataFrame(columns=["Kaufdatum", "Typ", "Name", "Gewicht_Wert", "Einheit", "Kaufpreis_Gesamt", "Anzahl"])
    return pd.read_csv(DATA_FILE)

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

# --- SEITENAUFBAU ---
st.title("🪙 Mein Edelmetall Manager")

# 1. LIVE PREISE
current_price_per_oz = get_gold_price_eur()
current_price_per_g = current_price_per_oz / 31.1035 if current_price_per_oz else 0

col1, col2, col3 = st.columns(3)
col1.metric("Goldpreis (Spot) pro Unze (oz)", f"{current_price_per_oz:.2f} €")
col2.metric("Goldpreis (Spot) pro Gramm (g)", f"{current_price_per_g:.2f} €")
col3.markdown("[🌍 Aktuelle ESG Ankaufspreise prüfen](https://www.esg-edelmetalle.de/gold/ankaufspreise.html)")

# 2. DATEN LADEN
df = load_data()

# 3. SIDEBAR: NEUER KAUF
with st.sidebar:
    st.header("➕ Bestand hinzufügen")
    with st.form("buy_form"):
        date = st.date_input("Kaufdatum", datetime.now())
        m_type = st.selectbox("Typ", ["Münze", "Barren", "Schmuck"])
        name = st.text_input("Name/Modell", "z.B. Krügerrand")
        amount = st.number_input("Anzahl", min_value=1, value=1)
        weight = st.number_input("Gewicht pro Stück", value=1.0)
        unit = st.selectbox("Einheit", ["oz", "g"])
        price = st.number_input("Kaufpreis GESAMT (€)", value=0.0)
        
        submitted = st.form_submit_button("Eintragen")
        if submitted:
            new_entry = {
                "Kaufdatum": date,
                "Typ": m_type,
                "Name": name,
                "Gewicht_Wert": weight,
                "Einheit": unit,
                "Kaufpreis_Gesamt": price,
                "Anzahl": amount
            }
            df = pd.concat([df, pd.DataFrame([new_entry])], ignore_index=True)
            save_data(df)
            st.success("Gespeichert!")
            st.rerun()

    st.divider()
    
    # 4. SIMULATOR IN DER SIDEBAR
    st.header("🧮 Simulator")
    sim_price = st.slider("Simulierter Goldpreis (pro Unze)", 
                          min_value=1500.0, 
                          max_value=5000.0, 
                          value=float(current_price_per_oz), 
                          step=50.0)
    sim_price_g = sim_price / 31.1035

# --- BERECHNUNG DES BESTANDS ---
if not df.empty:
    # Hilfsfunktion zur Umrechnung in Gramm für die Bewertung
    def calculate_total_grams(row):
        weight = row['Gewicht_Wert']
        if row['Einheit'] == 'oz':
            weight = weight * 31.1035
        return weight * row['Anzahl']

    df['Gesamt_Gramm'] = df.apply(calculate_total_grams, axis=1)
    
    # Aktueller Wert basierend auf Spot
    df['Aktueller_Wert'] = df['Gesamt_Gramm'] * current_price_per_g
    # Simulierter Wert
    df['Simulierter_Wert'] = df['Gesamt_Gramm'] * sim_price_g
    
    # Gewinn/Verlust
    df['GuV_Absolut'] = df['Aktueller_Wert'] - df['Kaufpreis_Gesamt']
    df['GuV_Prozent'] = (df['GuV_Absolut'] / df['Kaufpreis_Gesamt']) * 100

    # KPIs
    total_invested = df['Kaufpreis_Gesamt'].sum()
    total_value = df['Aktueller_Wert'].sum()
    sim_total_value = df['Simulierter_Wert'].sum()
    total_profit = total_value - total_invested

    # --- DASHBOARD ANZEIGE ---
    st.divider()
    kpi1, kpi2, kpi3 = st.columns(3)
    kpi1.metric("Aktueller Gesamtwert (Spot)", f"{total_value:.2f} €", delta=f"{total_profit:.2f} €")
    kpi2.metric("Investiertes Kapital", f"{total_invested:.2f} €")
    kpi3.metric("Bei simuliertem Kurs", f"{sim_total_value:.2f} €", delta=f"{sim_total_value - total_value:.2f} € vs. heute")

    st.subheader("📋 Dein Bestand")
    # Tabelle schön formatieren
    display_df = df[["Kaufdatum", "Anzahl", "Typ", "Name", "Gewicht_Wert", "Einheit", "Kaufpreis_Gesamt", "Aktueller_Wert", "GuV_Prozent"]].copy()
    display_df.columns = ["Datum", "Anz.", "Art", "Name", "Gewicht", "Einh.", "Kauf (€)", "Wert (€)", "G/V (%)"]
    
    st.dataframe(display_df.style.format({
        "Kauf (€)": "{:.2f}",
        "Wert (€)": "{:.2f}",
        "G/V (%)": "{:.2f} %"
    }), use_container_width=True)
    
    # Lösch-Funktion
    with st.expander("Eintrag löschen"):
        delete_index = st.number_input("Index zum Löschen eingeben (siehe Zeilennummer links)", min_value=0, max_value=len(df)-1, step=1)
        if st.button("Löschen"):
            df = df.drop(df.index[delete_index]).reset_index(drop=True)
            save_data(df)
            st.warning("Gelöscht.")
            st.rerun()

else:
    st.info("Noch keine Einträge. Nutze die Sidebar links, um Münzen hinzuzufügen.")
