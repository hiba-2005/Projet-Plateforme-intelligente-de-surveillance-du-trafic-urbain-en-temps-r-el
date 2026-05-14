import sys
import pandas as pd
import streamlit as st
import folium
from sqlalchemy import create_engine
from streamlit_folium import st_folium
from streamlit_autorefresh import st_autorefresh

# Ajouter la racine du projet pour importer database/db_config.py
project_root = "/workspaces/hadoop-workshop/Projet Traffic"
if project_root not in sys.path:
    sys.path.append(project_root)

from database.db_config import DB_CONFIG

st.set_page_config(page_title="Smart Traffic Marrakech", layout="wide")

# ----------------------------
# STYLE UNIQUEMENT
# ----------------------------
st.markdown("""
<style>
.main {
    background: linear-gradient(180deg, #f8fafc 0%, #eef2f7 100%);
}

.block-container {
    padding-top: 1.2rem;
    padding-bottom: 2rem;
    max-width: 1400px;
}

h1, h2, h3 {
    color: #1f2937;
}

.top-banner {
    background: linear-gradient(135deg, #0f172a 0%, #1d4ed8 100%);
    padding: 22px 26px;
    border-radius: 20px;
    color: white;
    margin-bottom: 20px;
    box-shadow: 0 10px 24px rgba(15, 23, 42, 0.16);
}

.top-banner-title {
    font-size: 32px;
    font-weight: 800;
    margin-bottom: 6px;
}

.top-banner-subtitle {
    font-size: 15px;
    opacity: 0.92;
}

.section-card {
    background: white;
    border-radius: 18px;
    padding: 18px;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.08);
    border: 1px solid #e5e7eb;
    margin-bottom: 18px;
}

.section-title {
    font-size: 24px;
    font-weight: 700;
    color: #1f2937;
    margin-bottom: 10px;
}

.metric-card {
    background: white;
    border-radius: 18px;
    padding: 20px 16px;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.08);
    border: 1px solid #e5e7eb;
    text-align: center;
    margin-bottom: 12px;
}

.metric-label {
    font-size: 14px;
    color: #6b7280;
    margin-bottom: 8px;
}

.metric-value {
    font-size: 30px;
    font-weight: 800;
    color: #111827;
}

.small-badge {
    display: inline-block;
    padding: 7px 12px;
    border-radius: 999px;
    background-color: #dbeafe;
    color: #1d4ed8;
    font-size: 13px;
    font-weight: 700;
    margin: 4px 0 14px 0;
}

div[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid #e5e7eb;
}

div[data-testid="stSidebar"] {
    background: #f8fafc;
}

.stSelectbox > div > div {
    border-radius: 10px;
}

hr {
    margin-top: 10px;
    margin-bottom: 18px;
}
</style>
""", unsafe_allow_html=True)

# Rafraîchissement automatique toutes les 7 secondes
st_autorefresh(interval=7000, key="traffic_refresh")

# Connexion PostgreSQL
db_url = (
    f"postgresql+psycopg2://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
    f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
)
engine = create_engine(db_url)

# Coordonnées simplifiées des routes
ROUTE_COORDS = {
    "Medina": [
        [31.613771523401823, -7.997070767286715],
        [31.613926142581008, -7.9968165789527745],
        [31.61417353273434, -7.996471609070511],
        [31.614420922229428, -7.996108482878128],
        [31.614699234625064, -7.995763512995865],
        [31.614869314013404, -7.995436699422953],
        [31.61473015817353, -7.9950554169220425],
        [31.614560078531625, -7.994728603349131],
        [31.61426630387143, -7.9943473208474245],
        [31.614142609000936, -7.994056819893956],
        [31.61384883302385, -7.9936573810828975],
        [31.61361690396579, -7.993330567509986],
        [31.61372513759791, -7.992876659770047],
        [31.61423538016959, -7.992640627745459]
    ],

    "Massira": [
        [31.627855936470894, -8.065057931551365],
        [31.627855936470894, -8.064333376601667],
        [31.627855936470894, -8.06366455664974],
        [31.627855936470894, -8.063023604194171],
        [31.627761022836353, -8.062103976759829],
        [31.627784751253785, -8.06146302430426],
        [31.627832208071595, -8.060487661873367],
        [31.627832208071595, -8.059763106924919],
        [31.627808479665717, -8.0590942869718],
        [31.627832208071595, -8.05881561199169],
        [31.62747628135071, -8.058481202015088],
        [31.62773729441234, -8.057868117058433],
        [31.62773729441234, -8.05725503210175],
        [31.627689837546654, -8.056279669670857],
        [31.627713565982262, -8.055555114721216],
        [31.627713565982262, -8.054969897263419]
    ],

    "Gueliz": [
        [31.631108410581618, -8.01272200314233],
        [31.63130820386442, -8.012154925046872],
        [31.631458048544914, -8.011490074867453],
        [31.631607892983254, -8.011020768857605],
        [31.631774386521855, -8.010590571682286],
        [31.631890931820976, -8.009964830336457],
        [31.631957529069084, -8.009671514080281],
        [31.632040775562757, -8.009104435984824],
        [31.632040775562757, -8.008537357890276],
        [31.63209072342302, -8.00812671513168],
        [31.632207268325786, -8.007852953293195],
        [31.63249030533892, -8.0076183002883],
        [31.632706744827573, -8.006914341274438],
        [31.63277334149157, -8.006523252932652],
        [31.632556902158626, -8.008009388630086],
        [31.632390410021458, -8.008361368136576],
        [31.6322738653474, -8.00902621831679],
        [31.632074074138757, -8.009612850829086]
    ]
}

def state_color(state):
    if state == "Fluide":
        return "green"
    elif state == "Moyen":
        return "orange"
    elif state == "Dense":
        return "red"
    else:
        return "darkred"

@st.cache_data(ttl=5)
def load_realtime_data():
    query = "SELECT * FROM traffic_realtime ORDER BY route"
    return pd.read_sql(query, engine)

@st.cache_data(ttl=5)
def load_history_data():
    query = """
        SELECT * FROM traffic_history
        ORDER BY timestamp DESC
        LIMIT 100
    """
    return pd.read_sql(query, engine)

# ----------------------------
# CONTENU IDENTIQUE, DESIGN AMÉLIORÉ
# ----------------------------
st.markdown("""
<div class="top-banner">
    <div class="top-banner-title">🚦 Smart Traffic Marrakech</div>
    <div class="top-banner-subtitle">
        Plateforme intelligente de surveillance du trafic urbain en temps réel
    </div>
</div>
""", unsafe_allow_html=True)

# Chargement des données
df = load_realtime_data()
history_df = load_history_data()

if df.empty:
    st.warning("Aucune donnée disponible dans PostgreSQL pour le moment.")
    st.stop()

# Colonnes numériques
numeric_cols = [
    "car_count", "bike_count", "bus_count",
    "truck_count", "vehicle_count", "avg_speed"
]

for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

# KPIs
total_vehicles = int(df["vehicle_count"].sum())
avg_speed = round(df["avg_speed"].mean(), 1)
most_loaded = df.loc[df["vehicle_count"].idxmax(), "route"]

st.markdown('<div class="section-title">📊 Indicateurs temps réel</div>', unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Total véhicules</div>
        <div class="metric-value">{total_vehicles}</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Vitesse moyenne</div>
        <div class="metric-value">{avg_speed} km/h</div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Route la plus chargée</div>
        <div class="metric-value">{most_loaded}</div>
    </div>
    """, unsafe_allow_html=True)

# Carte
st.markdown('<div class="section-card"><div class="section-title">🗺️ Carte du trafic</div>', unsafe_allow_html=True)

m = folium.Map(location=[31.625, -8.01], zoom_start=13, tiles="CartoDB positron")

for _, row in df.iterrows():
    route = row["route"]
    state = row["traffic_state"]
    color = state_color(state)

    if route in ROUTE_COORDS:
        coords = ROUTE_COORDS[route]

        popup_text = (
            f"<b>Route :</b> {route}<br>"
            f"<b>État :</b> {state}<br>"
            f"<b>Vitesse :</b> {row['avg_speed']} km/h<br>"
            f"<b>Véhicules :</b> {row['vehicle_count']}<br>"
            f"<b>Mise à jour :</b> {row['timestamp']}"
        )

        folium.PolyLine(
            coords,
            color=color,
            weight=12,
            opacity=0.9,
            popup=popup_text,
            tooltip=f"{route} - {state}"
        ).add_to(m)

        mid = coords[len(coords)//2]
        folium.Marker(
            location=mid,
            icon=folium.DivIcon(
                html=f"""
                <div style="
                    font-size: 12px;
                    font-weight: bold;
                    color: black;
                    background-color: white;
                    padding: 2px 6px;
                    border-radius: 6px;
                    border: 1px solid gray;
                    white-space: nowrap;
                ">
                    {route}
                </div>
                """
            )
        ).add_to(m)

st_folium(m, width=1100, height=520)
st.markdown("</div>", unsafe_allow_html=True)

# Tableau temps réel
st.markdown('<div class="section-card"><div class="section-title">📋 Données actuelles</div>', unsafe_allow_html=True)
st.dataframe(df, use_container_width=True)
st.markdown("</div>", unsafe_allow_html=True)

# Historique simple
if not history_df.empty:
    st.markdown('<div class="section-card"><div class="section-title">📈 Historique récent</div>', unsafe_allow_html=True)

    history_df["timestamp"] = pd.to_datetime(history_df["timestamp"], errors="coerce")
    history_df = history_df.sort_values("timestamp")

    route_selected = st.selectbox(
        "Choisir une route pour l'historique",
        history_df["route"].dropna().unique()
    )

    route_history = history_df[history_df["route"] == route_selected].copy()

    if not route_history.empty:
        h1, h2 = st.columns(2)

        with h1:
            st.write(f"Évolution de la vitesse - {route_selected}")
            st.line_chart(route_history.set_index("timestamp")["avg_speed"])

        with h2:
            st.write(f"Évolution du volume de véhicules - {route_selected}")
            st.line_chart(route_history.set_index("timestamp")["vehicle_count"])

    st.markdown("</div>", unsafe_allow_html=True)