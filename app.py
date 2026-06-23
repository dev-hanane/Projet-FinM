"""
Application principale de suivi des objectifs personnels - Progressia
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, date, timedelta
import calendar
import os
from pathlib import Path
import base64
import io
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as ReportLabImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle

from core.auth import register_user, login_user, logout_user, get_current_user, login_required, admin_required
from core.storage import Database
from core.models import Goal, GoalStatus, Priority, Milestone, ProgressEntry
from core.analytics import Analytics
from ui.dashboard import show_dashboard, show_goal_details
from export.pdf_report import PDFReportGenerator
from streamlit_extras.let_it_rain import rain 


# Initialisation de la base de données
db = Database()

# Initialisation de la session utilisateur
if 'user' not in st.session_state:
    st.session_state.user = None
if 'show_login' not in st.session_state:
    st.session_state.show_login = False
if 'show_signup' not in st.session_state:
    st.session_state.show_signup = False


# ========== CONFIGURATION GLOBALE ==========
st.set_page_config(
    page_title="Progressia - Suivi des Objectifs",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)


def logout():
    """Gère la déconnexion de l'utilisateur"""
    logout_user()
    st.session_state.authenticated = False
    st.session_state.user = None
    st.session_state.show_login = False
    st.session_state.show_signup = False
    st.rerun()

def main():
    # Vérification de l'état de connexion
    user = get_current_user()
    
    # Configuration de la page avec thème sombre
    st.set_page_config(
        page_title="Progressia - Suivi des Objectifs",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Configuration du thème sombre
    st.markdown("""
    <style>
        /* Thème sombre pour l'application */
        .main {
            background-color: #0E1117;
            color: #FAFAFA;
        }
        .stApp {
            background-color: #0E1117;
            color: #FAFAFA;
        }
        .st-bw, .st-bv, .st-bu, .st-bt, .st-bs, .st-br, .st-bq, .st-bp, .st-bo, .st-bn, .st-bm, .st-bl, .st-bk, .st-bj, .st-bi, .st-bh, .st-bg, .st-bf, .st-be, .st-bd, .st-bc, .st-bb, .st-ba, .st-az, .st-ay, .st-ax, .st-aw, .st-av, .st-au, .st-at, .st-as, .st-ar, .st-aq, .st-ap, .st-ao, .st-an, .st-am, .st-al, .st-ak, .st-aj, .st-ai, .st-ah, .st-ag, .st-af, .st-ae, .st-ad, .st-ac, .st-ab, .st-aa, .st-Z, .st-Y, .st-X, .st-W, .st-V, .st-U, .st-T, .st-S, .st-R, .st-Q, .st-P, .st-O, .st-N, .st-M, .st-L, .st-K, .st-J, .st-I, .st-H, .st-G, .st-F, .st-E, .st-D, .st-C, .st-B, .st-A, .st-5, .st-4, .st-3, .st-2, .st-1, .st-0, .st-9, .st-8, .st-7, .st-6, .st-5, .st-4, .st-3, .st-2, .st-1, .st-0 {
            color: #FAFAFA !important;
        }
        /* Style des cartes */
        .st-bd, .st-bc, .st-bb, .st-ba, .st-az, .st-ay, .st-ax, .st-aw, .st-av, .st-au, .st-at, .st-as, .st-ar, .st-aq, .st-ap, .st-ao, .st-an, .st-am, .st-al, .st-ak, .st-aj, .st-ai, .st-ah, .st-ag, .st-af, .st-ae, .st-ad, .st-ac, .st-ab, .st-aa, .st-Z, .st-Y, .st-X, .st-W, .st-V, .st-U, .st-T, .st-S, .st-R, .st-Q, .st-P, .st-O, .st-N, .st-M, .st-L, .st-K, .st-J, .st-I, .st-H, .st-G, .st-F, .st-E, .st-D, .st-C, .st-B, .st-A, .st-9, .st-8, .st-7, .st-6, .st-5, .st-4, .st-3, .st-2, .st-1, .st-0 {
            background-color: #1E293B !important;
            border-radius: 10px;
            padding: 15px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        /* Style des titres */
        h1, h2, h3, h4, h5, h6 {
            color: #FAFAFA !important;
        }
        /* Style du texte */
        p, div, span {
            color: #E2E8F0 !important;
        }
        /* Style des inputs */
        .stTextInput>div>div>input, .stTextArea>div>div>textarea, .stSelectbox>div>div>select {
            background-color: #1E293B !important;
            color: #FAFAFA !important;
            border: 1px solid #334155 !important;
        }
        /* Style des boutons */
        .stButton>button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%) !important;
            color: white !important;
            border: none !important;
            border-radius: 8px !important;
            padding: 0.5rem 1rem !important;
            font-weight: 500 !important;
            transition: all 0.3s ease !important;
        }
        .stButton>button:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2) !important;
        }
        /* Style de la sidebar */
        [data-testid="stSidebar"] {
            background-color: #0F172A !important;
            width: 400px !important;
        }
        /* Style des onglets */
        .stTabs [data-baseweb="tab-list"] {
            background-color: #0F172A !important;
        }
        .stTabs [data-baseweb="tab"] {
            color: #94A3B8 !important;
        }
        .stTabs [aria-selected="true"] {
            color: #FAFAFA !important;
            border-bottom: 2px solid #667eea !important;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Affichage de la barre de navigation
    show_navigation()

def image_base64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

logo_path = "images/logo.png"  # ton logo PROGRESSIA

if os.path.exists(logo_path):
    # Vérifier si l'utilisateur est connecté
    logo_style = "opacity: 0;" if st.session_state.get('authenticated') else ""
    
    st.markdown(
        f"""
        <div class="logo-fixed-center" style="{logo_style}">
            <img src="data:image/png;base64,{image_base64(logo_path)}">
        </div>
        """,
        unsafe_allow_html=True
    )


# ========== CSS PERSONNALISÉ AVEC DESIGN MODERNE ==========
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #f5f7fa 0%, #e8ecf1 100%);
        font-family: 'Inter', sans-serif;
    }
    
    /* Réduire les espacements en haut */
    .main .block-container {
        padding-top: 0.5rem !important;
        padding-bottom: 1rem !important;
    }
    
    [data-testid="stSidebar"] [data-testid="stImage"] {
        margin: 0.5rem 0 !important;
        padding: 0.25rem !important;
    }
    
    /* Sidebar avec design moderne */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ffffff 0%, #f8f9fa 100%);
        border-right: 2px solid transparent;
        background-image: linear-gradient(white, white), 
                          linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        background-origin: border-box;
        background-clip: padding-box, border-box;
    }
    
    [data-testid="stSidebar"] [data-testid="stImage"] {
        margin: -6rem 0 -4rem 0 !important;
        padding: 0 !important;
        border-radius: 0 !important;
        background: transparent !important;
    }
    
    [data-testid="stSidebar"] [data-testid="stImage"] img {
        border-radius: 0 !important;
        background: transparent !important;
    }
    
    /* Cartes de statistiques avec style identique à la carte du logo */
    .stat-card {
        background: linear-gradient(135deg, rgba(102, 200, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 50%, rgba(240, 147, 251, 0.1) 100%) !important;
        border-radius: 20px !important;
        padding: 1.5rem !important;
        position: relative !important;
        overflow: hidden !important;
        border: 2px solid transparent !important;
        background-origin: border-box !important;
        background-clip: padding-box, border-box !important;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.15),
                    0 0 20px rgba(118, 75, 162, 0.1) !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        margin-top: -2.5rem !important;
    }
    
    .stat-card:hover {
        transform: translateY(-8px) scale(1.02) !important;
        box-shadow: 0 20px 50px rgba(102, 126, 234, 0.3),
                    0 0 40px rgba(118, 75, 162, 0.25),
                    0 0 60px rgba(240, 147, 251, 0.2) !important;
    }
    
    .stat-card-icon {
        width: 50px;
        height: 50px;
        margin-bottom: 1rem;
    }
    
    .stat-card-icon svg {
        filter: drop-shadow(0 4px 8px rgba(102, 126, 234, 0.3));
    }
    
    .stat-card-title {
        color: #2d3748 !important;
        font-size: 1rem !important;
        font-weight: 600 !important;
        font-family: 'Space Grotesk', sans-serif !important;
        margin-bottom: 0.75rem !important;
    }
    
    .stat-card-value {
        font-size: 2.5rem !important;
        font-weight: 800 !important;
        font-family: 'Space Grotesk', sans-serif !important;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        background-clip: text !important;
        line-height: 1.2 !important;
    }
    
    .stat-card-label {
        color: #4a5568 !important;
        font-size: 0.85rem !important;
        font-weight: 400 !important;
        margin-top: 0.5rem !important;
    }
    
    /* Navigation avec animations et dégradés */
    [data-testid="stSidebar"] [data-testid="stRadio"] > div {
        background: transparent;
        padding: 0;
    }
    
    [data-testid="stSidebar"] [data-testid="stRadio"] > div > label {
        padding: 0.5rem 1.5rem 0.5rem 0.5rem !important;
        margin: 0.7rem 0 !important;
        border-radius: 15px !important;
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 50%, rgba(240, 147, 251, 0.05) 100%) !important;
        color: #2d3748 !important;
        font-weight: 600 !important;
        font-family: 'Space Grotesk', sans-serif !important;
        font-size: 0.6rem !important;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1) !important;
        cursor: pointer !important;
        border: 2px solid transparent !important;
        position: relative !important;
        overflow: hidden !important;
        width: 120% !important;
        white-space: nowrap !important;
        display: flex !important;
        align-items: center !important;
        vertical-align: middle !important;
    }
    
    [data-testid="stSidebar"] [data-testid="stRadio"] > div > label::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.4), transparent);
        transition: left 0.5s;
    }
    
    [data-testid="stSidebar"] [data-testid="stRadio"] > div > label:hover::before {
        left: 100%;
    }
    
    [data-testid="stSidebar"] [data-testid="stRadio"] > div > label:hover {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.15) 50%, rgba(240, 147, 251, 0.15) 100%) !important;
        transform: translateX(10px) scale(1.02) !important;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3), 
                    0 0 20px rgba(118, 75, 162, 0.2) !important;
        border: 2px solid transparent !important;
        background-image: linear-gradient(white, white), 
                          linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%) !important;
        background-origin: border-box !important;
        background-clip: padding-box, border-box !important;
    }
    
    [data-testid="stSidebar"] [data-testid="stRadio"] > div > label > div:first-child {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%) !important;
        box-shadow: 0 0 15px rgba(102, 126, 234, 0.5) !important;
    }
    
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #2d3748;
        font-weight: 700;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.1rem;
        letter-spacing: 0.5px;
        margin-bottom: 1rem;
    }
    
    /* Boutons avec dégradés colorés */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.75rem 2rem !important;
        font-weight: 600 !important;
        font-family: 'Space Grotesk', sans-serif !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4), 
                    0 0 20px rgba(118, 75, 162, 0.2) !important;
        position: relative !important;
        overflow: hidden !important;
    }
    
    .stButton > button::before {
        content: '';
        position: absolute;
        top: 50%;
        left: 50%;
        width: 0;
        height: 0;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.3);
        transform: translate(-50%, -50%);
        transition: width 0.6s, height 0.6s;
    }
    
    .stButton > button:hover::before {
        width: 300px;
        height: 300px;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px) scale(1.05) !important;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.6), 
                    0 0 30px rgba(118, 75, 162, 0.4) !important;
    }
    
    .stButton > button:active {
        transform: translateY(-1px) scale(1.02) !important;
    }
    
    /* Métriques avec style moderne */
    [data-testid="stMetricValue"] {
        color: #2d3748;
        font-weight: 800;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 2rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    [data-testid="stMetricLabel"] {
        color: #4a5568;
        font-weight: 600;
        font-family: 'Inter', sans-serif;
    }
    
    /* Cartes avec bordures en dégradé */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 20px;
        border: 2px solid transparent;
        background-image: linear-gradient(white, white), 
                          linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        background-origin: border-box;
        background-clip: padding-box, border-box;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.15),
                    0 0 20px rgba(118, 75, 162, 0.1);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(102, 126, 234, 0.25),
                    0 0 30px rgba(118, 75, 162, 0.15);
    }
    
    /* Inputs avec style moderne */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stDateInput > div > div > input,
    .stSelectbox > div > div > select,
    .stTextArea > div > div > textarea {
        border: 2px solid #e2e8f0 !important;
        border-radius: 12px !important;
        padding: 0.75rem 1rem !important;
        transition: all 0.3s ease !important;
        font-family: 'Inter', sans-serif !important;
        background: white !important;
    }
    
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus,
    .stDateInput > div > div > input:focus,
    .stSelectbox > div > div > select:focus,
    .stTextArea > div > div > textarea:focus {
        border: 2px solid transparent !important;
        background-image: linear-gradient(white, white), 
                          linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%) !important;
        background-origin: border-box !important;
        background-clip: padding-box, border-box !important;
        box-shadow: 0 0 20px rgba(102, 126, 234, 0.2) !important;
        outline: none !important;
    }
    
    /* Expander avec style moderne */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 50%, rgba(240, 147, 251, 0.05) 100%) !important;
        border-radius: 15px !important;
        padding: 1rem !important;
        border: 2px solid transparent !important;
        background-image: linear-gradient(white, white), 
                          linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%) !important;
        background-origin: border-box !important;
        background-clip: padding-box, border-box !important;
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }
    
    .streamlit-expanderHeader:hover {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 50%, rgba(240, 147, 251, 0.1) 100%) !important;
        box-shadow: 0 5px 15px rgba(102, 126, 234, 0.2) !important;
    }
    
    /* Titres avec dégradés */
    h1, h2, h3 {
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 700 !important;
    }
    
    h3 {
        margin-top: -6rem !important;
        margin-bottom: -1rem !important;
    }
    
    h1 {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    /* Progress bar avec dégradé */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 50%, #f093fb 100%) !important;
        box-shadow: 0 0 10px rgba(102, 126, 234, 0.5) !important;
    }
    
    /* Scrollbar personnalisée */
    ::-webkit-scrollbar {
        width: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f5f9;
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #764ba2 0%, #f093fb 50%, #667eea 100%);
    }
    
    /* Animations */
    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .fade-in {
        animation: fadeIn 0.6s ease-out;
    }
    
    @keyframes shimmer {
        0% {
            background-position: -1000px 0;
        }
        100% {
            background-position: 1000px 0;
        }
    }
    
    /* Divider avec dégradé */
    hr {
        border: none;
        height: 2px;
        background: linear-gradient(90deg, transparent, #667eea, #764ba2, #f093fb, transparent);
        margin: 2rem 0;
    }
    
    /* Page d'accueil avec fond sombre et dégradés */
    .landing-page {
        min-height: 100vh;
        background: radial-gradient(ellipse at center, #0a0a0f 0%, #1a1a2e 50%, #16213e 100%);
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        overflow: hidden;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: flex-start;
        padding: 2rem;
        padding-top: 3rem;
    }
    
    .landing-page::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: 
            radial-gradient(circle at 20% 30%, rgba(102, 126, 234, 0.4) 0%, transparent 60%),
            radial-gradient(circle at 80% 70%, rgba(118, 75, 162, 0.4) 0%, transparent 60%),
            radial-gradient(circle at 50% 50%, rgba(240, 147, 251, 0.3) 0%, transparent 70%);
        animation: backgroundPulse 8s ease-in-out infinite;
        z-index: 0;
    }
    
    /* Particules lumineuses animées */
    .landing-page::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background-image: 
            radial-gradient(2px 2px at 20% 30%, rgba(102, 126, 234, 0.8), transparent),
            radial-gradient(2px 2px at 60% 70%, rgba(118, 75, 162, 0.8), transparent),
            radial-gradient(1px 1px at 50% 50%, rgba(240, 147, 251, 0.6), transparent),
            radial-gradient(1px 1px at 80% 10%, rgba(102, 126, 234, 0.6), transparent),
            radial-gradient(2px 2px at 90% 50%, rgba(118, 75, 162, 0.7), transparent),
            radial-gradient(1px 1px at 30% 80%, rgba(240, 147, 251, 0.5), transparent);
        background-size: 200% 200%;
        animation: particleMove 20s linear infinite;
        z-index: 0;
    }
    
    @keyframes backgroundPulse {
        0%, 100% {
            opacity: 1;
        }
        50% {
            opacity: 0.7;
        }
    }
    
    @keyframes particleMove {
        0% {
            background-position: 0% 0%;
        }
        100% {
            background-position: 100% 100%;
        }
    }
    
    .landing-card {
        background: rgba(20, 20, 30, 0.9);
        backdrop-filter: blur(30px);
        border-radius: 30px;
        padding: 4rem 3rem;
        border: 2px solid transparent;
        background-image: linear-gradient(rgba(20, 20, 30, 0.9), rgba(20, 20, 30, 0.9)), 
                          linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        background-origin: border-box;
        background-clip: padding-box, border-box;
        box-shadow: 0 25px 70px rgba(0, 0, 0, 0.6),
                    0 0 50px rgba(102, 126, 234, 0.4),
                    0 0 70px rgba(118, 75, 162, 0.3),
                    inset 0 0 30px rgba(102, 126, 234, 0.1);
        position: relative;
        z-index: 1;
        max-width: 500px;
        width: 100%;
        text-align: center;
        animation: cardFloat 6s ease-in-out infinite;
    }
    
    @keyframes cardFloat {
        0%, 100% {
            transform: translateY(0px);
        }
        50% {
            transform: translateY(-10px);
        }
    }
    
    .landing-logo {
        width: 150px;
        height: auto;
        margin: 0 auto 2rem;
        filter: drop-shadow(0 0 25px rgba(102, 126, 234, 0.6));
    }
    
    .landing-title {
        color: #ffffff;
        font-size: 2.5rem;
        font-weight: 800;
        font-family: 'Space Grotesk', sans-serif;
        margin-bottom: 1rem;
        text-shadow: 0 0 30px rgba(102, 126, 234, 0.6),
                     0 0 50px rgba(118, 75, 162, 0.4);
    }
    
    .landing-subtitle {
        color: rgba(255, 255, 255, 0.8);
        font-size: 1.1rem;
        font-weight: 400;
        margin-bottom: 3rem;
        font-family: 'Inter', sans-serif;
        line-height: 1.6;
    }
    
    .landing-button {
        width: 100%;
        padding: 1.2rem 2rem;
        margin: 0.75rem 0;
        border-radius: 15px;
        border: none;
        font-size: 1.1rem;
        font-weight: 700;
        font-family: 'Space Grotesk', sans-serif;
        cursor: pointer;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    
    .landing-button-primary {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        color: white;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.5),
                    0 0 30px rgba(118, 75, 162, 0.4);
    }
    
    .landing-button-secondary {
        background: rgba(255, 255, 255, 0.05);
        color: white;
        border: 2px solid transparent;
        background-image: linear-gradient(rgba(255, 255, 255, 0.05), rgba(255, 255, 255, 0.05)), 
                          linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        background-origin: border-box;
        background-clip: padding-box, border-box;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3),
                    0 0 20px rgba(118, 75, 162, 0.2);
    }
    
    .landing-button:hover {
        transform: translateY(-4px) scale(1.03);
        box-shadow: 0 15px 40px rgba(102, 126, 234, 0.7),
                    0 0 50px rgba(118, 75, 162, 0.6);
    }
    
    .landing-button:active {
        transform: translateY(-2px) scale(1.01);
    }
    
    /* Cacher la sidebar sur la page d'accueil */
    .landing-mode [data-testid="stSidebar"] {
        display: none !important;
    }
    
    .landing-mode .main {
        padding: 0 !important;
        background: transparent !important;
    }
    
    .landing-mode .main .block-container {
        padding: 0 !important;
        max-width: 100% !important;
    }
    
    /* Logo centré et en haut */
    .landing-mode [data-testid="stImage"] {
        margin: 0 auto !important;
        padding: 0 !important;
        display: block !important;
        text-align: center !important;
        margin-top: 2rem !important;
        margin-bottom: 0 !important;
    }
    
    .landing-mode [data-testid="stImage"] img {
        margin: 0 auto !important;
        padding: 0 !important;
        display: block !important;
    }
    
    
    .landing-mode header {
        display: none !important;
    }
    
    .landing-mode [data-testid="stHeader"] {
        display: none !important;
    }
    
    .landing-form-container {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 15px;
        padding: 2rem;
        margin-top: 2rem;
        border: 1px solid rgba(102, 126, 234, 0.3);
    }
    
    .landing-form-container h3 {
        color: #ffffff;
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 700;
        margin-bottom: 1.5rem;
    }
    
    /* Inputs pour la page d'accueil */
    .landing-mode .stTextInput > div > div > input,
    .landing-mode .stTextInput > div > div > input::placeholder {
        background: rgba(255, 255, 255, 0.1) !important;
        color: black !important;
        border: 1px solid rgba(102, 126, 234, 0.3) !important;
    }
    
    .landing-mode .stTextInput > div > div > input:focus {
        background: rgba(255, 255, 255, 0.15) !important;
        border: 1px solid rgba(102, 126, 234, 0.6) !important;
        box-shadow: 0 0 15px rgba(102, 126, 234, 0.4) !important;
    }
    
    .landing-mode label {
        color: rgba(255, 255, 255, 0.9) !important;
    }
    
    .landing-mode .stMarkdown h3 {
        color: #ffffff !important;
    }
    
    .landing-mode hr {
        border-color: rgba(102, 126, 234, 0.3) !important;
    }


    /* ===== LOGO EN HAUT A GAUCHE ===== */
    .logo-fixed-center {
        position: absolute;
        top: 20px;
        left: 50%;
        transform: translateX(-50%);
        z-index: 1000;
        pointer-events: none;
        margin-top: -1rem;
    }

    .logo-fixed-center img {
        width: 170px;
        height: auto;
        display: block;
        margin: auto;
    }

    /* ===== GRADIENT EXACT DU LOGO ===== */
    :root {
        --progressia-gradient: linear-gradient(
            135deg,
            #22D3EE,
            #8B5CF6,
            #EC4899
        );
    }

    </style>
""", unsafe_allow_html=True)

# ========== INITIALISATION DE LA SESSION ==========
if 'db' not in st.session_state:
    st.session_state.db = Database()

if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False

db = st.session_state.db

# ========== PAGE D'ACCUEIL ==========
if not st.session_state.authenticated:
    # Appliquer le style de la page d'accueil
    st.markdown("""
        <div class="landing-mode"></div>
    """, unsafe_allow_html=True)
    
    # Fond avec dégradés et particules
    st.markdown("""
        <div class="landing-page">
    """, unsafe_allow_html=True)
    
    
    # Texte de bienvenue sans carte - en haut
    st.markdown("""
        <div style="text-align: center; margin: 5rem 0 3rem 0;">
            <h1 class="landing-title">Bienvenue sur Progressia</h1>
            <p class="landing-subtitle">Suivez vos objectifs, mesurez vos progrès, réalisez vos rêves</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Style léger pour les formulaires
    st.markdown("""
    <style>
        /* Style des champs de formulaire */
        .stTextInput>div>div>input,
        .stTextInput>div>div>input:focus {
            border: 1px solid #4a90e2;
            border-radius: 8px;
            padding: 12px 15px;
            background-color: rgba(240, 245, 250, 0.8);
            color: black;
            transition: all 0.3s;
            font-size: 1rem;
        }
        
        /* Style des labels des champs */
        .stTextInput>label {
            color: #e2e8f0 !important;
            font-size: 0.95rem;
            margin-bottom: 0.25rem;
        }
        
        .stTextInput>div>div>input:focus {
            border-color: #667eea;
            box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2);
        }
        
        /* Style des boutons */
        .stButton>button {
            border-radius: 8px;
            font-weight: 500;
            transition: all 0.2s;
        }
        
        /* Bouton principal */
        .stButton>button:first-of-type {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        
        .stButton>button:first-of-type:hover {
            transform: translateY(-1px);
            box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
        }
        
        /* Bouton secondaire */
        .stButton>button:last-of-type {
            background: #f5f7fa;
            color: #4a4a4a;
        }
        
        .stButton>button:last-of-type:hover {
            background: #eef2f7;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Boutons Connexion et Inscription
    if not st.session_state.get('show_login', False) and not st.session_state.get('show_signup', False):
        col1, col2 = st.columns(2)
        
        with col1:
            login_clicked = st.button("Connexion", use_container_width=True, key="login_btn")
            if login_clicked:
                st.session_state.show_login = True
                st.session_state.show_signup = False
                st.rerun()
        
        with col2:
            signup_clicked = st.button("Inscription", use_container_width=True, key="signup_btn")
            if signup_clicked:
                st.session_state.show_signup = True
                st.session_state.show_login = False
                st.rerun()
    
    # Formulaire de connexion
    if st.session_state.get('show_login', False):
        st.markdown("""
        <div style='text-align: center; margin-bottom: 1.5rem;'>
            <h2 style='
                color: #ffffff;
                font-size: 2rem;
                font-weight: 700;
                margin-bottom: 0.5rem;
                text-shadow: 0 2px 4px rgba(0,0,0,0.2);
                letter-spacing: 0.5px;
                background: linear-gradient(135deg, #4f46e5 0%, #a855f7 50%, #ec4899 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-size: 200% auto;
                animation: gradient 3s ease infinite;
                display: inline-block;
                padding: 0 1rem;
            '>Connexion</h2>
            <p style='
                color: #cbd5e0;
                font-size: 1rem;
                margin-top: 0.5rem;
                letter-spacing: 0.3px;
                margin-bottom: 0.5rem;
            '>Entrez vos identifiants pour accéder à votre compte</p>
            <div style='
                animation: bounce 2s infinite;
                margin-top: 0.5rem;
            '>
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" style='margin: 0 auto; display: block;'>
                    <path d="M7 10L12 15L17 10" stroke="#818cf8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
            </div>
            <style>
                @keyframes bounce {
                    0%, 20%, 50%, 80%, 100% {transform: translateY(0);}
                    40% {transform: translateY(-5px);}
                    60% {transform: translateY(-3px);}
                }
                @keyframes gradient {
                    0% {background-position: 0% 50%;}
                    50% {background-position: 100% 50%;}
                    100% {background-position: 0% 50%;}
                }
            </style>
        </div>
        """, unsafe_allow_html=True)
        
        with st.form("login_form"):
            # Conteneur pour les champs du formulaire
            form_container = st.container()
            with form_container:
                st.markdown("""
                <style>
                    .form-container {
                        width: 60%;
                        margin: 0 auto;
                    }
                    @media (max-width: 768px) {
                        .form-container {
                            width: 90%;
                        }
                    }
                </style>
                """, unsafe_allow_html=True)
                
                identifier = st.text_input("Nom d'utilisateur ou email", placeholder="votre@email.com ou nom d'utilisateur", key="login_identifier")
                password = st.text_input("Mot de passe", type="password", placeholder="••••••••", key="login_password")
            
                # Style du bouton de connexion
                st.markdown("""
                <style>
                    div[data-testid="stFormSubmitButton"] > button {
                        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%) !important;
                        color: white !important;
                        border: none !important;
                        border-radius: 8px !important;
                        padding: 0.6rem 1.2rem !important;
                        font-weight: 600 !important;
                        text-transform: uppercase;
                        letter-spacing: 0.5px;
                        transition: all 0.3s ease !important;
                        margin: 1.5rem auto 0.5rem auto !important;
                        display: block !important;
                        width: 100% !important;
                        max-width: 300px !important;
                    }
                    div[data-testid="stFormSubmitButton"] > button:hover {
                        transform: translateY(-2px);
                        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.4) !important;
                    }
                </style>
                """, unsafe_allow_html=True)
                
                login_submitted = st.form_submit_button("Se connecter", use_container_width=True)
            
            if login_submitted:
                if not identifier or not password:
                    st.error("Veuillez remplir tous les champs")
                else:
                    success, message, user = login_user(identifier, password)
                    if success:
                        # Create a new session
                        session_token = db.create_session(user.id)
                        
                        # Update session state with user information
                        st.session_state.update({
                            'session_token': session_token,
                            'user': user.to_dict(),
                            'user_id': user.id,  # Make sure user_id is set
                            'authenticated': True
                        })
                        
                        # Force a rerun to update the UI
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)
        
        # Bouton pour aller vers l'inscription
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown("<p style='text-align: center; color: #cbd5e0; margin: 1.5rem 0 0.5rem 0;'>Pas encore de compte ?</p>", unsafe_allow_html=True)
            if st.button("Créer un compte", key="switch_to_signup", use_container_width=True):
                st.session_state.show_signup = True
                st.session_state.show_login = False
                st.rerun()
    
    # Formulaire d'inscription
    if st.session_state.get('show_signup', False):
        st.markdown("""
        <div style='text-align: center; margin-bottom: 1.5rem;'>
            <h2 style='
                color: #ffffff;
                font-size: 2rem;
                font-weight: 700;
                margin-bottom: 0.5rem;
                text-shadow: 0 2px 4px rgba(0,0,0,0.2);
                letter-spacing: 0.5px;
                background: linear-gradient(135deg, #4f46e5 0%, #a855f7 50%, #ec4899 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-size: 200% auto;
                animation: gradient 3s ease infinite;
                display: inline-block;
                padding: 0 1rem;
            '>Inscription</h2>
            <p style='
                color: #cbd5e0;
                font-size: 1rem;
                margin-top: 0.5rem;
                letter-spacing: 0.3px;
                margin-bottom: 0.5rem;
            '>Créez votre compte pour commencer votre voyage</p>
            <div style='
                animation: bounce 2s infinite;
                margin-top: 0.5rem;
            '>
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" style='margin: 0 auto; display: block;'>
                    <path d="M7 10L12 15L17 10" stroke="#818cf8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        with st.form("signup_form"):
            # Conteneur pour les champs du formulaire
            form_container = st.container()
            with form_container:
                st.markdown("""
                <style>
                    .form-container {
                        width: 60%;
                        margin: 0 auto;
                    }
                    @media (max-width: 768px) {
                        .form-container {
                            width: 90%;
                        }
                    }
                </style>
                """, unsafe_allow_html=True)
                
                username = st.text_input("Nom d'utilisateur", placeholder="Choisissez un nom d'utilisateur", key="signup_username")
                full_name = st.text_input("Nom complet", placeholder="Votre nom complet", key="signup_fullname")
                email = st.text_input("Email", placeholder="votre@email.com", key="signup_email")
                password = st.text_input("Mot de passe", type="password", placeholder="••••••••", key="signup_password")
                confirm_password = st.text_input("Confirmer le mot de passe", type="password", placeholder="••••••••", key="confirm_password")
            
                # Style du bouton d'inscription
                st.markdown("""
                <style>
                    div[data-testid="stFormSubmitButton"] > button {
                        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%) !important;
                        color: white !important;
                        border: none !important;
                        border-radius: 8px !important;
                        padding: 0.6rem 1.2rem !important;
                        font-weight: 600 !important;
                        text-transform: uppercase;
                        letter-spacing: 0.5px;
                        transition: all 0.3s ease !important;
                        margin: 1.5rem auto 0.5rem auto !important;
                        display: block !important;
                        width: 100% !important;
                        max-width: 300px !important;
                    }
                    div[data-testid="stFormSubmitButton"] > button:hover {
                        transform: translateY(-2px);
                        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.4) !important;
                    }
                </style>
                """, unsafe_allow_html=True)
                
                signup_submitted = st.form_submit_button("S'inscrire", use_container_width=True)
            
            if signup_submitted:
                if not all([username, full_name, email, password, confirm_password]):
                    st.error("Veuillez remplir tous les champs")
                elif password != confirm_password:
                    st.error("Les mots de passe ne correspondent pas")
                else:
                    success, message = register_user(username, email, password, full_name)
                    if success:
                        st.success(message)
                        st.session_state.show_signup = False
                        st.session_state.show_login = True
                        st.rerun()
                    else:
                        st.error(message)
        
        # Bouton pour revenir à la connexion
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown("<p style='text-align: center; color: #cbd5e0; margin: 1.5rem 0 0.5rem 0;'>Déjà un compte ?</p>", unsafe_allow_html=True)
            if st.button("Se connecter", key="switch_to_login", use_container_width=True):
                st.session_state.show_login = True
                st.session_state.show_signup = False
                st.rerun()
    
    st.markdown("""
        </div>
    """, unsafe_allow_html=True)
    
    st.stop()

# ========== APPLICATION PRINCIPALE (après authentification) ==========
# Sidebar visible seulement si authentifié
# ========== SIDEBAR - NAVIGATION AVEC LOGO ==========
# Logo en haut de la sidebar
logo_path = "images/logo.png"
if os.path.exists(logo_path):
    st.sidebar.markdown(
        f"""
        <div style="text-align: center; margin-top: -3rem;">
            <img src="data:image/png;base64,{image_base64(logo_path)}" style="width: 80px; height: auto;">
        </div>
        """,
        unsafe_allow_html=True
    )

# Navigation directement sous le logo

menu = st.sidebar.radio(
    "Choisissez une section",
    [
        "Dashboard",
        "Ajouter un Objectif",
        "Modifier un Objectif",
        "Suivre la Progression",
        "Exporter en PDF",
        "Liste des Objectifs"
    ],
    label_visibility="collapsed"
)

# Bouton de déconnexion
st.sidebar.markdown("---")
if st.sidebar.button("Déconnexion", use_container_width=True):
    st.session_state.authenticated = False
    st.session_state.show_login = False
    st.session_state.show_signup = False
    st.rerun()

# ========== PAGES ==========
if menu == "Dashboard":
    show_dashboard()

elif menu == "Ajouter un Objectif":
    st.markdown("## Ajouter un Nouvel Objectif")
    
    with st.form("add_goal_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            title = st.text_input("Titre de l'objectif *", placeholder="Ex: Perdre 10 kg")
            category = st.text_input("Catégorie *", placeholder="Ex: Santé, Carrière, Apprentissage...")
            description = st.text_area("Description", placeholder="Décrivez votre objectif en détail...")
        
        with col2:
            start_date = st.date_input("Date de début *", value=date.today())
            end_date = st.date_input("Date de fin *", min_value=date.today())
            
            col_a, col_b = st.columns(2)
            with col_a:
                target_value = st.number_input("Valeur cible *", min_value=0.0, step=0.1, format="%.2f")
                unit = st.text_input("Unité *", placeholder="kg, km, heures...")
            with col_b:
                current_value = st.number_input("Valeur actuelle", min_value=0.0, step=0.1, format="%.2f", value=0.0)
        
        priority = st.selectbox(
            "Priorité *",
            options=[p for p in Priority],
            format_func=lambda x: x.value.capitalize()
        )
        
        status = st.selectbox(
            "Statut *",
            options=[GoalStatus.NOT_STARTED, GoalStatus.IN_PROGRESS],
            format_func=lambda x: x.value.capitalize()
        )
        
        submitted = st.form_submit_button("Créer l'Objectif", use_container_width=True)
        
        if submitted:
            if not title or not category or not unit or target_value <= 0:
                st.error("⚠️ Veuillez remplir tous les champs obligatoires (*)")
            elif end_date <= start_date:
                st.error("⚠️ La date de fin doit être postérieure à la date de début")
            else:
                # Get the current user's ID from the session
                current_user_id = st.session_state.get('user_id')
                if not current_user_id:
                    st.error("Erreur d'authentification. Veuillez vous reconnecter.")
                    st.stop()
                    
                new_goal = Goal(
                    id=None,
                    title=title,
                    description=description,
                    category=category,
                    start_date=start_date,
                    end_date=end_date,
                    target_value=target_value,
                    current_value=current_value,
                    unit=unit,
                    user_id=current_user_id,
                    priority=priority,
                    status=status,
                    created_at=datetime.now(),
                    updated_at=datetime.now()
                )
                
                goal_id = db.add_goal(new_goal)
                st.success(f"✅ Objectif '{title}' créé avec succès! (ID: {goal_id})")
                
                # Animation de ballons
                rain(
                    emoji="🌺🌷🦋🦋",
                    font_size=40,
                    falling_speed=5,
                    animation_length="2s",
                )
                
                # Animation de papillons
                st.markdown("""
                <div id="butterflies">
                    <div class="butterfly">
                        <div class="body"></div>
                        <div class="wing left"></div>
                        <div class="wing right"></div>
                    </div>
                </div>
                <style>
                    @keyframes float {
                        0% { transform: translateY(0) rotate(0deg); }
                        50% { transform: translateY(-20px) rotate(5deg); }
                        100% { transform: translateY(0) rotate(0deg); }
                    }
                    
                    @keyframes float2 {
                        0% { transform: translateY(0) rotate(0deg); }
                        50% { transform: translateY(-30px) rotate(-5deg); }
                        100% { transform: translateY(0) rotate(0deg); }
                    }
                    
                    #butterflies {
                        position: fixed;
                        top: 0;
                        left: 0;
                        width: 100%;
                        height: 100%;
                        pointer-events: none;
                        z-index: 9999;
                    }
                    
                    .butterfly {
                        position: absolute;
                        animation: float 3s ease-in-out infinite;
                    }
                    
                    .butterfly:nth-child(2) {
                        left: 20%;
                        top: 30%;
                        transform: scale(0.8);
                        animation: float2 4s ease-in-out infinite;
                    }
                    
                    .butterfly:nth-child(3) {
                        left: 60%;
                        top: 20%;
                        transform: scale(0.6);
                        animation: float 3.5s ease-in-out infinite reverse;
                    }
                    
                    .butterfly .body {
                        width: 20px;
                        height: 40px;
                        background: linear-gradient(45deg, #ff6b6b, #ff8e8e);
                        border-radius: 50% 50% 50% 50% / 60% 60% 40% 40%;
                        position: relative;
                        z-index: 2;
                    }
                    
                    .wing {
                        position: absolute;
                        width: 40px;
                        height: 60px;
                        background: linear-gradient(135deg, #ff9a9e, #fad0c4);
                        border-radius: 50%;
                        top: -10px;
                        z-index: 1;
                    }
                    
                    .wing.left {
                        left: -30px;
                        transform-origin: right center;
                        animation: wingFlapLeft 2s ease-in-out infinite;
                    }
                    
                    .wing.right {
                        right: -30px;
                        transform-origin: left center;
                        animation: wingFlapRight 2s ease-in-out infinite;
                    }
                    
                    @keyframes wingFlapLeft {
                        0%, 100% { transform: rotate(-10deg); }
                        50% { transform: rotate(20deg); }
                    }
                    
                    @keyframes wingFlapRight {
                        0%, 100% { transform: rotate(10deg) scaleX(-1); }
                        50% { transform: rotate(-20deg) scaleX(-1); }
                    }
                </style>
                """, unsafe_allow_html=True)
                
                # Ajout d'un effet sonore (optionnel)
                st.markdown("""
                <audio autoplay>
                    <source src="https://assets.mixkit.co/sfx/preview/mixkit-positive-interface-beep-221.mp3" type="audio/mpeg">
                </audio>
                """, unsafe_allow_html=True)

elif menu == "Modifier un Objectif":
    st.markdown("## Modifier un Objectif")
    
    all_goals = db.get_all_goals()
    
    if not all_goals:
        st.info("Aucun objectif à modifier. Créez d'abord un objectif!")
    else:
        goal_options = {f"{g.title} (ID: {g.id})": g.id for g in all_goals}
        selected_goal_key = st.selectbox("Sélectionnez un objectif", list(goal_options.keys()))
        
        if selected_goal_key:
            goal_id = goal_options[selected_goal_key]
            goal = db.get_goal(goal_id)
            
            if goal:
                with st.form("edit_goal_form"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        title = st.text_input("Titre", value=goal.title)
                        category = st.text_input("Catégorie", value=goal.category)
                        description = st.text_area("Description", value=goal.description or "")
                    
                    with col2:
                        start_date = st.date_input("Date de début", value=goal.start_date)
                        end_date = st.date_input("Date de fin", value=goal.end_date)
                        
                        col_a, col_b = st.columns(2)
                        with col_a:
                            target_value = st.number_input("Valeur cible", min_value=0.0, step=0.1, format="%.2f", value=goal.target_value)
                            unit = st.text_input("Unité", value=goal.unit)
                        with col_b:
                            current_value = st.number_input("Valeur actuelle", min_value=0.0, step=0.1, format="%.2f", value=goal.current_value)
                    
                    priority = st.selectbox(
                        "Priorité",
                        options=[p for p in Priority],
                        index=list(Priority).index(goal.priority),
                        format_func=lambda x: x.value.capitalize()
                    )
                    
                    status = st.selectbox(
                        "Statut",
                        options=[s for s in GoalStatus],
                        index=list(GoalStatus).index(goal.status),
                        format_func=lambda x: x.value.capitalize()
                    )
                    
                    col_submit, col_delete = st.columns(2)
                    
                    with col_submit:
                        submitted = st.form_submit_button("Enregistrer les Modifications", use_container_width=True)
                    
                    with col_delete:
                        if st.form_submit_button("Supprimer l'Objectif", use_container_width=True):
                            db.delete_goal(goal_id)
                            st.success("✅ Objectif supprimé!")
                            st.rerun()
                    
                    if submitted:
                        if end_date <= start_date:
                            st.error("⚠️ La date de fin doit être postérieure à la date de début")
                        else:
                            goal.title = title
                            goal.description = description
                            goal.category = category
                            goal.start_date = start_date
                            goal.end_date = end_date
                            goal.target_value = target_value
                            goal.current_value = current_value
                            goal.unit = unit
                            goal.priority = priority
                            goal.status = status
                            goal.updated_at = datetime.now()
                            
                            db.update_goal(goal)
                            st.success("✅ Objectif mis à jour avec succès!")
                            rain(
                            emoji="🌺🌷🌷🌷🌷🌺",
                            font_size=40,
                            falling_speed=5,
                            animation_length="2s",
                            )


elif menu == "Suivre la Progression":
    st.markdown("## Suivre la Progression")
    
    all_goals = db.get_all_goals()
    
    if not all_goals:
        st.info("Aucun objectif. Créez d'abord un objectif!")
    else:
        goal_options = {f"{g.title} (ID: {g.id})": g.id for g in all_goals}
        selected_goal_key = st.selectbox("Sélectionnez un objectif", list(goal_options.keys()))
        
        if selected_goal_key:
            goal_id = goal_options[selected_goal_key]
            goal = db.get_goal(goal_id)
            
            if goal:
               
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Progression", f"{goal.progress:.1f}%")
                with col2:
                    st.metric("Valeur actuelle", f"{goal.current_value} {goal.unit}")
                with col3:
                    st.metric("Valeur cible", f"{goal.target_value} {goal.unit}")
                
                st.progress(goal.progress / 100)
                
                st.divider()
                
                
                entries = db.get_progress_entries(goal_id)
                
                if entries:
                    # Afficher le graphique
                    show_goal_details(goal_id)
                    
                    
                

elif menu == "Exporter en PDF":
    st.markdown("## Exporter un Rapport PDF")
    
    all_goals = db.get_all_goals()
    
    if not all_goals:
        st.info("Aucun objectif à exporter. Créez d'abord un objectif!")
    else:
        
        # Option pour sélectionner tous les objectifs
        select_all = st.checkbox("Sélectionner tous les objectifs")
        
        if select_all:
            selected_goal_ids = [g.id for g in all_goals]
        else:
            goal_options = {f"{g.title} (ID: {g.id})": g.id for g in all_goals}
            selected_goals = st.multiselect(
                "Choisissez les objectifs",
                list(goal_options.keys())
            )
            selected_goal_ids = [goal_options[key] for key in selected_goals]
        
        if selected_goal_ids:
            if st.button("Générer le Rapport PDF", use_container_width=True):
                try:
                    generator = PDFReportGenerator()
                    pdf_buffer = generator.generate_report(selected_goal_ids)
                    
                    st.success("✅ Rapport généré avec succès!")
                    
                    # Télécharger le PDF
                    st.download_button(
                        label="Télécharger le PDF",
                        data=pdf_buffer.getvalue(),
                        file_name=f"rapport_progressia_{date.today().strftime('%Y%m%d')}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                except Exception as e:
                    st.error(f"❌ Erreur lors de la génération du rapport: {str(e)}")
        else:
            st.warning("⚠️ Veuillez sélectionner au moins un objectif")

elif menu == "Liste des Objectifs":
    st.markdown("## Liste des Objectifs")
    
    all_goals = db.get_all_goals()
    
    if not all_goals:
        st.info("Aucun objectif. Créez votre premier objectif!")
    else:
        # Filtres
        col1, col2 = st.columns(2)
        
        with col1:
            categories = ["Toutes"] + db.get_categories()
            filter_category = st.selectbox("Filtrer par catégorie", categories)
        
        with col2:
            status_options = ["Tous"] + [s.value for s in GoalStatus]
            filter_status = st.selectbox("Filtrer par statut", status_options)
        
        # Appliquer les filtres
        filtered_goals = all_goals
        if filter_category != "Toutes":
            filtered_goals = [g for g in filtered_goals if g.category == filter_category]
        if filter_status != "Tous":
            status_enum = GoalStatus(filter_status)
            filtered_goals = [g for g in filtered_goals if g.status == status_enum]
        
        # Afficher les objectifs
        for goal in filtered_goals:
            with st.expander(
                f"{goal.title} - {goal.progress:.1f}% | {goal.status.value}",
                expanded=False
            ):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.write(f"**Description:** {goal.description or 'Aucune description'}")
                    st.write(f"**Catégorie:** {goal.category}")
                    st.write(f"**Priorité:** {goal.priority.value}")
                    st.write(f"**Période:** {goal.start_date} → {goal.end_date}")
                    st.write(f"**Progression:** {goal.current_value} / {goal.target_value} {goal.unit}")
                
                with col2:
                    st.progress(goal.progress / 100)
                    st.metric("Jours restants", goal.days_remaining)
                    st.metric("Jours écoulés", goal.days_elapsed)
                    
                    

                        
