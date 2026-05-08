import streamlit as st
import sqlite3
import os
from datetime import datetime

# ═══════════════════════════════════════════
# CONFIG PAGE
# ═══════════════════════════════════════════
st.set_page_config(
    page_title="NEXUS — Système RAMA",
    page_icon="🔶",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB = "sonatelle.db"

# ═══════════════════════════════════════════
# BASE DE DONNÉES
# ═══════════════════════════════════════════
def init_db():
    if os.path.exists(DB):
        return
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.executescript("""
PRAGMA foreign_keys = ON;

CREATE TABLE Service (
    id_service   INTEGER PRIMARY KEY AUTOINCREMENT,
    nom_service  TEXT NOT NULL,
    description  TEXT
);

CREATE TABLE Agent (
    id_agent            INTEGER PRIMARY KEY AUTOINCREMENT,
    nom                 TEXT NOT NULL,
    prenom              TEXT NOT NULL,
    niveau_hierarchique TEXT NOT NULL CHECK(niveau_hierarchique IN ('PDG','Directeur General','Chef de service','Operant')),
    mail                TEXT UNIQUE,
    statut              TEXT DEFAULT 'actif',
    est_directeur       INTEGER DEFAULT 0,
    mot_de_passe        TEXT NOT NULL,
    id_service          INTEGER,
    id_agent_chef       INTEGER,
    FOREIGN KEY(id_service) REFERENCES Service(id_service),
    FOREIGN KEY(id_agent_chef) REFERENCES Agent(id_agent)
);

CREATE TABLE Activite (
    id_activite   INTEGER PRIMARY KEY AUTOINCREMENT,
    nom_activite  TEXT NOT NULL,
    type_activite TEXT NOT NULL,
    date_debut    TEXT NOT NULL,
    date_fin      TEXT NOT NULL,
    statut        TEXT DEFAULT 'planifiee' CHECK(statut IN ('planifiee','en cours','terminee','annulee')),
    id_service    INTEGER,
    id_agent_cree INTEGER,
    FOREIGN KEY(id_service) REFERENCES Service(id_service),
    FOREIGN KEY(id_agent_cree) REFERENCES Agent(id_agent)
);

CREATE TABLE Tache (
    id_tache          INTEGER PRIMARY KEY AUTOINCREMENT,
    nom_tache         TEXT NOT NULL,
    description       TEXT,
    date_debut_prevue TEXT NOT NULL,
    date_fin_prevue   TEXT NOT NULL,
    priorite          TEXT DEFAULT 'moyenne' CHECK(priorite IN ('faible','moyenne','haute')),
    statut            TEXT DEFAULT 'non demarree' CHECK(statut IN ('non demarree','en cours','terminee','annulee')),
    id_activite       INTEGER NOT NULL,
    id_agent_assigne  INTEGER NOT NULL,
    FOREIGN KEY(id_activite) REFERENCES Activite(id_activite),
    FOREIGN KEY(id_agent_assigne) REFERENCES Agent(id_agent)
);

CREATE TABLE Historique (
    id_historique   INTEGER PRIMARY KEY AUTOINCREMENT,
    date_historique TEXT DEFAULT (datetime('now')),
    type_changement TEXT CHECK(type_changement IN ('affectation','reaffectation','retrait')),
    motif           TEXT,
    id_tache        INTEGER,
    id_agent_action INTEGER,
    FOREIGN KEY(id_tache) REFERENCES Tache(id_tache),
    FOREIGN KEY(id_agent_action) REFERENCES Agent(id_agent)
);

CREATE TABLE Indicateur_performance (
    id_indicateur    INTEGER PRIMARY KEY AUTOINCREMENT,
    periode          TEXT NOT NULL,
    nb_tache_assigne INTEGER DEFAULT 0,
    nb_tache_termine INTEGER DEFAULT 0,
    nb_tache_retard  INTEGER DEFAULT 0,
    id_tache         INTEGER,
    FOREIGN KEY(id_tache) REFERENCES Tache(id_tache)
);

CREATE TABLE Notification (
    id_notification INTEGER PRIMARY KEY AUTOINCREMENT,
    titre           TEXT NOT NULL,
    description     TEXT NOT NULL,
    date_envoie     TEXT DEFAULT (datetime('now')),
    statut          TEXT DEFAULT 'envoyee' CHECK(statut IN ('envoyee','lue','archivee')),
    id_agent        INTEGER NOT NULL,
    FOREIGN KEY(id_agent) REFERENCES Agent(id_agent)
);

CREATE TABLE Avis (
    id_avis                  INTEGER PRIMARY KEY AUTOINCREMENT,
    titre                    TEXT NOT NULL,
    contenu                  TEXT NOT NULL,
    note                     INTEGER CHECK(note BETWEEN 1 AND 5),
    fonctionnalite_concernee TEXT,
    date_avis                TEXT DEFAULT (date('now')),
    id_agent                 INTEGER NOT NULL,
    FOREIGN KEY(id_agent) REFERENCES Agent(id_agent)
);

CREATE TABLE Boite_idee (
    id_idee  INTEGER PRIMARY KEY AUTOINCREMENT,
    titre    TEXT NOT NULL,
    contenu  TEXT NOT NULL,
    domaine  TEXT,
    statut   TEXT DEFAULT 'soumise' CHECK(statut IN ('soumise','en etude','acceptee','rejetee')),
    date_soumis TEXT DEFAULT (date('now')),
    id_agent INTEGER NOT NULL,
    FOREIGN KEY(id_agent) REFERENCES Agent(id_agent)
);

CREATE TABLE Signalement (
    id_signalement   INTEGER PRIMARY KEY AUTOINCREMENT,
    titre            TEXT NOT NULL,
    description      TEXT NOT NULL,
    niveau_urgence   TEXT DEFAULT 'moyen' CHECK(niveau_urgence IN ('faible','moyen','urgent')),
    statut           TEXT DEFAULT 'ouvert' CHECK(statut IN ('ouvert','en traitement','resolu','ferme')),
    date_signalement TEXT DEFAULT (date('now')),
    id_agent         INTEGER NOT NULL,
    FOREIGN KEY(id_agent) REFERENCES Agent(id_agent)
);

CREATE TABLE Participation (
    id_agent    INTEGER,
    id_activite INTEGER,
    PRIMARY KEY(id_agent, id_activite)
);

INSERT INTO Service VALUES (1,'Reseau et Infrastructure','Déploiement réseaux télécom');
INSERT INTO Service VALUES (2,'Maintenance Reseau','Entretien équipements réseau');
INSERT INTO Service VALUES (3,'Securite Systemes','Protection systèmes et données');
INSERT INTO Service VALUES (4,'Relation Client','Gestion clientèle et support');
INSERT INTO Service VALUES (5,'Qualite et Conformite','Contrôle qualité normes télécom');

INSERT INTO Agent VALUES (1,'Diop','Mamadou','PDG','mamadou.diop@nexus.sn','actif',1,'pdg2026',NULL,NULL);
INSERT INTO Agent VALUES (2,'Ba','Aissatou','Directeur General','aissatou.ba@nexus.sn','actif',1,'dg2026',NULL,1);
INSERT INTO Agent VALUES (3,'Sarr','Aminata','Chef de service','aminata.sarr@nexus.sn','actif',0,'chef001',1,2);
INSERT INTO Agent VALUES (4,'Fall','Ibrahima','Chef de service','ibrahima.fall@nexus.sn','actif',0,'chef002',2,2);
INSERT INTO Agent VALUES (5,'Ndiaye','Fatou','Chef de service','fatou.ndiaye@nexus.sn','actif',0,'chef003',3,2);
INSERT INTO Agent VALUES (6,'Diallo','Omar','Chef de service','omar.diallo@nexus.sn','actif',0,'chef004',4,2);
INSERT INTO Agent VALUES (7,'Gaye','Rokhaya','Chef de service','rokhaya.gaye@nexus.sn','actif',0,'chef005',5,2);
INSERT INTO Agent VALUES (8,'Mbaye','Cheikh','Operant','cheikh.mbaye@nexus.sn','actif',0,'op001',1,3);
INSERT INTO Agent VALUES (9,'Sow','Mariama','Operant','mariama.sow@nexus.sn','actif',0,'op002',1,3);
INSERT INTO Agent VALUES (10,'Diagne','Lamine','Operant','lamine.diagne@nexus.sn','actif',0,'op003',1,3);
INSERT INTO Agent VALUES (11,'Toure','Moussa','Operant','moussa.toure@nexus.sn','actif',0,'op004',2,4);
INSERT INTO Agent VALUES (12,'Kane','Adja','Operant','adja.kane@nexus.sn','actif',0,'op005',2,4);
INSERT INTO Agent VALUES (13,'Dieme','Serigne','Operant','serigne.dieme@nexus.sn','actif',0,'op006',2,4);
INSERT INTO Agent VALUES (14,'Faye','Ndeye','Operant','ndeye.faye@nexus.sn','actif',0,'op007',3,5);
INSERT INTO Agent VALUES (15,'Cisse','Babacar','Operant','babacar.cisse@nexus.sn','actif',0,'op008',3,5);
INSERT INTO Agent VALUES (16,'Badji','Pape','Operant','pape.badji@nexus.sn','actif',0,'op009',4,6);
INSERT INTO Agent VALUES (17,'Diouf','Awa','Operant','awa.diouf@nexus.sn','actif',0,'op010',4,6);
INSERT INTO Agent VALUES (18,'Mendy','Ousmane','Operant','ousmane.mendy@nexus.sn','actif',0,'op011',5,7);
INSERT INTO Agent VALUES (19,'Diatta','Binta','Operant','binta.diatta@nexus.sn','actif',0,'op012',5,7);

INSERT INTO Activite VALUES (1,'Deploiement Fibre Optique Z2','Mission','2026-04-01','2026-06-30','en cours',1,1);
INSERT INTO Activite VALUES (2,'Migration 4G vers 5G','Mission','2026-04-20','2026-07-10','en cours',2,2);
INSERT INTO Activite VALUES (3,'Seminaire Cybersecurite','Seminaire','2026-03-10','2026-03-12','terminee',3,2);

INSERT INTO Tache VALUES (1,'Piloter deploiement fibre Z2','Superviser Zone 2','2026-04-01','2026-05-10','haute','en cours',1,3);
INSERT INTO Tache VALUES (2,'Coordonner migration 5G','Coordination réseau','2026-04-20','2026-05-14','moyenne','non demarree',2,4);
INSERT INTO Tache VALUES (3,'Rapport seminaire cybersec','PV séminaire','2026-04-20','2026-05-01','haute','en cours',3,5);

INSERT INTO Historique VALUES (1,datetime('now'),'affectation','Attribution initiale par DG',1,2);
INSERT INTO Historique VALUES (2,datetime('now'),'affectation','Attribution initiale par DG',2,2);
INSERT INTO Historique VALUES (3,datetime('now'),'affectation','Attribution initiale par DG',3,2);

INSERT INTO Notification VALUES (1,'Nouvelle tache assignee','Piloter deploiement fibre Z2 vous a été assigné.',datetime('now'),'envoyee',3);
INSERT INTO Notification VALUES (2,'Nouvelle tache assignee','Coordonner migration 5G vous a été assigné.',datetime('now'),'envoyee',4);
INSERT INTO Notification VALUES (3,'Nouvelle tache assignee','Rapport seminaire cybersec vous a été assigné.',datetime('now'),'envoyee',5);
INSERT INTO Notification VALUES (4,'Nouvelle activite assignee','Deploiement Fibre Z2 vous a été assignée par le PDG.',datetime('now'),'envoyee',2);
INSERT INTO Notification VALUES (5,'Nouvelle activite assignee','Migration 4G vers 5G vous a été assignée par le PDG.',datetime('now'),'envoyee',2);

INSERT INTO Avis VALUES (1,'Interface intuitive','Très facile à naviguer.',5,'Tableau de bord',date('now'),3);
INSERT INTO Avis VALUES (2,'Ameliorer le Gantt','Manque de détails.',3,'Gantt',date('now'),8);

INSERT INTO Boite_idee VALUES (1,'Application mobile','Créer version mobile RAMA.','Technologie','acceptee',date('now'),3);
INSERT INTO Boite_idee VALUES (2,'Formation continue','Former les techniciens régulièrement.','RH','soumise',date('now'),14);

INSERT INTO Signalement VALUES (1,'Acces non autorise','Tentative connexion suspecte.','urgent','en traitement',date('now'),3);
INSERT INTO Signalement VALUES (2,'Panne serveur','Serveur hors service 2h.','moyen','resolu',date('now'),11);
""")
    conn.commit()
    conn.close()

init_db()

# ═══════════════════════════════════════════
# HELPERS DB
# ═══════════════════════════════════════════
def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def send_notif(id_agent, titre, description):
    conn = get_db()
    conn.execute("INSERT INTO Notification (titre, description, id_agent) VALUES (?,?,?)",
                 (titre, description, id_agent))
    conn.commit()
    conn.close()

def get_notif_count(uid):
    conn = get_db()
    n = conn.execute("SELECT COUNT(*) FROM Notification WHERE id_agent=? AND statut='envoyee'", (uid,)).fetchone()[0]
    conn.close()
    return n

# ═══════════════════════════════════════════
# CSS GLOBAL
# ═══════════════════════════════════════════
def inject_css():
    st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Sans:wght@300;400;500;600&display=swap');

/* RESET & BASE */
*, *::before, *::after { box-sizing: border-box; }
html, body, [data-testid="stAppViewContainer"] {
    background: #0a0a0a !important;
    color: #f5f5f5 !important;
    font-family: 'DM Sans', sans-serif !important;
}
[data-testid="stAppViewContainer"] > .main { background: #0a0a0a !important; }
[data-testid="stSidebar"] { background: #141414 !important; border-right: 1px solid #333 !important; }
[data-testid="stSidebar"] > div { background: #141414 !important; }
section[data-testid="stSidebar"] { background-color: #141414 !important; }

/* HEADER */
header[data-testid="stHeader"] { background: #141414 !important; border-bottom: 1px solid #333 !important; }

/* SCROLLBAR */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #141414; }
::-webkit-scrollbar-thumb { background: #333; border-radius: 3px; }

/* SIDEBAR CONTENT */
[data-testid="stSidebar"] .stMarkdown, 
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label { color: #888 !important; }

/* BUTTONS */
.stButton > button {
    background: linear-gradient(135deg, #FF6B00, #FF8C00) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
    font-family: 'DM Sans', sans-serif !important;
    transition: all 0.2s !important;
    width: 100% !important;
}
.stButton > button:hover { opacity: 0.9 !important; }

/* INPUTS */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div,
.stDateInput > div > div > input {
    background: #1e1e1e !important;
    border: 1px solid #333 !important;
    color: #f5f5f5 !important;
    border-radius: 8px !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #FF6B00 !important;
    outline: none !important;
    box-shadow: 0 0 0 1px #FF6B00 !important;
}
.stSelectbox > div > div { background: #1e1e1e !important; }
[data-baseweb="select"] { background: #1e1e1e !important; }
[data-baseweb="select"] > div { background: #1e1e1e !important; border-color: #333 !important; color: #f5f5f5 !important; }
[data-baseweb="popover"] { background: #1e1e1e !important; }

/* LABELS */
label, .stTextInput label, .stSelectbox label, .stDateInput label,
.stTextArea label, .stNumberInput label {
    color: #888 !important;
    font-size: 0.65rem !important;
    text-transform: uppercase !important;
    letter-spacing: 1px !important;
}

/* METRICS */
[data-testid="stMetricValue"] {
    font-family: 'Bebas Neue', sans-serif !important;
    font-size: 2.2rem !important;
    color: #FF6B00 !important;
}
[data-testid="stMetricLabel"] {
    font-size: 0.65rem !important;
    color: #888 !important;
    text-transform: uppercase !important;
    letter-spacing: 1px !important;
}
[data-testid="metric-container"] {
    background: #141414 !important;
    border: 1px solid #333 !important;
    border-radius: 12px !important;
    padding: 16px !important;
    border-top: 3px solid #FF6B00 !important;
}

/* DATAFRAME / TABLE */
.stDataFrame, [data-testid="stDataFrame"] { 
    background: #141414 !important; 
    border-radius: 8px !important;
}
.stDataFrame thead th {
    background: #1e1e1e !important;
    color: #666 !important;
    font-size: 0.62rem !important;
    text-transform: uppercase !important;
    letter-spacing: 1.5px !important;
    border-bottom: 1px solid #333 !important;
}
.stDataFrame tbody td {
    background: #141414 !important;
    color: #f5f5f5 !important;
    border-bottom: 1px solid rgba(255,255,255,0.04) !important;
    font-size: 0.82rem !important;
}
.stDataFrame tbody tr:hover td { background: rgba(255,107,0,0.03) !important; }

/* EXPANDER */
.streamlit-expanderHeader {
    background: #1e1e1e !important;
    border: 1px solid #333 !important;
    border-radius: 8px !important;
    color: #f5f5f5 !important;
}
.streamlit-expanderContent {
    background: #141414 !important;
    border: 1px solid #333 !important;
    border-top: none !important;
}

/* ALERTS */
.stSuccess { background: rgba(34,197,94,0.1) !important; border: 1px solid rgba(34,197,94,0.3) !important; color: #22c55e !important; border-radius: 8px !important; }
.stError { background: rgba(239,68,68,0.1) !important; border: 1px solid rgba(239,68,68,0.3) !important; color: #ef4444 !important; border-radius: 8px !important; }
.stWarning { background: rgba(255,107,0,0.1) !important; border: 1px solid rgba(255,107,0,0.3) !important; color: #FF6B00 !important; border-radius: 8px !important; }

/* TABS */
.stTabs [data-baseweb="tab-list"] { background: #141414 !important; border-bottom: 1px solid #333 !important; gap: 4px !important; }
.stTabs [data-baseweb="tab"] { background: transparent !important; color: #888 !important; border: none !important; border-radius: 8px 8px 0 0 !important; font-family: 'DM Sans', sans-serif !important; }
.stTabs [aria-selected="true"] { background: rgba(255,107,0,0.1) !important; color: #FF6B00 !important; border-bottom: 2px solid #FF6B00 !important; }
.stTabs [data-baseweb="tab-panel"] { background: #0a0a0a !important; padding: 16px 0 !important; }

/* RADIO */
.stRadio > div { background: transparent !important; }
.stRadio label { color: #888 !important; font-size: 0.83rem !important; }

/* DIVIDER */
hr { border-color: #333 !important; }

/* SIDEBAR NAV BUTTONS */
[data-testid="stSidebar"] .stButton > button {
    background: transparent !important;
    border: 1px solid #333 !important;
    color: #888 !important;
    text-align: left !important;
    font-weight: 500 !important;
    font-size: 0.83rem !important;
    padding: 9px 12px !important;
    margin-bottom: 3px !important;
    width: 100% !important;
    border-radius: 8px !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(255,107,0,0.1) !important;
    color: #FF6B00 !important;
    border-color: rgba(255,107,0,0.2) !important;
}

/* PAGE TITLE */
h1 { font-family: 'Bebas Neue', sans-serif !important; letter-spacing: 3px !important; color: #f5f5f5 !important; }
h2 { font-family: 'Bebas Neue', sans-serif !important; letter-spacing: 2px !important; color: #f5f5f5 !important; }
h3 { font-family: 'DM Sans', sans-serif !important; color: #f5f5f5 !important; font-weight: 600 !important; }

/* CARD STYLE */
.nexus-card {
    background: #141414;
    border: 1px solid #333;
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 16px;
    border-top: 3px solid #FF6B00;
}
.nexus-card-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1rem;
    letter-spacing: 1px;
    margin-bottom: 14px;
    padding-bottom: 10px;
    border-bottom: 1px solid #333;
    color: #f5f5f5;
}

/* HIDE STREAMLIT BRANDING */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# BADGE HTML
# ═══════════════════════════════════════════
def badge(val):
    colors = {
        'en cours': 'background:rgba(255,107,0,0.15);color:#FF6B00',
        'terminee': 'background:rgba(34,197,94,0.15);color:#22c55e',
        'planifiee': 'background:rgba(59,130,246,0.15);color:#3b82f6',
        'annulee': 'background:rgba(136,136,136,0.15);color:#888',
        'non demarree': 'background:rgba(136,136,136,0.15);color:#888',
        'haute': 'background:rgba(239,68,68,0.15);color:#ef4444',
        'moyenne': 'background:rgba(255,107,0,0.15);color:#FF6B00',
        'faible': 'background:rgba(34,197,94,0.15);color:#22c55e',
        'actif': 'background:rgba(34,197,94,0.15);color:#22c55e',
        'inactif': 'background:rgba(136,136,136,0.15);color:#888',
        'urgent': 'background:rgba(239,68,68,0.15);color:#ef4444',
        'moyen': 'background:rgba(255,107,0,0.15);color:#FF6B00',
        'ouvert': 'background:rgba(59,130,246,0.15);color:#3b82f6',
        'resolu': 'background:rgba(34,197,94,0.15);color:#22c55e',
        'en traitement': 'background:rgba(255,107,0,0.15);color:#FF6B00',
        'ferme': 'background:rgba(136,136,136,0.15);color:#888',
        'envoyee': 'background:rgba(255,107,0,0.15);color:#FF6B00',
        'lue': 'background:rgba(136,136,136,0.15);color:#888',
        'soumise': 'background:rgba(59,130,246,0.15);color:#3b82f6',
        'acceptee': 'background:rgba(34,197,94,0.15);color:#22c55e',
        'rejetee': 'background:rgba(239,68,68,0.15);color:#ef4444',
        'en etude': 'background:rgba(255,107,0,0.15);color:#FF6B00',
        'affectation': 'background:rgba(59,130,246,0.15);color:#3b82f6',
        'reaffectation': 'background:rgba(255,107,0,0.15);color:#FF6B00',
        'retrait': 'background:rgba(239,68,68,0.15);color:#ef4444',
        'PDG': 'background:rgba(255,215,0,0.15);color:#ffd700',
        'Directeur General': 'background:rgba(255,107,0,0.15);color:#FF6B00',
        'Chef de service': 'background:rgba(59,130,246,0.15);color:#3b82f6',
        'Operant': 'background:rgba(34,197,94,0.15);color:#22c55e',
    }
    style = colors.get(val, 'background:rgba(136,136,136,0.15);color:#888')
    return f'<span style="padding:3px 10px;border-radius:20px;font-size:0.68rem;font-weight:700;{style}">{val}</span>'

def card(title, content_html):
    return f"""
<div class="nexus-card">
  <div class="nexus-card-title">{title}</div>
  {content_html}
</div>"""

# ═══════════════════════════════════════════
# SESSION STATE INIT
# ═══════════════════════════════════════════
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "page" not in st.session_state:
    st.session_state.page = "dashboard"

# ═══════════════════════════════════════════
# PAGE LOGIN
# ═══════════════════════════════════════════
def page_login():
    inject_css()
    st.markdown("""
<style>
.login-wrap { display:flex; align-items:center; justify-content:center; min-height:80vh; }
.login-logo { font-family:'Bebas Neue',sans-serif; font-size:3.5rem; color:#FF6B00; letter-spacing:6px; text-align:center; }
.login-sub { font-size:0.6rem; color:#888; letter-spacing:3px; text-transform:uppercase; text-align:center; margin:6px 0 20px; }
.divider-orange { width:40px; height:2px; background:#FF6B00; margin:0 auto 20px; border-radius:2px; }
.login-box-wrap {
    max-width: 420px; margin: 0 auto;
    background: #141414; border: 1px solid #333; border-radius: 20px;
    padding: 40px; position: relative;
    box-shadow: 0 0 60px rgba(255,107,0,0.08);
}
.login-box-wrap::before {
    content:''; position:absolute; top:0; left:20px; right:20px; height:2px;
    background:linear-gradient(90deg,transparent,#FF6B00,transparent); border-radius:2px;
}
</style>
<div class="login-box-wrap">
  <div class="login-logo">NEXUS</div>
  <div class="login-sub">Télécommunications — Système RAMA</div>
  <div class="divider-orange"></div>
</div>
""", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
        mail = st.text_input("Adresse mail (@nexus.sn)", placeholder="prenom.nom@nexus.sn")
        mdp = st.text_input("Mot de passe", type="password", placeholder="••••••••")
        if st.button("SE CONNECTER →", use_container_width=True):
            if not mail.strip().lower().endswith('@nexus.sn'):
                st.error("❌ Le mail doit se terminer par @nexus.sn")
            else:
                conn = get_db()
                u = conn.execute(
                    "SELECT * FROM Agent WHERE LOWER(mail)=? AND mot_de_passe=?",
                    (mail.strip().lower(), mdp.strip())
                ).fetchone()
                conn.close()
                if u:
                    st.session_state.logged_in = True
                    st.session_state.uid = u['id_agent']
                    st.session_state.nom = u['nom']
                    st.session_state.prenom = u['prenom']
                    st.session_state.role = u['niveau_hierarchique']
                    st.session_state.id_service = u['id_service']
                    st.session_state.page = "dashboard"
                    st.rerun()
                else:
                    st.error("❌ Mail ou mot de passe incorrect.")

        st.markdown("""
<div style="margin-top:20px;padding:14px;background:#1a1a1a;border:1px solid #2a2a2a;border-radius:8px;font-size:0.72rem;color:#666">
<b style="color:#FF6B00">Comptes de démonstration :</b><br><br>
PDG : mamadou.diop@nexus.sn / <b style="color:#f5f5f5">pdg2026</b><br>
DG : aissatou.ba@nexus.sn / <b style="color:#f5f5f5">dg2026</b><br>
Chef svc 1 : aminata.sarr@nexus.sn / <b style="color:#f5f5f5">chef001</b><br>
Opérant : cheikh.mbaye@nexus.sn / <b style="color:#f5f5f5">op001</b>
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════
def render_sidebar():
    role = st.session_state.role
    prenom = st.session_state.prenom
    nom = st.session_state.nom
    uid = st.session_state.uid
    notif_count = get_notif_count(uid)
    initiales = (prenom[0] + nom[0]).upper()

    role_colors = {
        'PDG': '#ffd700', 'Directeur General': '#FF6B00',
        'Chef de service': '#3b82f6', 'Operant': '#22c55e'
    }
    rc = role_colors.get(role, '#22c55e')

    with st.sidebar:
        st.markdown(f"""
<div style="padding:16px 8px 12px;border-bottom:1px solid #333">
  <div style="font-family:'Bebas Neue',sans-serif;font-size:1.8rem;color:#FF6B00;letter-spacing:4px">NEXUS</div>
  <div style="font-size:0.55rem;color:#888;letter-spacing:2px;text-transform:uppercase;margin-top:2px">Télécommunications — RAMA</div>
  <div style="margin-top:10px;padding:5px 12px;border-radius:6px;font-size:0.68rem;font-weight:700;
      text-transform:uppercase;text-align:center;letter-spacing:1px;display:inline-block;
      background:rgba({','.join(str(int(rc.lstrip('#')[i:i+2],16)) for i in (0,2,4))},0.15);
      color:{rc};border:1px solid {rc}44">{role}</div>
</div>
""", unsafe_allow_html=True)

        def nav_btn(label, page_key):
            active = st.session_state.page == page_key
            btn_style = "background:rgba(255,107,0,0.1)!important;color:#FF6B00!important;border-color:rgba(255,107,0,0.2)!important;" if active else ""
            if st.button(label, key=f"nav_{page_key}", use_container_width=True):
                st.session_state.page = page_key
                st.rerun()

        if role in ['PDG', 'Directeur General']:
            st.markdown('<div style="font-size:0.55rem;color:#666;text-transform:uppercase;letter-spacing:2px;padding:10px 4px 5px">Direction</div>', unsafe_allow_html=True)
            nav_btn("📊 Tableau de bord", "dashboard")
            nav_btn("📋 Activités", "activites")
            nav_btn("✅ Tâches", "taches")
            nav_btn("👥 Agents", "agents")
            nav_btn("➕ Gérer les agents", "gestion_agents")
            nav_btn("🏢 Services", "services")
            nav_btn("🆕 Créer un service", "creer_service")
            st.markdown('<div style="font-size:0.55rem;color:#666;text-transform:uppercase;letter-spacing:2px;padding:10px 4px 5px">Suivi</div>', unsafe_allow_html=True)
            nav_btn("📅 Diagramme Gantt", "gantt")
            nav_btn("📈 Performance", "performance")
            nav_btn("🕐 Historique", "historique")
        elif role == 'Chef de service':
            st.markdown('<div style="font-size:0.55rem;color:#666;text-transform:uppercase;letter-spacing:2px;padding:10px 4px 5px">Mon Service</div>', unsafe_allow_html=True)
            nav_btn("📊 Tableau de bord", "dashboard")
            nav_btn("✅ Assigner des tâches", "taches")
            nav_btn("👥 Mon équipe", "agents")
            st.markdown('<div style="font-size:0.55rem;color:#666;text-transform:uppercase;letter-spacing:2px;padding:10px 4px 5px">Suivi</div>', unsafe_allow_html=True)
            nav_btn("📅 Diagramme Gantt", "gantt")
            nav_btn("🕐 Historique", "historique")
        else:
            st.markdown('<div style="font-size:0.55rem;color:#666;text-transform:uppercase;letter-spacing:2px;padding:10px 4px 5px">Mon Espace</div>', unsafe_allow_html=True)
            nav_btn("📊 Mon tableau de bord", "dashboard")
            nav_btn("✅ Mes tâches", "taches")

        st.markdown('<div style="font-size:0.55rem;color:#666;text-transform:uppercase;letter-spacing:2px;padding:10px 4px 5px">Communauté</div>', unsafe_allow_html=True)
        notif_label = f"🔔 Notifications ({notif_count})" if notif_count > 0 else "🔔 Notifications"
        nav_btn(notif_label, "notifications")
        nav_btn("💡 Boîte à idées", "boite")
        nav_btn("🚨 Signalements", "signalements")
        nav_btn("⭐ Avis", "avis")

        st.markdown('<div style="font-size:0.55rem;color:#666;text-transform:uppercase;letter-spacing:2px;padding:10px 4px 5px">Compte</div>', unsafe_allow_html=True)
        if st.button("🚪 Déconnexion", key="nav_logout", use_container_width=True):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()

        st.markdown(f"""
<div style="padding:14px 4px;border-top:1px solid #333;margin-top:auto">
  <div style="display:flex;align-items:center;gap:10px;background:#1e1e1e;padding:10px;border-radius:8px">
    <div style="width:34px;height:34px;border-radius:50%;background:linear-gradient(135deg,#FF6B00,#FF8C00);
        display:flex;align-items:center;justify-content:center;font-weight:700;font-size:0.72rem;
        color:white;flex-shrink:0;min-width:34px;text-align:center;line-height:34px">{initiales}</div>
    <div>
      <div style="font-size:0.78rem;font-weight:600;color:#f5f5f5">{prenom} {nom}</div>
      <div style="font-size:0.62rem;color:#FF6B00">{role}</div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# PAGE DASHBOARD
# ═══════════════════════════════════════════
def page_dashboard():
    role = st.session_state.role
    uid = st.session_state.uid
    sid = st.session_state.id_service
    prenom = st.session_state.prenom
    nom = st.session_state.nom

    conn = get_db()
    nb_act  = conn.execute("SELECT COUNT(*) FROM Activite WHERE statut='en cours'").fetchone()[0]
    nb_tach = conn.execute("SELECT COUNT(*) FROM Tache WHERE statut='terminee'").fetchone()[0]
    nb_ag   = conn.execute("SELECT COUNT(*) FROM Agent WHERE statut='actif'").fetchone()[0]
    nb_ret  = conn.execute("SELECT COUNT(*) FROM Tache WHERE statut='en cours' AND date_fin_prevue < date('now')").fetchone()[0]

    role_desc = {
        'PDG': 'Vue globale — toute l\'organisation',
        'Directeur General': 'Vue d\'ensemble — tous les services',
        'Chef de service': 'Votre service et votre équipe',
        'Operant': 'Vos tâches assignées'
    }
    role_colors = {
        'PDG': '#ffd700', 'Directeur General': '#FF6B00',
        'Chef de service': '#3b82f6', 'Operant': '#22c55e'
    }
    rc = role_colors.get(role, '#22c55e')

    st.markdown(f"""
<div style="background:linear-gradient(135deg,rgba(255,107,0,0.15),rgba(255,140,0,0.06));
    border:1px solid rgba(255,107,0,0.25);border-radius:14px;padding:18px 22px;margin-bottom:20px;
    display:flex;justify-content:space-between;align-items:center">
  <div>
    <div style="font-family:'Bebas Neue',sans-serif;font-size:1.5rem;letter-spacing:2px;color:#FF6B00">
      Bonjour, {prenom} {nom} 👋</div>
    <div style="font-size:0.75rem;color:#888;margin-top:3px">{role_desc.get(role,'')}</div>
  </div>
  <span style="padding:5px 14px;border-radius:6px;font-size:0.72rem;font-weight:700;
      background:rgba({','.join(str(int(rc.lstrip('#')[i:i+2],16)) for i in (0,2,4))},0.15);
      color:{rc};border:1px solid {rc}44">{role}</span>
</div>
""", unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1: st.metric("Activités en cours", nb_act)
    with c2: st.metric("Tâches terminées", nb_tach)
    with c3: st.metric("Agents actifs", nb_ag)
    with c4: st.metric("⚠️ En retard", nb_ret)

    col_main, col_notif = st.columns([3, 2])

    with col_main:
        if role in ['PDG', 'Directeur General']:
            acts = conn.execute("""SELECT a.nom_activite, a.type_activite, a.statut,
                                       COALESCE(s.nom_service,'—') as nom_service
                                   FROM Activite a LEFT JOIN Service s ON a.id_service=s.id_service
                                   ORDER BY a.id_activite DESC LIMIT 5""").fetchall()
            rows_html = ''.join(f"""<tr>
                <td><b>{a['nom_activite']}</b></td>
                <td style="color:#888">{a['type_activite']}</td>
                <td style="color:#888">{a['nom_service']}</td>
                <td>{badge(a['statut'])}</td>
            </tr>""" for a in acts)
            st.markdown(card("📋 ACTIVITÉS RÉCENTES", f"""
<table style="width:100%;border-collapse:collapse;font-size:0.82rem">
  <thead><tr>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;letter-spacing:1.5px;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Activité</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;letter-spacing:1.5px;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Type</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;letter-spacing:1.5px;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Service</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;letter-spacing:1.5px;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Statut</th>
  </tr></thead>
  <tbody>{rows_html or '<tr><td colspan="4" style="color:#888;text-align:center;padding:20px">Aucune activité.</td></tr>'}</tbody>
</table>
"""), unsafe_allow_html=True)

        elif role == 'Chef de service':
            taches_srv = conn.execute("""SELECT t.nom_tache, t.priorite, t.statut, t.date_fin_prevue,
                                                ag.prenom||' '||ag.nom as agent_nom
                                         FROM Tache t
                                         JOIN Activite a ON t.id_activite=a.id_activite
                                         JOIN Agent ag ON t.id_agent_assigne=ag.id_agent
                                         WHERE a.id_service=?
                                         ORDER BY t.id_tache DESC LIMIT 5""", (sid,)).fetchall()
            rows_html = ''.join(f"""<tr>
                <td><b>{t['nom_tache']}</b></td>
                <td style="color:#888">{t['agent_nom']}</td>
                <td>{badge(t['priorite'])}</td>
                <td style="color:#888">{t['date_fin_prevue']}</td>
                <td>{badge(t['statut'])}</td>
            </tr>""" for t in taches_srv)
            st.markdown(card("✅ TÂCHES DE MON SERVICE", f"""
<table style="width:100%;border-collapse:collapse;font-size:0.82rem">
  <thead><tr>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Tâche</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Agent</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Priorité</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Échéance</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Statut</th>
  </tr></thead>
  <tbody>{rows_html or '<tr><td colspan="5" style="color:#888;text-align:center;padding:20px">Aucune tâche.</td></tr>'}</tbody>
</table>
"""), unsafe_allow_html=True)
        else:
            mes_taches = conn.execute("""SELECT t.nom_tache, t.priorite, t.statut, t.date_fin_prevue
                                         FROM Tache t WHERE t.id_agent_assigne=?
                                         ORDER BY t.id_tache DESC LIMIT 5""", (uid,)).fetchall()
            rows_html = ''.join(f"""<tr>
                <td><b>{t['nom_tache']}</b></td>
                <td>{badge(t['priorite'])}</td>
                <td style="color:#888">{t['date_fin_prevue']}</td>
                <td>{badge(t['statut'])}</td>
            </tr>""" for t in mes_taches)
            st.markdown(card("✅ MES TÂCHES", f"""
<table style="width:100%;border-collapse:collapse;font-size:0.82rem">
  <thead><tr>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Tâche</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Priorité</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Échéance</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Statut</th>
  </tr></thead>
  <tbody>{rows_html or '<tr><td colspan="4" style="color:#888;text-align:center;padding:20px">Aucune tâche.</td></tr>'}</tbody>
</table>
"""), unsafe_allow_html=True)

    with col_notif:
        notifs = conn.execute(
            "SELECT * FROM Notification WHERE id_agent=? AND statut='envoyee' ORDER BY id_notification DESC LIMIT 4",
            (uid,)).fetchall()
        notifs_html = ''.join(f"""
<div style="display:flex;gap:10px;padding:10px 0;border-bottom:1px solid rgba(255,255,255,0.05)">
  <div style="width:8px;height:8px;border-radius:50%;background:#FF6B00;flex-shrink:0;margin-top:5px"></div>
  <div>
    <div style="font-size:0.83rem;font-weight:600">{n['titre']}</div>
    <div style="font-size:0.72rem;color:#888">{n['description'][:60]}...</div>
  </div>
</div>""" for n in notifs)
        st.markdown(card("🔔 NOTIFICATIONS",
            notifs_html or '<p style="color:#888;font-size:0.83rem">Aucune notification.</p>'),
            unsafe_allow_html=True)
    conn.close()

# ═══════════════════════════════════════════
# PAGE ACTIVITES
# ═══════════════════════════════════════════
def page_activites():
    role = st.session_state.role
    uid = st.session_state.uid
    if role not in ['PDG', 'Directeur General']:
        st.warning("Accès réservé au PDG et au Directeur Général.")
        return

    conn = get_db()
    services = conn.execute("SELECT * FROM Service").fetchall()
    srv_map = {s['id_service']: s['nom_service'] for s in services}
    srv_names = [s['nom_service'] for s in services]
    srv_ids = [s['id_service'] for s in services]

    st.markdown("""<div class="nexus-card" style="border-top:3px solid #FF6B00;margin-bottom:20px">
<div class="nexus-card-title">➕ CRÉER ET ASSIGNER UNE ACTIVITÉ</div>""", unsafe_allow_html=True)

    with st.form("form_activite"):
        nom_activite = st.text_input("Nom de l'activité", placeholder="Ex: Déploiement Fibre Zone 3")
        c1, c2 = st.columns(2)
        with c1:
            srv_choice = st.selectbox("Assigner au Service (Chef Notifié)", srv_names)
            type_activite = st.selectbox("Type", ["Mission","Atelier","Forum","Séminaire","Colloque","Projet"])
        with c2:
            date_debut = st.date_input("Date début")
            date_fin = st.date_input("Date fin")
        submitted = st.form_submit_button("✅ CRÉER ET ENVOYER AU CHEF")
        if submitted:
            if nom_activite.strip():
                id_srv = srv_ids[srv_names.index(srv_choice)]
                try:
                    conn.execute("""INSERT INTO Activite (nom_activite, type_activite, date_debut, date_fin,
                                     statut, id_service, id_agent_cree) VALUES (?,?,?,?,'planifiee',?,?)""",
                                 (nom_activite.strip(), type_activite,
                                  str(date_debut), str(date_fin), id_srv, uid))
                    conn.commit()
                    chef = conn.execute(
                        "SELECT id_agent FROM Agent WHERE id_service=? AND niveau_hierarchique='Chef de service' AND statut='actif' LIMIT 1",
                        (id_srv,)).fetchone()
                    if chef:
                        send_notif(chef['id_agent'], 'Nouvelle Activité Assignée',
                                   f'Le DG vous a assigné l\'activité : {nom_activite}.')
                    st.success(f'✅ Activité "{nom_activite}" créée et assignée au service {srv_choice} !')
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Erreur : {str(e)}")
            else:
                st.error("❌ Veuillez saisir un nom d'activité.")
    st.markdown("</div>", unsafe_allow_html=True)

    rows = conn.execute("""SELECT a.*, COALESCE(s.nom_service,'(Aucun)') as nom_service
                           FROM Activite a LEFT JOIN Service s ON a.id_service=s.id_service
                           ORDER BY a.id_activite DESC""").fetchall()
    conn.close()

    rows_html = ''.join(f"""<tr>
        <td><b>{r['nom_activite']}</b></td>
        <td style="color:#888">{r['type_activite']}</td>
        <td style="color:#888">{r['nom_service']}</td>
        <td style="color:#888">{r['date_debut']}</td>
        <td style="color:#888">{r['date_fin']}</td>
        <td>{badge(r['statut'])}</td>
    </tr>""" for r in rows)

    st.markdown(card("📋 LISTE DES ACTIVITÉS", f"""
<table style="width:100%;border-collapse:collapse;font-size:0.82rem">
  <thead><tr>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Activité</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Type</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Service</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Début</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Fin</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Statut</th>
  </tr></thead>
  <tbody>{rows_html or '<tr><td colspan="6" style="color:#888;text-align:center;padding:20px">Aucune activité.</td></tr>'}</tbody>
</table>
"""), unsafe_allow_html=True)

# ═══════════════════════════════════════════
# PAGE TACHES
# ═══════════════════════════════════════════
def page_taches():
    role = st.session_state.role
    uid = st.session_state.uid
    sid = st.session_state.id_service
    conn = get_db()

    if role == 'PDG':
        activites_serv = conn.execute("SELECT * FROM Activite").fetchall()
        agents_serv = conn.execute("SELECT * FROM Agent WHERE niveau_hierarchique='Directeur General' AND statut='actif'").fetchall()
        rows = conn.execute("""SELECT t.*, a.nom_activite, ag.prenom||' '||ag.nom as agent_nom
                               FROM Tache t JOIN Activite a ON t.id_activite=a.id_activite
                               JOIN Agent ag ON t.id_agent_assigne=ag.id_agent ORDER BY t.id_tache DESC""").fetchall()
        dest_label = "Assigner au DG"
    elif role == 'Directeur General':
        activites_serv = conn.execute("SELECT * FROM Activite").fetchall()
        agents_serv = conn.execute("SELECT * FROM Agent WHERE niveau_hierarchique='Chef de service' AND statut='actif'").fetchall()
        rows = conn.execute("""SELECT t.*, a.nom_activite, ag.prenom||' '||ag.nom as agent_nom
                               FROM Tache t JOIN Activite a ON t.id_activite=a.id_activite
                               JOIN Agent ag ON t.id_agent_assigne=ag.id_agent ORDER BY t.id_tache DESC""").fetchall()
        dest_label = "Assigner à un Chef de service"
    elif role == 'Chef de service':
        activites_serv = conn.execute("SELECT * FROM Activite WHERE id_service=?", (sid,)).fetchall()
        agents_serv = conn.execute("SELECT * FROM Agent WHERE id_service=? AND niveau_hierarchique='Operant' AND statut='actif'", (sid,)).fetchall()
        rows = conn.execute("""SELECT t.*, a.nom_activite, ag.prenom||' '||ag.nom as agent_nom
                               FROM Tache t JOIN Activite a ON t.id_activite=a.id_activite
                               JOIN Agent ag ON t.id_agent_assigne=ag.id_agent
                               WHERE a.id_service=? ORDER BY t.id_tache DESC""", (sid,)).fetchall()
        dest_label = "Assigner à un Opérant"
    else:
        activites_serv = []
        agents_serv = []
        rows = conn.execute("""SELECT t.*, a.nom_activite, ag.prenom||' '||ag.nom as agent_nom
                               FROM Tache t JOIN Activite a ON t.id_activite=a.id_activite
                               JOIN Agent ag ON t.id_agent_assigne=ag.id_agent
                               WHERE t.id_agent_assigne=? ORDER BY t.id_tache DESC""", (uid,)).fetchall()
        dest_label = ""

    if role in ['PDG', 'Directeur General', 'Chef de service'] and activites_serv:
        act_names = [a['nom_activite'] for a in activites_serv]
        act_ids = [a['id_activite'] for a in activites_serv]
        ag_names = [f"{a['prenom']} {a['nom']}" for a in agents_serv]
        ag_ids = [a['id_agent'] for a in agents_serv]

        st.markdown(f"""<div class="nexus-card" style="border-top:3px solid #FF6B00;margin-bottom:20px">
<div class="nexus-card-title">➕ ASSIGNER UNE TÂCHE — {dest_label}</div>""", unsafe_allow_html=True)

        with st.form("form_tache"):
            nom_tache = st.text_input("Nom de la tâche", placeholder="Ex: Rapport déploiement fibre")
            description = st.text_area("Description", placeholder="Détails de la tâche...")
            c1, c2 = st.columns(2)
            with c1:
                act_choice = st.selectbox("Activité liée", act_names) if act_names else st.selectbox("Activité liée", ["Aucune"])
                ag_choice = st.selectbox(dest_label, ag_names) if ag_names else st.selectbox(dest_label, ["Aucun agent"])
                priorite = st.selectbox("Priorité", ["haute","moyenne","faible"], index=1)
            with c2:
                date_debut_prevue = st.date_input("Date début prévue")
                date_fin_prevue = st.date_input("Date fin prévue")
            submitted = st.form_submit_button("✅ ASSIGNER ET NOTIFIER")
            if submitted:
                if nom_tache.strip() and ag_names and act_names:
                    id_act = act_ids[act_names.index(act_choice)]
                    id_ag = ag_ids[ag_names.index(ag_choice)]
                    try:
                        conn.execute("""INSERT INTO Tache (nom_tache, description, date_debut_prevue, date_fin_prevue,
                                         priorite, statut, id_activite, id_agent_assigne)
                                        VALUES (?,?,?,?,?,'non demarree',?,?)""",
                                     (nom_tache.strip(), description, str(date_debut_prevue),
                                      str(date_fin_prevue), priorite, id_act, id_ag))
                        conn.commit()
                        last_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
                        conn.execute("""INSERT INTO Historique (type_changement, motif, id_tache, id_agent_action)
                                        VALUES ('affectation',?,?,?)""",
                                     (f'Attribution par {st.session_state["prenom"]} {st.session_state["nom"]} ({role})', last_id, uid))
                        conn.commit()
                        send_notif(id_ag, 'Nouvelle Tâche assignée',
                                   f'{st.session_state["prenom"]} {st.session_state["nom"]} vous a assigné : {nom_tache}')
                        st.success(f'✅ Tâche "{nom_tache}" assignée à {ag_choice} — notification envoyée !')
                        st.rerun()
                    except Exception as e:
                        conn.rollback()
                        st.error(f"❌ Erreur : {str(e)}")
                else:
                    st.error("❌ Veuillez remplir tous les champs.")
        st.markdown("</div>", unsafe_allow_html=True)

    elif role in ['PDG', 'Directeur General', 'Chef de service']:
        st.info("Aucune activité assignée à ce service pour créer des tâches.")

    titre_liste = "MES TÂCHES" if role == 'Operant' else "TOUTES LES TÂCHES"
    rows_html = ''.join(f"""<tr>
        <td><b>{r['nom_tache']}</b></td>
        <td style="color:#888">{r['nom_activite']}</td>
        <td style="color:#888">{r['agent_nom']}</td>
        <td>{badge(r['priorite'])}</td>
        <td style="color:#888">{r['date_fin_prevue']}</td>
        <td>{badge(r['statut'])}</td>
    </tr>""" for r in rows)
    conn.close()

    st.markdown(card(f"✅ {titre_liste}", f"""
<table style="width:100%;border-collapse:collapse;font-size:0.82rem">
  <thead><tr>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Tâche</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Activité</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Agent</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Priorité</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Échéance</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Statut</th>
  </tr></thead>
  <tbody>{rows_html or '<tr><td colspan="6" style="color:#888;text-align:center;padding:20px">Aucune tâche.</td></tr>'}</tbody>
</table>
"""), unsafe_allow_html=True)

# ═══════════════════════════════════════════
# PAGE AGENTS
# ═══════════════════════════════════════════
def page_agents():
    role = st.session_state.role
    uid = st.session_state.uid
    sid = st.session_state.id_service
    conn = get_db()

    if role in ['PDG', 'Directeur General']:
        rows = conn.execute("""SELECT ag.*, s.nom_service FROM Agent ag
                               LEFT JOIN Service s ON ag.id_service=s.id_service
                               ORDER BY ag.niveau_hierarchique, ag.nom""").fetchall()
        titre = "TOUS LES AGENTS"
    else:
        rows = conn.execute("""SELECT ag.*, s.nom_service FROM Agent ag
                               LEFT JOIN Service s ON ag.id_service=s.id_service
                               WHERE ag.id_service=?
                               ORDER BY ag.niveau_hierarchique, ag.nom""", (sid,)).fetchall()
        titre = "MON ÉQUIPE"
    conn.close()

    nb_actifs = sum(1 for r in rows if r['statut'] == 'actif')
    nb_operants = sum(1 for r in rows if r['niveau_hierarchique'] == 'Operant')

    c1, c2, c3 = st.columns(3)
    with c1: st.metric("Total agents", len(rows))
    with c2: st.metric("Actifs", nb_actifs)
    with c3: st.metric("Opérants", nb_operants)

    rows_html = ''.join(f"""<tr>
        <td><div style="display:flex;align-items:center;gap:8px">
          <div style="width:32px;height:32px;border-radius:50%;background:linear-gradient(135deg,#FF6B00,#FF8C00);
              display:flex;align-items:center;justify-content:center;font-weight:700;font-size:0.7rem;
              color:white;flex-shrink:0;min-width:32px;text-align:center;line-height:32px">
            {r['prenom'][0]}{r['nom'][0]}</div>
          <div>
            <div style="font-weight:600">{r['prenom']} {r['nom']}</div>
            <div style="font-size:0.68rem;color:#888">{r['mail'] or '—'}</div>
          </div>
        </div></td>
        <td>{badge(r['niveau_hierarchique'])}</td>
        <td style="color:#888">{r['nom_service'] or '—'}</td>
        <td>{badge(r['statut'])}</td>
    </tr>""" for r in rows)

    st.markdown(card(f"👥 {titre}", f"""
<table style="width:100%;border-collapse:collapse;font-size:0.82rem">
  <thead><tr>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Agent</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Niveau</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Service</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Statut</th>
  </tr></thead>
  <tbody>{rows_html or '<tr><td colspan="4" style="color:#888;text-align:center;padding:20px">Aucun agent.</td></tr>'}</tbody>
</table>
"""), unsafe_allow_html=True)

# ═══════════════════════════════════════════
# PAGE SERVICES
# ═══════════════════════════════════════════
def page_services():
    role = st.session_state.role
    uid = st.session_state.uid
    conn = get_db()
    rows = conn.execute("""SELECT s.*,
        COUNT(DISTINCT ag.id_agent) as nb_agents,
        COUNT(DISTINCT a.id_activite) as nb_activites
        FROM Service s
        LEFT JOIN Agent ag ON s.id_service=ag.id_service
        LEFT JOIN Activite a ON s.id_service=a.id_service
        GROUP BY s.id_service""").fetchall()
    conn.close()

    cols = st.columns(3)
    for i, r in enumerate(rows):
        with cols[i % 3]:
            st.markdown(f"""
<div class="nexus-card">
  <div style="font-size:1.5rem;margin-bottom:8px">🏢</div>
  <div style="font-family:'Bebas Neue',sans-serif;font-size:1.1rem;letter-spacing:1px;margin-bottom:4px">{r['nom_service']}</div>
  <div style="font-size:0.72rem;color:#888;margin-bottom:12px">{r['description'] or ''}</div>
  <div style="display:flex;gap:16px">
    <div><div style="font-family:'Bebas Neue',sans-serif;font-size:1.5rem;color:#FF6B00">{r['nb_agents']}</div>
    <div style="font-size:0.62rem;color:#888;text-transform:uppercase">Agents</div></div>
    <div><div style="font-family:'Bebas Neue',sans-serif;font-size:1.5rem;color:#FF6B00">{r['nb_activites']}</div>
    <div style="font-size:0.62rem;color:#888;text-transform:uppercase">Activités</div></div>
  </div>
</div>""", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# PAGE CREER SERVICE
# ═══════════════════════════════════════════
def page_creer_service():
    role = st.session_state.role
    uid = st.session_state.uid
    if role not in ['PDG', 'Directeur General']:
        st.warning("Accès réservé.")
        return
    conn = get_db()

    st.markdown("""<div class="nexus-card" style="max-width:600px;border-top:3px solid #FF6B00">
<div class="nexus-card-title">🆕 CRÉER UN SERVICE</div>""", unsafe_allow_html=True)
    with st.form("form_service"):
        nom_service = st.text_input("Nom du service", placeholder="Ex: Innovation Digitale")
        description = st.text_area("Description", placeholder="Description du service...")
        submitted = st.form_submit_button("🆕 CRÉER LE SERVICE")
        if submitted and nom_service.strip():
            try:
                conn.execute("INSERT INTO Service (nom_service, description) VALUES (?,?)", (nom_service.strip(), description))
                conn.commit()
                st.success(f'✅ Service "{nom_service}" créé avec succès !')
                st.rerun()
            except Exception as e:
                st.error(f"❌ Erreur : {str(e)}")
    st.markdown("</div>", unsafe_allow_html=True)

    services = conn.execute("SELECT * FROM Service ORDER BY id_service DESC").fetchall()
    conn.close()
    rows_html = ''.join(f"""<tr>
        <td><b>{s['nom_service']}</b></td>
        <td style="color:#888">{s['description'] or '—'}</td>
    </tr>""" for s in services)
    st.markdown(card("🏢 SERVICES EXISTANTS", f"""
<table style="width:100%;border-collapse:collapse;font-size:0.82rem">
  <thead><tr>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Nom</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Description</th>
  </tr></thead>
  <tbody>{rows_html}</tbody>
</table>
"""), unsafe_allow_html=True)

# ═══════════════════════════════════════════
# PAGE NOTIFICATIONS
# ═══════════════════════════════════════════
def page_notifications():
    uid = st.session_state.uid
    conn = get_db()
    conn.execute("UPDATE Notification SET statut='lue' WHERE id_agent=? AND statut='envoyee'", (uid,))
    conn.commit()
    rows = conn.execute("SELECT * FROM Notification WHERE id_agent=? ORDER BY id_notification DESC", (uid,)).fetchall()
    conn.close()

    rows_html = ''.join(f"""
<div style="display:flex;gap:12px;align-items:flex-start;padding:12px 0;border-bottom:1px solid rgba(255,255,255,0.05)">
  <div style="width:8px;height:8px;border-radius:50%;background:{'#FF6B00' if r['statut']=='envoyee' else '#555'};flex-shrink:0;margin-top:6px"></div>
  <div style="flex:1">
    <div style="display:flex;justify-content:space-between;align-items:center">
      <b style="font-size:0.85rem">{r['titre']}</b>
      {badge(r['statut'])}
    </div>
    <div style="font-size:0.75rem;color:#888;margin:3px 0">{r['description']}</div>
    <div style="font-size:0.65rem;color:#555">{r['date_envoie']}</div>
  </div>
</div>""" for r in rows)

    st.markdown(card("🔔 MES NOTIFICATIONS",
        rows_html or '<p style="color:#888">Aucune notification.</p>'),
        unsafe_allow_html=True)

# ═══════════════════════════════════════════
# PAGE BOITE A IDEES
# ═══════════════════════════════════════════
def page_boite():
    role = st.session_state.role
    uid = st.session_state.uid
    sid = st.session_state.id_service
    conn = get_db()

    col_form, col_list = (st.columns([1, 1]) if role != 'PDG' else (None, st.columns([1])[0]))

    if role != 'PDG':
        with col_form:
            st.markdown("""<div class="nexus-card" style="border-top:3px solid #FF6B00">
<div class="nexus-card-title">💡 SOUMETTRE UNE IDÉE</div>""", unsafe_allow_html=True)
            with st.form("form_boite"):
                titre = st.text_input("Titre", placeholder="Votre idée en quelques mots")
                domaine = st.selectbox("Domaine", ["Technologie","Organisation","Ressources Humaines","Communication","Autre"])
                contenu = st.text_area("Description", placeholder="Décrivez votre idée en détail...")
                submitted = st.form_submit_button("💡 SOUMETTRE")
                if submitted and titre.strip() and contenu.strip():
                    conn.execute("INSERT INTO Boite_idee (titre, contenu, domaine, id_agent) VALUES (?,?,?,?)",
                                 (titre.strip(), contenu.strip(), domaine, uid))
                    conn.commit()
                    if role == 'Directeur General':
                        pdg = conn.execute("SELECT id_agent FROM Agent WHERE niveau_hierarchique='PDG' LIMIT 1").fetchone()
                        if pdg: send_notif(pdg['id_agent'], 'Nouvelle idée du DG', f'{st.session_state["prenom"]} {st.session_state["nom"]} a soumis : {titre}')
                    elif role == 'Chef de service':
                        dg = conn.execute("SELECT id_agent FROM Agent WHERE niveau_hierarchique='Directeur General' AND statut='actif' LIMIT 1").fetchone()
                        if dg: send_notif(dg['id_agent'], "Nouvelle idée d'un chef", f'{st.session_state["prenom"]} {st.session_state["nom"]} a soumis : {titre}')
                    elif role == 'Operant':
                        chef = conn.execute("SELECT id_agent FROM Agent WHERE id_service=? AND niveau_hierarchique='Chef de service' LIMIT 1", (sid,)).fetchone()
                        if chef: send_notif(chef['id_agent'], "Nouvelle idée d'un opérant", f'{st.session_state["prenom"]} {st.session_state["nom"]} a soumis : {titre}')
                    st.success("✅ Votre idée a été soumise avec succès !")
                    st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

    # Filtrage
    if role == 'PDG':
        rows = conn.execute("""SELECT b.*, ag.prenom||' '||ag.nom as agent_nom, ag.niveau_hierarchique
                               FROM Boite_idee b JOIN Agent ag ON b.id_agent=ag.id_agent
                               WHERE ag.niveau_hierarchique='Directeur General' ORDER BY b.id_idee DESC""").fetchall()
    elif role == 'Directeur General':
        rows = conn.execute("""SELECT b.*, ag.prenom||' '||ag.nom as agent_nom, ag.niveau_hierarchique
                               FROM Boite_idee b JOIN Agent ag ON b.id_agent=ag.id_agent
                               WHERE ag.niveau_hierarchique IN ('Chef de service','Operant') ORDER BY b.id_idee DESC""").fetchall()
    elif role == 'Chef de service':
        rows = conn.execute("""SELECT b.*, ag.prenom||' '||ag.nom as agent_nom, ag.niveau_hierarchique
                               FROM Boite_idee b JOIN Agent ag ON b.id_agent=ag.id_agent
                               WHERE ag.id_service=? AND ag.niveau_hierarchique='Operant' ORDER BY b.id_idee DESC""", (sid,)).fetchall()
    else:
        rows = conn.execute("""SELECT b.*, ag.prenom||' '||ag.nom as agent_nom, ag.niveau_hierarchique
                               FROM Boite_idee b JOIN Agent ag ON b.id_agent=ag.id_agent
                               WHERE b.id_agent=? ORDER BY b.id_idee DESC""", (uid,)).fetchall()
    conn.close()

    items = ''.join(f"""
<div style="padding:14px 0;border-bottom:1px solid rgba(255,255,255,0.05)">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:5px">
    <b style="font-size:0.9rem">{r['titre']}</b> {badge(r['statut'])}
  </div>
  <div style="font-size:0.78rem;color:#888;margin-bottom:6px">{r['contenu']}</div>
  <div style="font-size:0.68rem;color:#FF6B00">🏷 {r['domaine'] or '—'}  |  👤 {r['agent_nom']} ({r['niveau_hierarchique']})  | 📅 {r['date_soumis']}</div>
</div>""" for r in rows)

    ideas_card_html = card("📦 IDÉES REÇUES", items or '<p style="color:#888">Aucune idée.</p>')

    if role == 'PDG':
        st.markdown(ideas_card_html, unsafe_allow_html=True)
    else:
        with col_list:
            st.markdown(ideas_card_html, unsafe_allow_html=True)

# ═══════════════════════════════════════════
# PAGE SIGNALEMENTS
# ═══════════════════════════════════════════
def page_signalements():
    role = st.session_state.role
    uid = st.session_state.uid
    sid = st.session_state.id_service
    conn = get_db()

    if role != 'PDG':
        st.markdown("""<div class="nexus-card" style="border-top:3px solid #FF6B00;margin-bottom:20px">
<div class="nexus-card-title">🚨 NOUVEAU SIGNALEMENT</div>""", unsafe_allow_html=True)
        with st.form("form_signalement"):
            c1, c2 = st.columns(2)
            with c1:
                titre = st.text_input("Titre", placeholder="Objet du signalement")
                urgence = st.selectbox("Niveau d'urgence", ["urgent","moyen","faible"], index=1)
            with c2:
                desc = st.text_area("Description", placeholder="Décrivez le problème...")
            submitted = st.form_submit_button("🚨 ENVOYER LE SIGNALEMENT")
            if submitted and titre.strip() and desc.strip():
                conn.execute("INSERT INTO Signalement (titre, description, niveau_urgence, id_agent) VALUES (?,?,?,?)",
                             (titre.strip(), desc.strip(), urgence, uid))
                conn.commit()
                if role == 'Directeur General':
                    pdg = conn.execute("SELECT id_agent FROM Agent WHERE niveau_hierarchique='PDG' LIMIT 1").fetchone()
                    if pdg: send_notif(pdg['id_agent'], 'Signalement du DG', f'{st.session_state["prenom"]} {st.session_state["nom"]} a signalé : {titre}')
                elif role == 'Chef de service':
                    dg = conn.execute("SELECT id_agent FROM Agent WHERE niveau_hierarchique='Directeur General' AND statut='actif' LIMIT 1").fetchone()
                    if dg: send_notif(dg['id_agent'], "Signalement d'un chef", f'{st.session_state["prenom"]} {st.session_state["nom"]} a signalé : {titre}')
                elif role == 'Operant':
                    chef = conn.execute("SELECT id_agent FROM Agent WHERE id_service=? AND niveau_hierarchique='Chef de service' LIMIT 1", (sid,)).fetchone()
                    if chef: send_notif(chef['id_agent'], "Signalement d'un opérant", f'{st.session_state["prenom"]} {st.session_state["nom"]} a signalé : {titre}')
                st.success("✅ Signalement envoyé avec succès !")
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    if role == 'PDG':
        rows = conn.execute("""SELECT s.*, ag.prenom||' '||ag.nom as agent_nom, ag.niveau_hierarchique
                               FROM Signalement s JOIN Agent ag ON s.id_agent=ag.id_agent
                               WHERE ag.niveau_hierarchique='Directeur General' ORDER BY s.id_signalement DESC""").fetchall()
    elif role == 'Directeur General':
        rows = conn.execute("""SELECT s.*, ag.prenom||' '||ag.nom as agent_nom, ag.niveau_hierarchique
                               FROM Signalement s JOIN Agent ag ON s.id_agent=ag.id_agent
                               WHERE ag.niveau_hierarchique IN ('Chef de service','Operant') ORDER BY s.id_signalement DESC""").fetchall()
    elif role == 'Chef de service':
        rows = conn.execute("""SELECT s.*, ag.prenom||' '||ag.nom as agent_nom, ag.niveau_hierarchique
                               FROM Signalement s JOIN Agent ag ON s.id_agent=ag.id_agent
                               WHERE ag.id_service=? AND ag.niveau_hierarchique='Operant' ORDER BY s.id_signalement DESC""", (sid,)).fetchall()
    else:
        rows = conn.execute("""SELECT s.*, ag.prenom||' '||ag.nom as agent_nom, ag.niveau_hierarchique
                               FROM Signalement s JOIN Agent ag ON s.id_agent=ag.id_agent
                               WHERE s.id_agent=? ORDER BY s.id_signalement DESC""", (uid,)).fetchall()
    conn.close()

    rows_html = ''.join(f"""<tr>
        <td><b>{r['titre']}</b><br><span style="font-size:0.72rem;color:#888">{r['description'][:60]}…</span></td>
        <td style="color:#888">{r['agent_nom']} {badge(r['niveau_hierarchique'])}</td>
        <td>{badge(r['niveau_urgence'])}</td>
        <td>{badge(r['statut'])}</td>
        <td style="color:#888;font-size:0.75rem">{r['date_signalement']}</td>
    </tr>""" for r in rows)

    st.markdown(card("📋 SIGNALEMENTS REÇUS", f"""
<table style="width:100%;border-collapse:collapse;font-size:0.82rem">
  <thead><tr>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Signalement</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Auteur</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Urgence</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Statut</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Date</th>
  </tr></thead>
  <tbody>{rows_html or '<tr><td colspan="5" style="color:#888;text-align:center;padding:20px">Aucun signalement.</td></tr>'}</tbody>
</table>
"""), unsafe_allow_html=True)

# ═══════════════════════════════════════════
# PAGE AVIS
# ═══════════════════════════════════════════
def page_avis():
    role = st.session_state.role
    uid = st.session_state.uid
    sid = st.session_state.id_service
    conn = get_db()

    if role != 'PDG':
        col_form, col_list = st.columns(2)
        with col_form:
            st.markdown("""<div class="nexus-card" style="border-top:3px solid #FF6B00">
<div class="nexus-card-title">⭐ DONNER UN AVIS</div>""", unsafe_allow_html=True)
            with st.form("form_avis"):
                titre = st.text_input("Titre", placeholder="Titre de votre avis")
                fonct = st.selectbox("Fonctionnalité", ["Tableau de bord","Tâches","Notifications","Gantt","Autre"])
                note = st.selectbox("Note", [5,4,3,2,1], format_func=lambda x: "⭐"*x + f" ({x}/5)")
                contenu = st.text_area("Commentaire", placeholder="Votre retour détaillé...")
                submitted = st.form_submit_button("⭐ ENVOYER L'AVIS")
                if submitted and titre.strip() and contenu.strip():
                    conn.execute("INSERT INTO Avis (titre, contenu, note, fonctionnalite_concernee, id_agent) VALUES (?,?,?,?,?)",
                                 (titre.strip(), contenu.strip(), note, fonct, uid))
                    conn.commit()
                    if role == 'Directeur General':
                        pdg = conn.execute("SELECT id_agent FROM Agent WHERE niveau_hierarchique='PDG' LIMIT 1").fetchone()
                        if pdg: send_notif(pdg['id_agent'], 'Nouvel avis du DG', f'{st.session_state["prenom"]} {st.session_state["nom"]} a donné un avis sur {fonct}')
                    elif role == 'Chef de service':
                        dg = conn.execute("SELECT id_agent FROM Agent WHERE niveau_hierarchique='Directeur General' AND statut='actif' LIMIT 1").fetchone()
                        if dg: send_notif(dg['id_agent'], "Nouvel avis d'un chef", f'{st.session_state["prenom"]} {st.session_state["nom"]} a donné un avis sur {fonct}')
                    elif role == 'Operant':
                        chef = conn.execute("SELECT id_agent FROM Agent WHERE id_service=? AND niveau_hierarchique='Chef de service' LIMIT 1", (sid,)).fetchone()
                        if chef: send_notif(chef['id_agent'], "Nouvel avis d'un opérant", f'{st.session_state["prenom"]} {st.session_state["nom"]} a donné un avis sur {fonct}')
                    st.success("✅ Votre avis a été envoyé !")
                    st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)
        avis_col = col_list
    else:
        avis_col = st.container()

    if role == 'PDG':
        rows = conn.execute("""SELECT a.*, ag.prenom||' '||ag.nom as agent_nom, ag.niveau_hierarchique
                               FROM Avis a JOIN Agent ag ON a.id_agent=ag.id_agent
                               WHERE ag.niveau_hierarchique='Directeur General' ORDER BY a.id_avis DESC""").fetchall()
    elif role == 'Directeur General':
        rows = conn.execute("""SELECT a.*, ag.prenom||' '||ag.nom as agent_nom, ag.niveau_hierarchique
                               FROM Avis a JOIN Agent ag ON a.id_agent=ag.id_agent
                               WHERE ag.niveau_hierarchique IN ('Chef de service','Operant') ORDER BY a.id_avis DESC""").fetchall()
    elif role == 'Chef de service':
        rows = conn.execute("""SELECT a.*, ag.prenom||' '||ag.nom as agent_nom, ag.niveau_hierarchique
                               FROM Avis a JOIN Agent ag ON a.id_agent=ag.id_agent
                               WHERE ag.id_service=? AND ag.niveau_hierarchique='Operant' ORDER BY a.id_avis DESC""", (sid,)).fetchall()
    else:
        rows = conn.execute("""SELECT a.*, ag.prenom||' '||ag.nom as agent_nom, ag.niveau_hierarchique
                               FROM Avis a JOIN Agent ag ON a.id_agent=ag.id_agent
                               WHERE a.id_agent=? ORDER BY a.id_avis DESC""", (uid,)).fetchall()
    conn.close()

    items = ''.join(f"""
<div style="padding:14px 0;border-bottom:1px solid rgba(255,255,255,0.05)">
  <div style="display:flex;justify-content:space-between;align-items:center">
    <b style="font-size:0.88rem">{r['titre']}</b>
    <span>{'⭐' * (r['note'] or 0)}</span>
  </div>
  <div style="font-size:0.75rem;color:#888;margin:4px 0">{r['contenu']}</div>
  <div style="font-size:0.68rem;color:#FF6B00">🏷 {r['fonctionnalite_concernee'] or '—'}  |  👤 {r['agent_nom']} ({r['niveau_hierarchique']})</div>
</div>""" for r in rows)

    with avis_col:
        st.markdown(card("📋 AVIS REÇUS", items or '<p style="color:#888">Aucun avis.</p>'), unsafe_allow_html=True)

# ═══════════════════════════════════════════
# PAGE GANTT
# ═══════════════════════════════════════════
def page_gantt():
    role = st.session_state.role
    uid = st.session_state.uid
    sid = st.session_state.id_service
    conn = get_db()

    ref = datetime(2026, 4, 1)
    end = datetime(2026, 8, 31)
    total_days = (end - ref).days

    def pct(d):
        try:
            dt = datetime.strptime(d, '%Y-%m-%d')
            return max(0, min(97, int((dt - ref).days / total_days * 100)))
        except: return 0

    if role == 'PDG':
        acts = conn.execute("""SELECT a.*, COALESCE(s.nom_service,'—') as nom_service
                               FROM Activite a LEFT JOIN Service s ON a.id_service=s.id_service
                               ORDER BY a.date_debut""").fetchall()
        taches = conn.execute("""SELECT t.*, a.nom_activite, ag.prenom||' '||ag.nom as agent_nom, ag.niveau_hierarchique
                                 FROM Tache t JOIN Activite a ON t.id_activite=a.id_activite
                                 JOIN Agent ag ON t.id_agent_assigne=ag.id_agent ORDER BY t.date_debut_prevue""").fetchall()
        gantt_title = "GANTT GLOBAL — Activités & Tâches"
    elif role == 'Directeur General':
        acts = conn.execute("""SELECT a.*, COALESCE(s.nom_service,'—') as nom_service
                               FROM Activite a LEFT JOIN Service s ON a.id_service=s.id_service ORDER BY a.date_debut""").fetchall()
        taches = conn.execute("""SELECT t.*, a.nom_activite, ag.prenom||' '||ag.nom as agent_nom, ag.niveau_hierarchique
                                 FROM Tache t JOIN Activite a ON t.id_activite=a.id_activite
                                 JOIN Agent ag ON t.id_agent_assigne=ag.id_agent
                                 WHERE ag.niveau_hierarchique='Chef de service' ORDER BY t.date_debut_prevue""").fetchall()
        gantt_title = "GANTT DG — Activités & Suivi Chefs"
    elif role == 'Chef de service':
        acts = conn.execute("""SELECT a.*, COALESCE(s.nom_service,'—') as nom_service
                               FROM Activite a LEFT JOIN Service s ON a.id_service=s.id_service
                               WHERE a.id_service=? ORDER BY a.date_debut""", (sid,)).fetchall()
        taches = conn.execute("""SELECT t.*, a.nom_activite, ag.prenom||' '||ag.nom as agent_nom, ag.niveau_hierarchique
                                 FROM Tache t JOIN Activite a ON t.id_activite=a.id_activite
                                 JOIN Agent ag ON t.id_agent_assigne=ag.id_agent
                                 WHERE a.id_service=? ORDER BY t.date_debut_prevue""", (sid,)).fetchall()
        gantt_title = "GANTT MON SERVICE"
    else:
        acts = []
        taches = conn.execute("""SELECT t.*, a.nom_activite, ag.prenom||' '||ag.nom as agent_nom, ag.niveau_hierarchique
                                 FROM Tache t JOIN Activite a ON t.id_activite=a.id_activite
                                 JOIN Agent ag ON t.id_agent_assigne=ag.id_agent
                                 WHERE t.id_agent_assigne=? ORDER BY t.date_debut_prevue""", (uid,)).fetchall()
        gantt_title = "MES TÂCHES — GANTT"
    conn.close()

    act_colors = {
        'en cours': 'linear-gradient(90deg,#FF6B00,#FF8C00)',
        'terminee': 'linear-gradient(90deg,#22c55e,#16a34a)',
        'planifiee': 'linear-gradient(90deg,#3b82f6,#2563eb)',
        'annulee': 'linear-gradient(90deg,#555,#444)'
    }
    chef_colors = {'en cours': 'linear-gradient(90deg,#f59e0b,#d97706)', 'terminee': 'linear-gradient(90deg,#22c55e,#16a34a)', 'non demarree': 'linear-gradient(90deg,#6b7280,#4b5563)', 'annulee': 'linear-gradient(90deg,#555,#444)'}
    op_colors = {'en cours': 'linear-gradient(90deg,#a78bfa,#7c3aed)', 'terminee': 'linear-gradient(90deg,#22c55e,#16a34a)', 'non demarree': 'linear-gradient(90deg,#6b7280,#4b5563)', 'annulee': 'linear-gradient(90deg,#555,#444)'}

    acts_html = ''
    for a in acts:
        left = pct(a['date_debut'])
        width = max(4, pct(a['date_fin']) - left)
        color = act_colors.get(a['statut'], act_colors['planifiee'])
        acts_html += f"""
<div style="display:flex;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid rgba(255,255,255,0.04)">
  <div style="width:180px;font-size:0.75rem;color:#FF6B00;font-weight:600;flex-shrink:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="{a['nom_activite']}">📋 {a['nom_activite'][:20]}{'…' if len(a['nom_activite'])>20 else ''}</div>
  <div style="flex:1;height:22px;background:#1e1e1e;border-radius:4px;position:relative">
    <div style="position:absolute;top:3px;bottom:3px;left:{left}%;width:{width}%;border-radius:3px;background:{color};display:flex;align-items:center;padding:0 8px;font-size:0.62rem;color:white;font-weight:600;white-space:nowrap;overflow:hidden">{a['nom_service']}</div>
  </div>
  <div style="width:100px;flex-shrink:0;margin-left:8px">{badge(a['statut'])}</div>
</div>"""

    taches_html = ''
    for t in taches:
        left = pct(t['date_debut_prevue'])
        width = max(3, pct(t['date_fin_prevue']) - left)
        niveau = t['niveau_hierarchique']
        if niveau == 'Chef de service':
            color = chef_colors.get(t['statut'], chef_colors['non demarree']); icone = '👔'
        else:
            color = op_colors.get(t['statut'], op_colors['non demarree']); icone = '⚙️'
        taches_html += f"""
<div style="display:flex;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid rgba(255,255,255,0.04)">
  <div style="width:180px;font-size:0.72rem;color:#888;flex-shrink:0;padding-left:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{icone} {t['agent_nom'].split()[0]} — {t['nom_tache'][:16]}{'…' if len(t['nom_tache'])>16 else ''}</div>
  <div style="flex:1;height:22px;background:#1e1e1e;border-radius:4px;position:relative">
    <div style="position:absolute;top:3px;bottom:3px;left:{left}%;width:{width}%;border-radius:3px;background:{color};display:flex;align-items:center;padding:0 8px;font-size:0.62rem;color:white;font-weight:600;white-space:nowrap;overflow:hidden">{t['agent_nom']}</div>
  </div>
  <div style="width:100px;flex-shrink:0;margin-left:8px">{badge(t['statut'])}</div>
</div>"""

    header_html = """<div style="display:flex;gap:10px;margin-bottom:14px;font-size:0.65rem;color:#888">
  <div style="width:190px;flex-shrink:0"></div>
  <div style="flex:1;text-align:left">Avr 2026</div>
  <div style="flex:1;text-align:center">Mai 2026</div>
  <div style="flex:1;text-align:center">Juin 2026</div>
  <div style="flex:1;text-align:right">Juil–Août 2026</div>
</div>"""

    inner = header_html
    if acts_html:
        inner += f'<div style="font-size:0.7rem;color:#FF6B00;margin-bottom:8px;font-weight:600">ACTIVITÉS</div>{acts_html}'
    if taches_html:
        inner += f'<div style="font-size:0.7rem;color:#f59e0b;margin:14px 0 8px;font-weight:600">TÂCHES — SUIVI PAR AGENT</div>{taches_html}'
    if not acts_html and not taches_html:
        inner += '<p style="color:#888;font-size:0.82rem">Aucune donnée à afficher.</p>'

    st.markdown(card(f"📅 {gantt_title}", inner), unsafe_allow_html=True)
    st.markdown("""
<div style="display:flex;gap:10px;margin-top:10px;flex-wrap:wrap;font-size:0.7rem">
  <span style="padding:3px 10px;border-radius:20px;background:rgba(255,107,0,0.15);color:#FF6B00">● Activité en cours</span>
  <span style="padding:3px 10px;border-radius:20px;background:rgba(34,197,94,0.15);color:#22c55e">● Terminée</span>
  <span style="padding:3px 10px;border-radius:20px;background:rgba(59,130,246,0.15);color:#3b82f6">● Planifiée</span>
  <span style="padding:3px 10px;border-radius:20px;background:rgba(245,158,11,0.15);color:#f59e0b">● 👔 Chef de service</span>
  <span style="padding:3px 10px;border-radius:20px;background:rgba(167,139,250,0.15);color:#a78bfa">● ⚙️ Opérant</span>
  <span style="padding:3px 10px;border-radius:20px;background:rgba(107,114,128,0.15);color:#888">● Non démarrée</span>
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# PAGE PERFORMANCE
# ═══════════════════════════════════════════
def page_performance():
    role = st.session_state.role
    if role not in ['PDG', 'Directeur General']:
        st.warning("Accès réservé.")
        return
    conn = get_db()
    rows = conn.execute("""SELECT ag.prenom||' '||ag.nom as nom, ag.niveau_hierarchique,
        COUNT(t.id_tache) as total,
        SUM(CASE WHEN t.statut='terminee' THEN 1 ELSE 0 END) as terminees
        FROM Agent ag LEFT JOIN Tache t ON ag.id_agent=t.id_agent_assigne
        WHERE ag.niveau_hierarchique IN ('Chef de service','Operant')
        GROUP BY ag.id_agent""").fetchall()
    conn.close()

    items = ''.join(f"""
<div style="margin-bottom:16px">
  <div style="display:flex;justify-content:space-between;margin-bottom:5px">
    <span style="font-size:0.83rem;font-weight:500">{r['nom']} {badge(r['niveau_hierarchique'])}</span>
    <span style="font-size:0.83rem;color:#FF6B00;font-weight:700">{int((r['terminees'] or 0)/(r['total'] or 1)*100)}%</span>
  </div>
  <div style="height:8px;background:#333;border-radius:4px;overflow:hidden;margin-top:5px">
    <div style="height:100%;background:linear-gradient(90deg,#FF6B00,#FF8C00);border-radius:4px;width:{int((r['terminees'] or 0)/(r['total'] or 1)*100)}%"></div>
  </div>
  <div style="font-size:0.68rem;color:#888;margin-top:3px">{r['terminees'] or 0}/{r['total']} tâches terminées</div>
</div>""" for r in rows)

    st.markdown(card("📈 PERFORMANCE DES AGENTS",
        items or '<p style="color:#888">Aucune donnée.</p>'),
        unsafe_allow_html=True)

# ═══════════════════════════════════════════
# PAGE HISTORIQUE
# ═══════════════════════════════════════════
def page_historique():
    role = st.session_state.role
    uid = st.session_state.uid
    sid = st.session_state.id_service
    conn = get_db()

    if role in ['PDG', 'Directeur General']:
        rows = conn.execute("""SELECT h.*, t.nom_tache,
                                      ag_action.prenom||' '||ag_action.nom as nom_action,
                                      ag_assign.prenom||' '||ag_assign.nom as nom_assigne,
                                      ag_assign.niveau_hierarchique as niv_assigne
                               FROM Historique h
                               JOIN Tache t ON h.id_tache=t.id_tache
                               LEFT JOIN Agent ag_action ON h.id_agent_action=ag_action.id_agent
                               LEFT JOIN Agent ag_assign ON t.id_agent_assigne=ag_assign.id_agent
                               ORDER BY h.id_historique DESC""").fetchall()
    elif role == 'Chef de service':
        rows = conn.execute("""SELECT h.*, t.nom_tache,
                                      ag_action.prenom||' '||ag_action.nom as nom_action,
                                      ag_assign.prenom||' '||ag_assign.nom as nom_assigne,
                                      ag_assign.niveau_hierarchique as niv_assigne
                               FROM Historique h
                               JOIN Tache t ON h.id_tache=t.id_tache
                               JOIN Activite a ON t.id_activite=a.id_activite
                               LEFT JOIN Agent ag_action ON h.id_agent_action=ag_action.id_agent
                               LEFT JOIN Agent ag_assign ON t.id_agent_assigne=ag_assign.id_agent
                               WHERE a.id_service=? ORDER BY h.id_historique DESC""", (sid,)).fetchall()
    else:
        rows = conn.execute("""SELECT h.*, t.nom_tache,
                                      ag_action.prenom||' '||ag_action.nom as nom_action,
                                      ag_assign.prenom||' '||ag_assign.nom as nom_assigne,
                                      ag_assign.niveau_hierarchique as niv_assigne
                               FROM Historique h
                               JOIN Tache t ON h.id_tache=t.id_tache
                               LEFT JOIN Agent ag_action ON h.id_agent_action=ag_action.id_agent
                               LEFT JOIN Agent ag_assign ON t.id_agent_assigne=ag_assign.id_agent
                               WHERE t.id_agent_assigne=? ORDER BY h.id_historique DESC""", (uid,)).fetchall()
    conn.close()

    rows_html = ''.join(f"""<tr>
        <td style="color:#888;font-size:0.78rem;white-space:nowrap">{r['date_historique']}</td>
        <td>{badge(r['type_changement'])}</td>
        <td><b>{r['nom_tache']}</b></td>
        <td style="font-size:0.78rem;color:#888">{r['nom_action'] or '—'}</td>
        <td style="font-size:0.78rem">{r['nom_assigne'] or '—'} {badge(r['niv_assigne']) if r['niv_assigne'] else ''}</td>
        <td style="color:#888;font-size:0.75rem">{r['motif'] or '—'}</td>
    </tr>""" for r in rows)

    st.markdown(card("🕐 HISTORIQUE DES TÂCHES", f"""
<table style="width:100%;border-collapse:collapse;font-size:0.82rem">
  <thead><tr>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Date</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Type</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Tâche</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Fait par</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Assigné à</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Motif</th>
  </tr></thead>
  <tbody>{rows_html or '<tr><td colspan="6" style="color:#888;text-align:center;padding:20px">Aucun historique.</td></tr>'}</tbody>
</table>
"""), unsafe_allow_html=True)

# ═══════════════════════════════════════════
# PAGE GESTION AGENTS
# ═══════════════════════════════════════════
def page_gestion_agents():
    role = st.session_state.role
    uid = st.session_state.uid
    if role not in ['PDG', 'Directeur General']:
        st.warning("Accès réservé.")
        return
    conn = get_db()
    services = conn.execute("SELECT * FROM Service").fetchall()
    chefs = conn.execute("SELECT id_agent, prenom||' '||nom as nom_complet FROM Agent WHERE niveau_hierarchique='Chef de service' AND statut='actif'").fetchall()

    st.markdown("""<div class="nexus-card" style="border-top:3px solid #FF6B00;margin-bottom:20px">
<div class="nexus-card-title">➕ AJOUTER UN AGENT</div>""", unsafe_allow_html=True)

    with st.form("form_agent"):
        c1, c2 = st.columns(2)
        with c1:
            prenom = st.text_input("Prénom")
            mail = st.text_input("Mail (@nexus.sn)", placeholder="prenom.nom@nexus.sn")
            niveau = st.selectbox("Niveau hiérarchique", ["Operant","Chef de service","Directeur General"])
        with c2:
            nom_ag = st.text_input("Nom")
            mdp = st.text_input("Mot de passe temporaire")
            srv_names = [s['nom_service'] for s in services]
            srv_ids = [s['id_service'] for s in services]
            srv_choice = st.selectbox("Service", srv_names)

        chef_names = ["— Aucun chef direct —"] + [c['nom_complet'] for c in chefs]
        chef_ids = [None] + [c['id_agent'] for c in chefs]
        chef_choice = st.selectbox("Chef direct (optionnel)", chef_names)

        submitted = st.form_submit_button("➕ AJOUTER L'AGENT")
        if submitted:
            if not mail.strip().lower().endswith('@nexus.sn'):
                st.error("❌ Le mail doit se terminer par @nexus.sn")
            elif prenom.strip() and nom_ag.strip() and mdp.strip() and mail.strip():
                id_srv = srv_ids[srv_names.index(srv_choice)]
                id_chef = chef_ids[chef_names.index(chef_choice)]
                try:
                    conn.execute("""INSERT INTO Agent (nom, prenom, niveau_hierarchique, mail,
                                     statut, mot_de_passe, id_service, id_agent_chef)
                                    VALUES (?,?,?,?,'actif',?,?,?)""",
                                 (nom_ag.strip(), prenom.strip(), niveau, mail.strip().lower(), mdp.strip(), id_srv, id_chef))
                    conn.commit()
                    st.success(f"✅ Agent {prenom} {nom_ag} ajouté ! Mail : {mail} | MDP : {mdp}")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Erreur : {str(e)}")
            else:
                st.error("❌ Veuillez remplir tous les champs obligatoires.")
    st.markdown("</div>", unsafe_allow_html=True)

    agents = conn.execute("""SELECT ag.*, s.nom_service FROM Agent ag
                               LEFT JOIN Service s ON ag.id_service=s.id_service
                              ORDER BY ag.niveau_hierarchique, ag.nom""").fetchall()

    rows_html = ''.join(f"""<tr>
        <td><div style="display:flex;align-items:center;gap:8px">
          <div style="width:28px;height:28px;border-radius:50%;background:linear-gradient(135deg,#FF6B00,#FF8C00);
              display:flex;align-items:center;justify-content:center;font-weight:700;font-size:0.65rem;
              color:white;flex-shrink:0;min-width:28px;text-align:center;line-height:28px">
            {r['prenom'][0]}{r['nom'][0]}</div>
          <div>
            <div style="font-size:0.82rem;font-weight:600">{r['prenom']} {r['nom']}</div>
            <div style="font-size:0.65rem;color:#888">{r['mail'] or '—'}</div>
          </div>
        </div></td>
        <td>{badge(r['niveau_hierarchique'])}</td>
        <td style="color:#888">{r['nom_service'] or '—'}</td>
        <td>{badge(r['statut'])}</td>
        <td style="color:#888;font-size:0.75rem">{'(vous)' if r['id_agent']==uid else '—'}</td>
    </tr>""" for r in agents)

    st.markdown(card("👥 LISTE DES AGENTS", f"""
<table style="width:100%;border-collapse:collapse;font-size:0.82rem">
  <thead><tr>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Agent</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Niveau</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Service</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Statut</th>
    <th style="color:#666;font-size:0.62rem;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid #333;text-align:left">Note</th>
  </tr></thead>
  <tbody>{rows_html}</tbody>
</table>
"""), unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<div style="font-size:0.75rem;color:#888;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px">Activer / Désactiver un agent</div>', unsafe_allow_html=True)
    agent_noms = [f"{a['prenom']} {a['nom']} ({a['statut']})" for a in agents if a['id_agent'] != uid]
    agent_ids = [a['id_agent'] for a in agents if a['id_agent'] != uid]
    agent_statuts = [a['statut'] for a in agents if a['id_agent'] != uid]

    if agent_noms:
        col1, col2 = st.columns([3, 1])
        with col1:
            chosen = st.selectbox("Sélectionner un agent", agent_noms, key="toggle_agent")
        with col2:
            idx = agent_noms.index(chosen)
            current_statut = agent_statuts[idx]
            btn_label = "✅ Réactiver" if current_statut == 'inactif' else "🚫 Désactiver"
            if st.button(btn_label, key="btn_toggle"):
                new_statut = 'actif' if current_statut == 'inactif' else 'inactif'
                conn.execute("UPDATE Agent SET statut=? WHERE id_agent=?", (new_statut, agent_ids[idx]))
                conn.commit()
                st.success(f"✅ Agent {btn_label.split()[-1]}.")
                st.rerun()
    conn.close()

# ═══════════════════════════════════════════
# ROUTER PRINCIPAL
# ═══════════════════════════════════════════
inject_css()

if not st.session_state.logged_in:
    page_login()
else:
    render_sidebar()
    page = st.session_state.page
    page_titles = {
        "dashboard": "Tableau de bord",
        "activites": "Activités",
        "taches": "Tâches",
        "agents": "Agents",
        "gestion_agents": "Gestion des agents",
        "services": "Services",
        "creer_service": "Créer un service",
        "gantt": "Diagramme de Gantt",
        "performance": "Performance",
        "historique": "Historique",
        "notifications": "Notifications",
        "boite": "Boîte à idées",
        "signalements": "Signalements",
        "avis": "Avis",
    }
    st.markdown(f"""
<div style="background:#141414;border-bottom:1px solid #333;padding:0 0 16px 0;margin-bottom:20px">
  <h1 style="font-family:'Bebas Neue',sans-serif;font-size:1.8rem;letter-spacing:3px;color:#f5f5f5;margin:0">
    {page_titles.get(page, page.upper())}
  </h1>
</div>
""", unsafe_allow_html=True)

    pages = {
        "dashboard": page_dashboard,
        "activites": page_activites,
        "taches": page_taches,
        "agents": page_agents,
        "gestion_agents": page_gestion_agents,
        "services": page_services,
        "creer_service": page_creer_service,
        "gantt": page_gantt,
        "performance": page_performance,
        "historique": page_historique,
        "notifications": page_notifications,
        "boite": page_boite,
        "signalements": page_signalements,
        "avis": page_avis,
    }
    if page in pages:
        pages[page]()
