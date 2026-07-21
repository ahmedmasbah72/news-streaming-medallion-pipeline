import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px

# Configuration de la page
st.set_page_config(page_title="Gold Phase Dashboard", page_icon="📊", layout="wide")

# Custom CSS for modern design
st.markdown("""
    <style>
    /* Global background and text color */
    .stApp {
        background-color: #0E1117;
        color: #E0E0E0;
        font-family: 'Inter', sans-serif;
    }
    
    h1, h2, h3 {
        color: #FFFFFF !important;
        font-weight: 600;
    }

    /* Style for metrics / custom containers if needed */
    div[data-testid="stMetricValue"] {
        color: #00E5FF;
    }
    
    /* Smooth transitions and hover effects */
    .stPlotlyChart {
        transition: transform 0.3s ease-in-out;
    }
    .stPlotlyChart:hover {
        transform: scale(1.02);
    }
    
    /* Divider style */
    hr {
        border-color: #2b2f3a;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("📊 Dashboard Phase Gold")
st.markdown("Bienvenue sur le tableau de bord interactif. Visualisation des données agrégées issues de la phase Gold.")

# Connexion à MySQL
@st.cache_resource
def init_connection():
    return mysql.connector.connect(
        host="127.0.0.1",
        port=3307,
        user="root",
        password="root",
        database="news_db"
    )

try:
    conn = init_connection()
except Exception as e:
    st.error(f"Erreur de connexion à la base de données: {e}")
    st.info("Assurez-vous que le conteneur MySQL est en cours d'exécution et accessible sur le port 3307.")
    st.stop()

@st.cache_data(ttl=60) # Rafraîchissement toutes les minutes
def load_data(query):
    return pd.read_sql(query, conn)

# Chargement des données
try:
    df_jour = load_data("SELECT date_jour, nb_articles FROM gold_articles_par_jour ORDER BY date_jour")
    df_source = load_data("SELECT source, nb_articles FROM gold_articles_par_source ORDER BY nb_articles DESC LIMIT 15")
    df_keywords = load_data("SELECT keyword, SUM(frequency) as total_freq FROM gold_top_keywords GROUP BY keyword ORDER BY total_freq DESC LIMIT 20")
except Exception as e:
    st.error(f"Erreur lors de la récupération des données: {e}")
    st.stop()

# Layout
st.markdown("---")

col1, col2 = st.columns(2)

with col1:
    st.subheader("📈 Tendances d'actualité")
    st.markdown("Évolution du nombre d'articles par jour.")
    if not df_jour.empty:
        # Line chart with smooth spline
        fig_jour = px.line(df_jour, x='date_jour', y='nb_articles', markers=True, 
                           line_shape='spline',
                           color_discrete_sequence=['#00E5FF'])
        
        fig_jour.update_layout(
            plot_bgcolor='rgba(0,0,0,0)', 
            paper_bgcolor='rgba(0,0,0,0)', 
            font_color="#E0E0E0",
            xaxis_title="Date",
            yaxis_title="Nombre d'articles",
            hovermode="x unified"
        )
        st.plotly_chart(fig_jour, use_container_width=True)
    else:
        st.info("Aucune donnée disponible pour les tendances par jour.")

with col2:
    st.subheader("📰 Nombre d'articles par source")
    st.markdown("Top 15 des sources d'actualités les plus actives.")
    if not df_source.empty:
        # Horizontal bar chart
        fig_source = px.bar(df_source, x='nb_articles', y='source', orientation='h',
                            color='nb_articles', color_continuous_scale='Tealgrn')
        
        fig_source.update_layout(
            yaxis={'categoryorder':'total ascending'}, 
            plot_bgcolor='rgba(0,0,0,0)', 
            paper_bgcolor='rgba(0,0,0,0)', 
            font_color="#E0E0E0",
            xaxis_title="Nombre d'articles",
            yaxis_title=""
        )
        st.plotly_chart(fig_source, use_container_width=True)
    else:
        st.info("Aucune donnée disponible pour les sources.")

st.markdown("---")

st.subheader("🔑 Mots-clés les plus fréquents")
st.markdown("Top 20 des mots-clés les plus utilisés dans l'ensemble des articles.")
if not df_keywords.empty:
    # Vertical bar chart for keywords
    fig_kw = px.bar(df_keywords, x='keyword', y='total_freq', 
                    color='total_freq', color_continuous_scale='Magma')
    
    fig_kw.update_layout(
        xaxis_title="Mots-clés", 
        yaxis_title="Fréquence", 
        plot_bgcolor='rgba(0,0,0,0)', 
        paper_bgcolor='rgba(0,0,0,0)', 
        font_color="#E0E0E0",
        hovermode="x unified"
    )
    st.plotly_chart(fig_kw, use_container_width=True)
else:
    st.info("Aucune donnée disponible pour les mots-clés.")

# Footer
st.markdown("---")
st.markdown("<div style='text-align: center; color: #888888; font-size: 0.9em;'>Dashboard propulsé par Streamlit et Plotly.</div>", unsafe_allow_html=True)
