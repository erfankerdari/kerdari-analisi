import io

import base64

import json
import os
import smtplib
import ssl
from datetime import datetime
from email.message import EmailMessage

import pandas as pd
import streamlit as st

# ==========================================
# CONFIGURAZIONE SISTEMA & SECRETS
# ==========================================
PROFILES_FILE = "clients_db.json"
SUBMISSIONS_DIR = "submissions"
os.makedirs(SUBMISSIONS_DIR, exist_ok=True)


def get_secret(key: str, default: str = "") -> str:
    """Read from Streamlit Secrets first, then environment variables."""
    try:
        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass
    return os.getenv(key, default).strip()


ANALYST_PASSWORD = get_secret("ANALYST_PASSWORD", "")
GMAIL_SENDER = get_secret("GMAIL_SENDER", "kerdari.analisi@gmail.com")
GMAIL_APP_PASSWORD = get_secret("GMAIL_APP_PASSWORD", "").replace(" ", "")
NOTIFY_EMAIL = get_secret("NOTIFY_EMAIL", GMAIL_SENDER)

st.set_page_config(
    page_title="Kerdari Analisi | Portale FP&A Hospitality",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ==========================================
# STILE EXECUTIVE + HERO VIDEO
# ==========================================
st.markdown(
    """
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display: none;}
    header {visibility: hidden;}
    .block-container {padding-top: 1rem; max-width: 1120px;}

    .video-hero {
        position: relative;
        width: 100%;
        height: 76vh;
        min-height: 460px;
        border-radius: 14px;
        overflow: hidden;
        margin-bottom: 28px;
        box-shadow: 0 12px 32px rgba(0,0,0,0.26);
        display: flex;
        align-items: center;
        justify-content: center;
        text-align: center;
    }
    .video-hero video {
        position: absolute;
        top: 50%;
        left: 50%;
        min-width: 100%;
        min-height: 100%;
        width: auto;
        height: auto;
        transform: translate(-50%, -50%);
        object-fit: cover;
        z-index: 1;
    }
    .video-overlay {
        position: absolute;
        inset: 0;
        background: linear-gradient(180deg, rgba(20, 10, 14, 0.48) 0%, rgba(91, 25, 41, 0.78) 100%);
        z-index: 2;
    }
    .hero-content {
        position: relative;
        z-index: 3;
        color: #ffffff;
        padding: 0 24px;
        max-width: 800px;
    }
    .hero-content .eyebrow {
        letter-spacing: 3px;
        text-transform: uppercase;
        font-size: 12px;
        color: #f3d5b5;
        margin-bottom: 12px;
        font-weight: 600;
    }
    .hero-content h1 {
        margin: 0;
        font-size: 42px;
        font-weight: 700;
        color: #ffffff;
        line-height: 1.15;
    }
    .hero-content p {
        margin: 18px auto 0;
        font-size: 17px;
        opacity: 0.95;
        line-height: 1.6;
        max-width: 650px;
    }
    .scroll-cue {
        margin-top: 28px;
        display: inline-block;
        padding: 10px 22px;
        border: 1px solid rgba(255,255,255,0.65);
        border-radius: 30px;
        font-size: 13px;
        letter-spacing: 1px;
        color: #ffffff;
        background: rgba(255,255,255,0.12);
    }

    .steps-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
        gap: 16px;
        margin: 10px 0 26px;
    }
    .step-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-top: 4px solid #5b1929;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
    }
    .step-num {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        color: #5b1929;
        margin-bottom: 6px;
    }
    .step-title {
        font-size: 16px;
        font-weight: 700;
        color: #0f172a;
        margin-bottom: 6px;
    }
    .step-desc {
        font-size: 13.5px;
        color: #475569;
        line-height: 1.5;
    }

    .trust-bar {
        display: flex;
        flex-wrap: wrap;
        gap: 14px;
        justify-content: space-between;
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 14px 20px;
        margin: 14px 0 28px;
        font-size: 13px;
        color: #334155;
    }
    .trust-item strong { color: #5b1929; }

    .sample-box {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.06);
        margin-bottom: 24px;
    }
    .sample-header {
        background: #5b1929;
        color: #ffffff;
        padding: 16px 24px;
    }
    .sample-header h3 { margin: 0; font-size: 17px; color: #ffffff; }
    .sample-header p { margin: 4px 0 0; font-size: 12.5px; opacity: 0.88; }
    .sample-kpis {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
        gap: 12px;
        padding: 18px 24px 8px;
    }
    .sample-kpi {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 12px 14px;
    }
    .sample-kpi .lbl { font-size: 11px; color: #64748b; text-transform: uppercase; font-weight: 700; }
    .sample-kpi .v { font-size: 20px; font-weight: 700; color: #0f172a; margin-top: 4px; }
    .sample-kpi .s { font-size: 11.5px; color: #475569; margin-top: 2px; }
    .sample-table-wrap { padding: 10px 24px 20px; overflow-x: auto; }
    .sample-table { width: 100%; border-collapse: collapse; font-size: 13px; }
    .sample-table th { background: #f1f5f9; text-align: left; padding: 8px 10px; color: #334155; }
    .sample-table td { padding: 8px 10px; border-bottom: 1px solid #e2e8f0; color: #1e293b; }
    .sample-note {
        background: #ecfdf5;
        border-left: 4px solid #059669;
        padding: 12px 16px;
        border-radius: 6px;
        margin-top: 12px;
        font-size: 13px;
        color: #064e3b;
        line-height: 1.5;
    }

    .thank-you-box {
        background-color: #ecfdf5;
        border: 1px solid #10b981;
        border-radius: 10px;
        padding: 28px;
        color: #064e3b;
        margin-top: 10px;
    }

    .suite-heading {
        margin: 28px 0 6px;
        font-size: 20px;
        font-weight: 700;
        color: #0f172a;
    }
    .suite-sub {
        margin: 0 0 16px;
        font-size: 14px;
        color: #475569;
    }
    .suite-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(270px, 1fr));
        gap: 16px;
        margin-bottom: 24px;
    }
    .suite-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 2px 12px rgba(15, 23, 42, 0.05);
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .suite-card.featured {
        border: 1.5px solid #5b1929;
        background: linear-gradient(180deg, #fffafa 0%, #ffffff 100%);
    }
    .suite-badge {
        display: inline-block;
        font-size: 10.5px;
        font-weight: 700;
        letter-spacing: 1.2px;
        text-transform: uppercase;
        padding: 4px 9px;
        border-radius: 20px;
        background: #f1f5f9;
        color: #334155;
        margin-bottom: 10px;
        width: fit-content;
    }
    .suite-card.featured .suite-badge {
        background: #5b1929;
        color: #ffffff;
    }
    .suite-card h4 {
        margin: 0 0 8px;
        font-size: 16px;
        color: #0f172a;
    }
    .suite-card p {
        margin: 0 0 12px;
        font-size: 13px;
        color: #475569;
        line-height: 1.5;
    }
    .suite-card ul {
        margin: 0;
        padding-left: 18px;
        font-size: 12.8px;
        color: #334155;
        line-height: 1.65;
    }
    .corp-footer {
        margin-top: 40px;
        padding: 22px 26px;
        background: #0f172a;
        color: #cbd5e1;
        border-radius: 12px;
        font-size: 13px;
        line-height: 1.65;
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        gap: 16px;
    }
    .corp-footer strong { color: #ffffff; }
    .corp-footer .tag {
        color: #f3d5b5;
        font-size: 11px;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        font-weight: 700;
        margin-bottom: 4px;
    }
    .founder-card {
        display: flex;
        flex-wrap: wrap;
        gap: 20px;
        align-items: center;
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-left: 4px solid #5b1929;
        border-radius: 12px;
        padding: 20px 24px;
        margin: 18px 0 24px;
        box-shadow: 0 2px 12px rgba(15, 23, 42, 0.05);
    }
    .founder-avatar {
        width: 68px;
        height: 68px;
        border-radius: 50%;
        background: linear-gradient(135deg, #43111e 0%, #5b1929 100%);
        color: #f3d5b5;
        font-size: 24px;
        font-weight: 700;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        letter-spacing: 1px;
    }
    .founder-info { flex: 1; min-width: 240px; }
    .founder-info .f-tag {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        color: #5b1929;
        margin-bottom: 4px;
    }
    .founder-info h4 { margin: 0 0 6px; font-size: 17px; color: #0f172a; }
    .founder-info p { margin: 0; font-size: 13.5px; color: #475569; line-height: 1.55; }
    .top-brand {
        font-size: 16px;
        font-weight: 800;
        letter-spacing: 1.6px;
        color: #5b1929;
        text-transform: uppercase;
        padding-top: 6px;
    }
    .top-brand span {
        font-size: 11px;
        font-weight: 600;
        color: #64748b;
        letter-spacing: 0.8px;
        margin-left: 8px;
        text-transform: none;
    }
    .founder-photo {
        width: 116px;
        height: 116px;
        border-radius: 50%;
        object-fit: cover;
        border: 3px solid #5b1929;
        box-shadow: 0 4px 14px rgba(91, 25, 41, 0.22);
        flex-shrink: 0;
    }
    .story-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
        gap: 16px;
        margin: 18px 0 26px;
    }
    .story-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-top: 3px solid #5b1929;
        border-radius: 10px;
        padding: 18px 20px;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
    }
    .story-card h4 { margin: 0 0 6px; font-size: 15px; color: #0f172a; }
    .story-card p { margin: 0; font-size: 13px; color: #475569; line-height: 1.55; }
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        background-color: #f8fafc !important;
        color: #1e293b !important;
    }
    .stButton button[kind="primary"] p {
        color: #ffffff !important;
    }
    .stButton button[kind="secondary"] p {
        color: #1e293b !important;
    }
    .hero-content h1, .hero-content p, .hero-content .scroll-cue,
    .sample-header h3, .sample-header p,
    .corp-footer, .corp-footer strong, .corp-footer div {
        color: #ffffff !important;
    }
    .hero-content .eyebrow, .corp-footer .tag {
        color: #f3d5b5 !important;
    }
    .story-panel {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 24px 28px;
        margin: 16px 0 22px;
        box-shadow: 0 2px 12px rgba(15, 23, 42, 0.06);
    }
    .story-panel h3 {
        margin: 0 0 10px;
        font-size: 20px;
        font-weight: 700;
        color: #5b1929 !important;
    }
    .story-panel p {
        margin: 0;
        font-size: 14.5px;
        line-height: 1.7;
        color: #334155 !important;
    }
</style>
""",
    unsafe_allow_html=True,
)


# ==========================================
# PERSISTENZA LOCALE + BACKUP EMAIL ISTANTANEO
# ==========================================
def load_profiles() -> dict:
    if os.path.exists(PROFILES_FILE):
        with open(PROFILES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_profiles(data: dict) -> None:
    with open(PROFILES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def get_founder_avatar_html() -> str:
    photo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "founder.jpg")
    if os.path.exists(photo_path):
        with open(photo_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        return f'<img src="data:image/jpeg;base64,{b64}" class="founder-photo" alt="Erfan Kerdari">'
    return '<div class="founder-avatar">EK</div>'


def send_submission_backup_email(
    meta_data: dict,
    file_bytes: bytes | None = None,
    original_filename: str = "",
) -> tuple[bool, str]:
    """
    Immediately emails the client registration + uploaded PMS file to the analyst
    so no data is ever lost if Streamlit Cloud restarts its ephemeral filesystem.
    """
    if not GMAIL_APP_PASSWORD or GMAIL_APP_PASSWORD.lower() == "xxxxxxxxxxxxxxxx":
        return False, "GMAIL_APP_PASSWORD non configurata in Streamlit Secrets."

    hotel = meta_data.get("hotel_name", "Struttura")
    code = meta_data.get("access_code", "N/A")
    action_label = "NUOVO INVIO PMS" if file_bytes else "NUOVA REGISTRAZIONE"

    msg = EmailMessage()
    msg["From"] = f"Portale Kerdari Analisi <{GMAIL_SENDER}>"
    msg["To"] = NOTIFY_EMAIL
    msg["Subject"] = f"[{action_label}] {hotel} ({code})"

    extra_details = []
    if meta_data.get("usali_info"):
        u = meta_data["usali_info"]
        extra_details.append(
            f"\nDettagli Conto Economico (USALI):\n"
            f"  Reparti attivi      : {', '.join(u.get('departments') or []) or 'Non indicati'}\n"
            f"  Collaboratori       : {u.get('staff_size')}\n"
            f"  Frequenza desiderata: {u.get('frequency')}\n"
        )
    if meta_data.get("cashflow_info"):
        cf = meta_data["cashflow_info"]
        extra_details.append(
            f"\nDettagli Cash Flow & Budget:\n"
            f"  Apertura            : {cf.get('seasonality')}\n"
            f"  Orizzonte           : {cf.get('horizon')}\n"
            f"  Obiettivi           : {', '.join(cf.get('goals') or []) or 'Non indicati'}\n"
            f"  Note direzione      : {cf.get('notes') or 'Nessuna'}\n"
        )

    body = (
        f"Nuova attività sul Portale Clienti Kerdari Analisi\n"
        f"==================================================\n"
        f"Tipo          : {action_label}\n"
        f"Struttura     : {hotel}\n"
        f"Codice        : {code}\n"
        f"Camere        : {meta_data.get('total_rooms')}\n"
        f"Email cliente : {meta_data.get('email') or 'Non indicata'}\n"
        f"WhatsApp      : {meta_data.get('whatsapp') or 'Non indicato'}\n"
        f"Moduli richiesti: {', '.join(meta_data.get('modules_of_interest') or []) or 'Controllo Operativo Settimanale'}\n"
        f"File caricato : {original_filename or 'Nessun file allegato'}\n\n"
        f"Parametri Costi Operativi:\n"
        f"  Costi fissi settimanali : €{meta_data.get('weekly_fixed')}\n"
        f"  Pulizia cambio camera   : €{meta_data.get('turnover_cost')}\n"
        f"  Riassetto giornaliero   : €{meta_data.get('stayover_cost')}\n"
        f"  Colazione + utenze      : €{meta_data.get('breakfast_util')}\n"
        f"  Commissione POS (%)     : {meta_data.get('card_fee_pct')}%\n"
        f"{''.join(extra_details)}\n"
        f"JSON completo (backup):\n"
        f"{json.dumps(meta_data, indent=2, ensure_ascii=False)}\n"
    )
    msg.set_content(body, subtype="plain", charset="utf-8")

    if file_bytes and original_filename:
        ext = os.path.splitext(original_filename)[1].lower()
        if ext in {".xlsx", ".xls"}:
            maintype, subtype = (
                "application",
                "vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        elif ext == ".pdf":
            maintype, subtype = "application", "pdf"
        else:
            maintype, subtype = "text", "csv"
        msg.add_attachment(
            file_bytes,
            maintype=maintype,
            subtype=subtype,
            filename=original_filename,
        )

    try:
        ctx = ssl.create_default_context()
        with smtplib.SMTP_SSL(
            "smtp.gmail.com", 465, local_hostname="localhost", context=ctx, timeout=15
        ) as server:
            server.ehlo()
            server.user = GMAIL_SENDER
            server.password = GMAIL_APP_PASSWORD
            server.auth("LOGIN", server.auth_login, initial_response_ok=False)
            server.send_message(msg)
        return True, "Backup email inviata."
    except Exception as exc:
        return False, str(exc)


def read_pms_dataframe(file_obj_or_path, filename: str) -> pd.DataFrame:
    ext = os.path.splitext(filename)[1].lower()
    if ext in {".xlsx", ".xls"}:
        return pd.read_excel(file_obj_or_path)
    # Try standard UTF-8 comma first, then Italian semicolon CSV
    try:
        df = pd.read_csv(file_obj_or_path)
        if len(df.columns) == 1:
            if hasattr(file_obj_or_path, "seek"):
                file_obj_or_path.seek(0)
            df = pd.read_csv(file_obj_or_path, sep=";")
        return df
    except UnicodeDecodeError:
        if hasattr(file_obj_or_path, "seek"):
            file_obj_or_path.seek(0)
        return pd.read_csv(file_obj_or_path, encoding="latin-1", sep=None, engine="python")


SAMPLE_CSV_TEMPLATE = """Reservation_ID,Status,Check_In,Nights,Rooms,Guests,Channel,Gross_Room_EUR,Commission_EUR
RES-001,Checked-Out,2026-11-30,2,1,2,Direct,230.00,0.00
RES-002,Checked-Out,2026-12-01,1,1,2,Booking.com,115.00,20.70
RES-003,Checked-Out,2026-12-02,3,1,2,Direct,345.00,0.00
RES-004,Checked-Out,2026-12-04,1,1,1,Expedia,98.00,17.64
"""

profiles = load_profiles()
is_admin_mode = st.query_params.get("admin") == "true"
is_privacy_mode = st.query_params.get("privacy") == "true"

if "active_page" not in st.session_state:
    st.session_state["active_page"] = "portal"

if not is_admin_mode and not is_privacy_mode:
    nav_brand, nav_btn1, nav_btn2 = st.columns([5, 1.8, 1.5])
    with nav_brand:
        st.markdown(
            '<div class="top-brand">KERDARI ANALISI <span>Siena &bull; Hospitality FP&amp;A</span></div>',
            unsafe_allow_html=True,
        )
    with nav_btn1:
        if st.button(
            "📊 Portale & Servizi",
            type="primary" if st.session_state["active_page"] == "portal" else "secondary",
            use_container_width=True,
            key="nav_portal",
        ):
            st.session_state["active_page"] = "portal"
            st.rerun()
    with nav_btn2:
        if st.button(
            "👤 Chi Siamo",
            type="primary" if st.session_state["active_page"] == "about" else "secondary",
            use_container_width=True,
            key="nav_about",
        ):
            st.session_state["active_page"] = "about"
            st.rerun()

# ==========================================
# HERO VIDEO FULL-SCREEN DI BENVENUTO
# ==========================================
if is_admin_mode or st.session_state["active_page"] == "portal":
    st.markdown(
        """
<div class="video-hero">
    <video autoplay muted loop playsinline poster="https://images.unsplash.com/photo-1518098268026-4e89f1a2cd8e?auto=format&fit=crop&w=1600&q=80">
        <source src="https://videos.pexels.com/video-files/4124024/4124024-hd_1920_1080_25fps.mp4" type="video/mp4">
    </video>
    <div class="video-overlay"></div>
    <div class="hero-content">
        <div class="eyebrow">Toscana • Controllo di Gestione & FP&amp;A Hospitality</div>
        <h1>Kerdari Analisi</h1>
        <p>Controllo margini netti per camera, impatto commissioni OTA e copertura costi fissi per hotel indipendenti e agriturismi boutique. Carica l'export del tuo PMS e ricevi il report con commento operativo entro 24 ore.</p>
        <div class="scroll-cue">↓ Scopri l'esempio di report o accedi al portale</div>
    </div>
</div>
""",
        unsafe_allow_html=True,
    )


# ==============================================================================
# MODALITÀ 1: AREA ANALISTA RISERVATA (Solo via ?admin=true)
# ==============================================================================
if is_privacy_mode:
    st.markdown(
        """
<div class="story-panel">
  <h3>Informativa sul Trattamento dei Dati Personali (Art. 14 GDPR)</h3>
  <p><strong>Titolare del trattamento:</strong> Erfan Kerdari &ndash; Kerdari Analisi, Strada dei Tufi 3, 53100 Siena (SI), Italia.<br>
  <strong>Contatto diretto:</strong> kerdari.analisi@gmail.com | Tel: +39 351 507 1573</p>
  <br>
  <p><strong>Origine e categorie dei dati:</strong> Gli indirizzi email e i recapiti aziendali contattati per proposte di collaborazione B2B provengono da fonti pubbliche (siti web istituzionali di hotel, agriturismi e studi professionali).</p>
  <br>
  <p><strong>Finalit&agrave; e base giuridica:</strong> I dati sono trattati esclusivamente per l&rsquo;invio di comunicazioni informative B2B relative a servizi di controllo di gestione per l&rsquo;hospitality, sulla base del legittimo interesse del Titolare (art. 6, par. 1, lett. f GDPR).</p>
  <br>
  <p><strong>Conservazione:</strong> I dati di contatto non seguiti da interazione o risposta sono conservati per un massimo di <strong>12 mesi</strong>. In caso di richiesta di opposizione (&ldquo;STOP&rdquo;), il solo indirizzo email viene mantenuto in una lista permanente di soppressione al solo scopo di evitare futuri invii indesiderati.</p>
  <br>
  <p><strong>Diritti dell&rsquo;interessato e reclamo:</strong> In ogni momento &egrave; possibile esercitare i diritti di accesso, rettifica, cancellazione, limitazione e opposizione (artt. 15&ndash;21 GDPR) scrivendo a <strong>kerdari.analisi@gmail.com</strong> oppure rispondendo <strong>STOP</strong> a qualsiasi email. &Egrave; inoltre possibile proporre reclamo al <strong>Garante per la protezione dei dati personali</strong> (<a href="https://www.garanteprivacy.it" target="_blank">www.garanteprivacy.it</a>).</p>
</div>
""",
        unsafe_allow_html=True,
    )
    st.stop()

if is_admin_mode:
    st.subheader("🔒 Area Analista Riservata — Kerdari Analisi")

    if not ANALYST_PASSWORD:
        st.warning(
            "Password analista non configurata. Imposta `ANALYST_PASSWORD` in "
            "Streamlit Cloud → Settings → Secrets (oppure in `.streamlit/secrets.toml`)."
        )
    else:
        pwd = st.text_input("Inserisci password analista:", type="password")

        if pwd == ANALYST_PASSWORD:
            st.markdown("### 1. Sorgente Dati Cliente")
            source_mode = st.radio(
                "Scegli come caricare il file del cliente:",
                ["📁 Invii salvati sul server", "📤 Carica file manualmente (da backup Email / PMS)"],
                horizontal=True,
            )

            df_raw = None
            meta = None

            if source_mode.startswith("📁"):
                meta_files = sorted(
                    [f for f in os.listdir(SUBMISSIONS_DIR) if f.endswith("_meta.json")],
                    reverse=True,
                )
                if not meta_files:
                    st.info(
                        "Nessun invio locale trovato (su Streamlit Cloud i file locali si azzerano al riavvio — "
                        "usa l'opzione 'Carica file manualmente' con l'allegato ricevuto via email)."
                    )
                else:
                    selected_meta = st.selectbox("Seleziona invio cliente:", meta_files)
                    with open(os.path.join(SUBMISSIONS_DIR, selected_meta), "r", encoding="utf-8") as f:
                        meta = json.load(f)
                    file_path = os.path.join(SUBMISSIONS_DIR, meta["csv_filename"])
                    if os.path.exists(file_path):
                        df_raw = read_pms_dataframe(file_path, meta["csv_filename"])
            else:
                man_file = st.file_uploader(
                    "Carica il file CSV o Excel ricevuto via email dal cliente",
                    type=["csv", "xlsx", "xls"],
                    key="admin_manual_upload",
                )
                mc1, mc2, mc3 = st.columns(3)
                m_hotel = mc1.text_input("Nome Struttura", value="Hotel Porta Camollia")
                m_rooms = mc2.number_input("Totale Camere", 1, 300, 28)
                m_fixed = mc3.number_input("Costi Fissi Settimanali (€)", 500, 50000, 4500, step=100)
                mv1, mv2, mv3, mv4 = st.columns(4)
                m_turn = mv1.number_input("Pulizia Cambio (€)", 0.0, 100.0, 18.0, step=0.5)
                m_stay = mv2.number_input("Riassetto (€)", 0.0, 50.0, 4.5, step=0.5)
                m_bfast = mv3.number_input("Colazione+Utenze (€)", 0.0, 50.0, 6.5, step=0.5)
                m_pos = mv4.number_input("POS (%)", 0.0, 5.0, 1.5, step=0.1)

                if man_file is not None:
                    df_raw = read_pms_dataframe(man_file, man_file.name)
                    meta = {
                        "hotel_name": m_hotel,
                        "total_rooms": int(m_rooms),
                        "weekly_fixed": float(m_fixed),
                        "turnover_cost": float(m_turn),
                        "stayover_cost": float(m_stay),
                        "breakfast_util": float(m_bfast),
                        "card_fee_pct": float(m_pos),
                        "email": "",
                        "whatsapp": "",
                    }

            if df_raw is not None and meta is not None:
                required_cols = [
                    "Check_In",
                    "Nights",
                    "Rooms",
                    "Guests",
                    "Channel",
                    "Gross_Room_EUR",
                    "Commission_EUR",
                ]
                missing = [c for c in required_cols if c not in df_raw.columns]

                if missing:
                    st.warning(
                        f"Colonne PMS personalizzate rilevate (mancano: {', '.join(missing)}). "
                        "Mappa le colonne del gestionale qui sotto:"
                    )
                    cols_list = list(df_raw.columns)
                    with st.expander("🔧 Mappatura Colonne PMS", expanded=True):
                        map_cols = {}
                        c_a, c_b = st.columns(2)
                        for i, req in enumerate(required_cols):
                            target_col = c_a if i % 2 == 0 else c_b
                            map_cols[req] = target_col.selectbox(
                                f"Colonna per `{req}`", cols_list, key=f"map_{req}"
                            )
                        status_col = st.selectbox(
                            "Colonna Status (opzionale)", ["(Nessuna — usa tutte le righe)"] + cols_list
                        )
                        res_col = st.selectbox(
                            "Colonna ID Prenotazione (opzionale)", ["(Auto-genera)"] + cols_list
                        )

                    df = pd.DataFrame()
                    for req, src in map_cols.items():
                        df[req] = df_raw[src]
                    df["Status"] = (
                        df_raw[status_col] if status_col in df_raw.columns else "Checked-Out"
                    )
                    df["Reservation_ID"] = (
                        df_raw[res_col] if res_col in df_raw.columns else range(1, len(df_raw) + 1)
                    )
                else:
                    df = df_raw.copy()
                    if "Status" not in df.columns:
                        df["Status"] = "Checked-Out"
                    if "Reservation_ID" not in df.columns:
                        df["Reservation_ID"] = range(1, len(df) + 1)

                df_active = df[
                    df["Status"].astype(str).str.lower().isin(["checked-out", "confirmed", "ok", "confermata", "chiusa"])
                ].copy()
                if df_active.empty:
                    df_active = df.copy()

                for num_col in ["Nights", "Rooms", "Guests", "Gross_Room_EUR", "Commission_EUR"]:
                    df_active[num_col] = pd.to_numeric(df_active[num_col], errors="coerce").fillna(0)

                df_active["Check_In_Dt"] = pd.to_datetime(df_active["Check_In"], errors="coerce")
                valid_dates = df_active["Check_In_Dt"].dropna()
                if not valid_dates.empty:
                    span_days = max(1, (valid_dates.max() - valid_dates.min()).days + 1)
                    period_days = 7 if span_days <= 8 else 14
                    period_label = (
                        f"{valid_dates.min().strftime('%d/%m/%Y')} - "
                        f"{valid_dates.max().strftime('%d/%m/%Y')} ({period_days}gg)"
                    )
                else:
                    period_days = 7
                    period_label = "Periodo Analizzato (7gg)"

                df_active["Channel_Group"] = df_active["Channel"].astype(str).apply(
                    lambda x: "OTA (Booking/Expedia)"
                    if any(k in x.lower() for k in ("booking", "expedia", "airbnb", "ota", "agoda"))
                    else "Direct (Web/Phone/Corp)"
                )
                df_active["Room_Nights"] = (df_active["Nights"] * df_active["Rooms"]).clip(lower=1)
                df_active["Guest_Nights"] = df_active["Nights"] * df_active["Guests"]
                df_active["Net_Revenue"] = df_active["Gross_Room_EUR"] / 1.10
                df_active["Cleaning_Cost"] = (df_active["Rooms"] * meta["turnover_cost"]) + (
                    df_active["Rooms"] * (df_active["Nights"] - 1).clip(lower=0) * meta["stayover_cost"]
                )
                df_active["Guest_Var_Cost"] = df_active["Guest_Nights"] * meta["breakfast_util"]
                df_active["Card_Fee"] = df_active["Gross_Room_EUR"] * (meta["card_fee_pct"] / 100)
                df_active["Total_Var_Cost"] = (
                    df_active["Commission_EUR"]
                    + df_active["Cleaning_Cost"]
                    + df_active["Guest_Var_Cost"]
                    + df_active["Card_Fee"]
                )
                df_active["Contribution_Margin"] = df_active["Net_Revenue"] - df_active["Total_Var_Cost"]
                df_active["Margin_Per_Room_Night"] = df_active["Contribution_Margin"] / df_active["Room_Nights"]

                avail_nights = max(1, meta["total_rooms"] * period_days)
                sold_nights = int(df_active["Room_Nights"].sum())
                occ_pct = (sold_nights / avail_nights) * 100
                gross_rev = df_active["Gross_Room_EUR"].sum()
                net_rev = df_active["Net_Revenue"].sum()
                adr = gross_rev / max(1, sold_nights)
                revpar = gross_rev / avail_nights
                total_ota = df_active["Commission_EUR"].sum()
                total_contrib = df_active["Contribution_Margin"].sum()
                period_fixed = meta["weekly_fixed"] * (period_days / 7)
                net_op_result = total_contrib - period_fixed

                one_n_ota = df_active[
                    (df_active["Nights"] == 1) & (df_active["Channel_Group"].str.startswith("OTA"))
                ]
                multi_dir = df_active[
                    (df_active["Nights"] >= 2) & (df_active["Channel_Group"].str.startswith("Direct"))
                ]
                avg_1n_ota = one_n_ota["Margin_Per_Room_Night"].mean() if not one_n_ota.empty else 0.0
                avg_multi_dir = multi_dir["Margin_Per_Room_Night"].mean() if not multi_dir.empty else 0.0

                ch_summary = (
                    df_active.groupby("Channel_Group")
                    .agg(
                        Prenotazioni=("Reservation_ID", "count"),
                        Camere_Notte=("Room_Nights", "sum"),
                        Ricavo_Lordo=("Gross_Room_EUR", "sum"),
                        Commissioni_OTA=("Commission_EUR", "sum"),
                        Margine_Contribuzione=("Contribution_Margin", "sum"),
                    )
                    .reset_index()
                )
                ch_summary["Utile_Netto_Notte"] = (
                    ch_summary["Margine_Contribuzione"] / ch_summary["Camere_Notte"].clip(lower=1)
                )

                st.info(
                    f"**Struttura:** {meta['hotel_name']} ({meta['total_rooms']} camere) | **Periodo:** {period_label}\n\n"
                    f"**Consegna richiesta:** Email: {meta.get('email') or 'No'} | WhatsApp: {meta.get('whatsapp') or 'No'}"
                )

                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Occupazione & ADR", f"{occ_pct:.1f}%", f"ADR €{adr:.2f} | RevPAR €{revpar:.2f}")
                m2.metric("Ricavi Netti (ex IVA)", f"€{net_rev:,.0f}", f"Lordo: €{gross_rev:,.0f}")
                m3.metric("Margine Contribuzione", f"€{total_contrib:,.0f}", f"OTA: -€{total_ota:,.0f}")
                m4.metric("Risultato Operativo", f"€{net_op_result:,.0f}", f"Fissi: €{period_fixed:,.0f}")

                st.dataframe(
                    ch_summary.style.format(
                        {
                            "Ricavo_Lordo": "€{:,.2f}",
                            "Commissioni_OTA": "-€{:,.2f}",
                            "Margine_Contribuzione": "€{:,.2f}",
                            "Utile_Netto_Notte": "€{:,.2f}",
                        }
                    ),
                    width="stretch",
                )

                st.markdown("### ✍️ Commento Strategico (Personalizzabile)")
                default_comment = (
                    f"Nel periodo {period_label}, {meta['hotel_name']} ha registrato un'occupazione del {occ_pct:.1f}% "
                    f"generando €{total_contrib:,.0f} di margine di contribuzione (a fronte di €{period_fixed:,.0f} di costi fissi). "
                    f"Le camere OTA da 1 notte lasciano €{avg_1n_ota:.2f}/notte contro €{avg_multi_dir:.2f}/notte dei soggiorni diretti 2+ notti. "
                    f"Azione consigliata: applicare un supplemento di +€10/+€12 sui soggiorni 1 notte OTA e incentivare la prenotazione diretta."
                )
                analyst_comment = st.text_area("Scrivi o modifica la tua osservazione:", value=default_comment, height=140)

                rows_html = ""
                for _, r in ch_summary.iterrows():
                    rows_html += f"""
                <tr>
                    <td><strong>{r['Channel_Group']}</strong></td>
                    <td>{int(r['Prenotazioni'])}</td>
                    <td>{int(r['Camere_Notte'])}</td>
                    <td>€{r['Ricavo_Lordo']:,.2f}</td>
                    <td>-€{r['Commissioni_OTA']:,.2f}</td>
                    <td>€{r['Margine_Contribuzione']:,.2f}</td>
                    <td><strong>€{r['Utile_Netto_Notte']:.2f}</strong></td>
                </tr>"""

                status_color = "#dc2626" if net_op_result < 0 else "#059669"
                html_report = f"""<!DOCTYPE html>
<html lang="it"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Report FP&A - {meta['hotel_name']}</title>
<style>
  body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f4f6f9; color: #1e293b; padding: 20px; margin: 0; }}
  .container {{ max-width: 960px; margin: auto; background: #fff; border-radius: 10px; box-shadow: 0 4px 15px rgba(0,0,0,0.08); overflow: hidden; }}
  .header {{ background: #5b1929; color: #fff; padding: 22px 28px; }}
  .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; padding: 22px 28px; }}
  .card {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 14px; }}
  .label {{ font-size: 11px; color: #64748b; text-transform: uppercase; font-weight: 700; }}
  .val {{ font-size: 21px; font-weight: 700; margin-top: 6px; }}
  .section {{ padding: 8px 28px 24px; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 13px; }}
  th {{ background: #f1f5f9; text-align: left; padding: 8px 10px; color: #334155; }}
  td {{ padding: 8px 10px; border-bottom: 1px solid #e2e8f0; }}
  .note {{ background: #ecfdf5; border-left: 4px solid #059669; padding: 16px; border-radius: 6px; margin-top: 18px; line-height: 1.55; font-size: 14px; }}
  .footer {{ background: #f8fafc; padding: 14px 28px; font-size: 12px; color: #64748b; text-align: right; border-top: 1px solid #e2e8f0; }}
  @media print {{
    @page {{ size: A4 landscape; margin: 8mm; }}
    body {{ padding: 0; background: #fff; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
    .container {{ max-width: 100%; box-shadow: none; border: 1px solid #e2e8f0; }}
  }}
</style></head><body>
<div class="container">
  <div class="header">
    <h1 style="margin:0;font-size:21px;">Report Controllo Margini — {meta['hotel_name']}</h1>
    <p style="margin:6px 0 0;opacity:0.88;font-size:13px;">Periodo: {period_label} | Preparato da Erfan Kerdari — Kerdari Analisi</p>
  </div>
  <div class="grid">
    <div class="card"><div class="label">Occupazione & ADR</div><div class="val">{occ_pct:.1f}%</div><div style="font-size:12px;">ADR: €{adr:.2f} | RevPAR: €{revpar:.2f}</div></div>
    <div class="card"><div class="label">Ricavi Netti (ex IVA)</div><div class="val">€{net_rev:,.0f}</div><div style="font-size:12px;">Lordo: €{gross_rev:,.0f}</div></div>
    <div class="card"><div class="label">Margine Contribuzione</div><div class="val">€{total_contrib:,.0f}</div><div style="font-size:12px;">OTA: -€{total_ota:,.0f}</div></div>
    <div class="card"><div class="label">Risultato Operativo</div><div class="val" style="color:{status_color};">€{net_op_result:,.0f}</div><div style="font-size:12px;">Fissi: €{period_fixed:,.0f}</div></div>
  </div>
  <div class="section">
    <h2 style="color:#5b1929;font-size:16px;margin-bottom:6px;">Redditività per Canale (OTA vs. Diretto)</h2>
    <table><thead><tr><th>Canale</th><th>Pren.</th><th>Camere/Notte</th><th>Ricavo Lordo</th><th>Commissioni OTA</th><th>Margine Contrib.</th><th>Utile Netto / Notte</th></tr></thead><tbody>{rows_html}</tbody></table>
    <div class="note"><strong>💡 Commento del Consulente FP&A:</strong><br>{analyst_comment.replace(chr(10), '<br>')}</div>
  </div>
  <div class="footer">Kerdari Analisi — Controllo di Gestione & FP&A Hospitality | kerdari.analisi@gmail.com</div>
</div></body></html>"""

                st.download_button(
                    label="📥 Scarica Report Finale (HTML pronto per Stampa PDF Landscape)",
                    data=html_report,
                    file_name=f"Report_FPA_{meta['hotel_name'].replace(' ', '_')}.html",
                    mime="text/html",
                )
                st.caption("Suggerimento: apri il file scaricato nel browser e premi Ctrl+P → Salva come PDF (orientamento orizzontale già impostato automaticamente).")
        elif pwd != "":
            st.error("Password errata.")


# ==============================================================================
# MODALITÀ 1B: PAGINA DEDICATA "CHI SIAMO" (Accessibile dalla barra in alto)
# ==============================================================================
elif st.session_state["active_page"] == "about":
    avatar_html = get_founder_avatar_html()
    st.markdown(
        f"""
<div class="founder-card" style="padding: 28px 30px; margin-top: 8px;">
  {avatar_html}
  <div class="founder-info">
    <div class="f-tag">Chi Siamo &bull; Fondatore &amp; Referente Diretto a Siena</div>
    <h4 style="font-size: 22px; margin-bottom: 8px;">Erfan Kerdari &mdash; Fondatore &amp; Analista Finanziario FP&amp;A</h4>
    <p style="font-size: 14.5px;">
      Analista finanziario basato a <strong>Siena</strong>, specializzato in controllo di gestione, analisi della marginalit&agrave; per canale (Diretto vs. OTA) e pianificazione del cash flow per hotel indipendenti e agriturismi boutique in Toscana.
    </p>
  </div>
</div>

<div class="story-panel">
  <h3>La Storia e la Missione di Kerdari Analisi</h3>
  <p>
      <strong>Kerdari Analisi</strong> nasce a Siena con un obiettivo concreto: colmare il divario operativo che molte strutture ricettive indipendenti vivono ogni settimana. Da un lato il gestionale (PMS) fotografa occupazione e ricavi lordi; dall&rsquo;altro il commercialista cura giustamente gli adempimenti fiscali e il bilancio annuale. In mezzo mancava uno strumento agile, leggibile in 2 minuti, capace di mostrare alla direzione quanto margine netto resta davvero in cassa dopo commissioni OTA, pulizie di cambio camera, colazioni e costi fissi &mdash; e come preparare il budget e la liquidit&agrave; per la stagione successiva.
  </p>
</div>

<div class="story-grid">
  <div class="story-card">
    <h4>1. Chiarezza Operativa in 2 Minuti</h4>
    <p>Trasformiamo i normali export CSV/Excel del vostro PMS in report sintetici e azionabili, senza installare nuovi software e senza chiedere credenziali del gestionale.</p>
  </div>
  <div class="story-card">
    <h4>2. Complementari al Commercialista</h4>
    <p>Non tocchiamo contabilit&agrave; ordinaria n&eacute; dichiarazioni fiscali: affianchiamo la direzione (e, se desiderato, lo Studio Commercialista) sul controllo di gestione e sui margini operativi.</p>
  </div>
  <div class="story-card">
    <h4>3. Riservatezza &amp; Presenza Locale</h4>
    <p>Nessun dato personale degli ospiti richiesto. Ogni analisi &egrave; revisionata personalmente da Erfan Kerdari con disponibilit&agrave; per incontri conoscitivi diretti in struttura tra Siena, Chianti e Toscana.</p>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

    c_back, c_sp = st.columns([2, 5])
    with c_back:
        if st.button("← Torna al Portale Clienti & Analisi", type="primary", use_container_width=True):
            st.session_state["active_page"] = "portal"
            st.rerun()

    st.markdown(
        """
<div class="corp-footer">
  <div>
    <div class="tag">Kerdari Analisi &bull; Hospitality FP&amp;A Advisory</div>
    <strong>Controllo di Gestione, Margini per Reparto &amp; Pianificazione Finanziaria</strong><br>
    Sede Operativa: Siena, Toscana &bull; Motore Analitico Proprietario &bull; Dati 100% Riservati
  </div>
  <div>
    <div class="tag">Contatti Diretti Direzione</div>
    📧 <strong>kerdari.analisi@gmail.com</strong><br>
    📞 <strong>+39 351 507 1573</strong>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )


# ==============================================================================
# MODALITÀ 2: PORTALE CLIENTE (Landing Executive + Anteprima + Upload Sicuro)
# ==============================================================================
else:
    if "submitted_meta" not in st.session_state:
        st.session_state["submitted_meta"] = None
    if "logged_in_code" not in st.session_state:
        st.session_state["logged_in_code"] = None

    # 1. COME FUNZIONA (3 STEP)
    st.markdown(
        """
<div class="steps-grid">
  <div class="step-card">
    <div class="step-num">Passo 01</div>
    <div class="step-title">Esporta dal tuo PMS (2 minuti)</div>
    <div class="step-desc">Carica l'export settimanale in <strong>CSV o Excel</strong> direttamente da Slope, WuBook, Ericsoft, Passepartout o Octorate — <strong>senza nomi degli ospiti</strong>.</div>
  </div>
  <div class="step-card">
    <div class="step-num">Passo 02</div>
    <div class="step-title">Analisi FP&amp;A dedicata</div>
    <div class="step-desc">Normalizziamo i dati e calcoliamo il margine netto reale per camera/notte al netto di IVA, commissioni OTA, pulizie, colazioni e costi fissi.</div>
  </div>
  <div class="step-card">
    <div class="step-num">Passo 03</div>
    <div class="step-title">Report PDF + Commento in 24h</div>
    <div class="step-desc">Ricevi via Email o WhatsApp un report esecutivo di 1 pagina leggibile in 2 minuti con azioni tariffarie concrete per la settimana successiva.</div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

    # 2. ANTEPRIMA REPORT REALE (SHOW, DON'T TELL)
    with st.expander("📊 Anteprima del Report Settimanale (Simulazione Illustrativa — Hotel Tipo 28 Camere, Siena)", expanded=True):
        st.markdown(
            """
<div class="sample-box">
  <div class="sample-header">
    <h3>Report Settimanale Margini &amp; Controllo Operativo — Struttura Indipendente (28 Camere, Siena)</h3>
    <p>Simulazione illustrativa su parametri medi di settore | Bassa stagione — 7 giorni</p>
  </div>
  <div class="sample-kpis">
    <div class="sample-kpi"><div class="lbl">Occupazione &amp; RevPAR</div><div class="v">20.4%</div><div class="s">ADR €104.85 | RevPAR €21.40</div></div>
    <div class="sample-kpi"><div class="lbl">Quota Diretta</div><div class="v">70.0%</div><div class="s">Ricavi Netti €3,813 (ex IVA)</div></div>
    <div class="sample-kpi"><div class="lbl">Margine Contribuzione</div><div class="v">€2,606</div><div class="s">Ritmo €2,606 / settimana</div></div>
    <div class="sample-kpi"><div class="lbl">Risultato Operativo</div><div class="v" style="color:#dc2626;">€-1,894</div><div class="s">Costi fissi periodo: €4,500</div></div>
  </div>
  <div class="sample-table-wrap">
    <table class="sample-table">
      <thead>
        <tr>
          <th>Canale</th><th>Pren.</th><th>Camere/Notte</th><th>Ricavo Lordo</th><th>Commissioni OTA</th><th>Margine Contrib.</th><th>Utile Netto / Notte</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Direct (Web/Phone/Corp)</strong></td><td>6</td><td>28</td><td>€3,020.00</td><td>-€0.00</td><td>€2,087.15 (76.0%)</td><td><strong>€74.54</strong></td>
        </tr>
        <tr>
          <td><strong>OTA (Booking/Expedia)</strong></td><td>5</td><td>12</td><td>€1,174.00</td><td>-€212.34</td><td>€519.32 (48.7%)</td><td><strong>€43.28</strong></td>
        </tr>
      </tbody>
    </table>
    <div class="sample-note">
      <strong>Nota Consulente FP&amp;A:</strong> Ogni notte diretta lascia <strong>€74.54 netti</strong> contro <strong>€43.28</strong> delle prenotazioni OTA (+72% di margine). Portando la quota diretta al 70% e applicando un supplemento sui soggiorni OTA da 1 notte, il margine settimanale è salito da €1,387 a <strong>€2,606/sett.</strong> anche in bassa stagione.
    </div>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )

    # 2.5 SUITE SERVIZI FP&A (MODULI DISPONIBILI)
    st.markdown(
        """
<div class="suite-heading">🏛️ Suite Servizi FP&amp;A &amp; Advisory Hospitality</div>
<p class="suite-sub">Oltre al controllo operativo settimanale, Kerdari Analisi affianca le direzioni alberghiere con moduli finanziari su misura secondo standard internazionali del settore.</p>
<div class="suite-grid">
  <div class="suite-card featured">
    <div>
      <div class="suite-badge">Modulo 1 • Prova Gratuita 2 Sett.</div>
      <h4>Controllo Operativo Settimanale</h4>
      <p>Monitoraggio rapido della redditività reale per canale di vendita e copertura dei costi fissi.</p>
      <ul>
        <li>Margine netto per camera/notte (Diretto vs. OTA)</li>
        <li>Impatto commissioni Booking/Expedia &amp; soggiorni brevi</li>
        <li>Occupazione, ADR, RevPAR &amp; punto di pareggio</li>
      </ul>
    </div>
  </div>
  <div class="suite-card">
    <div>
      <div class="suite-badge">Modulo 2 • Mensile / Trimestrale</div>
      <h4>Conto Economico Gestionale per Reparto</h4>
      <p>Analisi chiara della redditività per reparto (Camere, Colazioni, F&amp;B, Personale e Utenze).</p>
      <ul>
        <li>Analisi margini per reparto (Camere, F&amp;B, Housekeeping)</li>
        <li>Incidenza costo del personale, utenze e manutenzioni</li>
        <li>Calcolo <strong>GOP</strong> (Gross Operating Profit) &amp; <strong>EBITDA</strong></li>
      </ul>
    </div>
  </div>
  <div class="suite-card">
    <div>
      <div class="suite-badge">Modulo 3 • Pianificazione Strategica</div>
      <h4>Cash Flow, Budget &amp; Scenari</h4>
      <p>Visibilità completa sulla liquidità aziendale per governare la stagionalità toscana senza sorprese.</p>
      <ul>
        <li>Previsione flussi di cassa (Cash Flow) a 12 mesi</li>
        <li>Budget stagionale e simulazione scenari tariffari</li>
        <li>Reportistica finanziaria pronta per soci e istituti bancari</li>
      </ul>
    </div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

    # 3. BARRA GARANZIA PRIVACY & ANONIMATO
    st.markdown(
        """
<div class="trust-bar">
  <div class="trust-item">🔒 <strong>100% Anonimo:</strong> non richiediamo nomi né dati personali degli ospiti</div>
  <div class="trust-item">🚫 <strong>Nessun accesso al PMS:</strong> carichi solo l'export che scegli tu</div>
  <div class="trust-item">⚡ <strong>Tutti i gestionali:</strong> CSV o Excel (Slope, WuBook, Ericsoft, Passepartout, Octorate)</div>
</div>
""",
        unsafe_allow_html=True,
    )

    # 4. SCHERMATA DI RINGRAZIAMENTO
    if st.session_state["submitted_meta"] is not None:
        m = st.session_state["submitted_meta"]
        channels_list = []
        if m["email"]:
            channels_list.append(f"📧 Email (<strong>{m['email']}</strong>)")
        if m["whatsapp"]:
            channels_list.append(f"💬 WhatsApp (<strong>{m['whatsapp']}</strong>)")
        dest_str = " e ".join(channels_list) if channels_list else "i recapiti registrati"

        st.markdown(
            f"""
        <div class="thank-you-box">
            <h2 style="margin-top:0; color:#065f46;">✅ Grazie! Invio completato con successo</h2>
            <p style="font-size:16px;">Abbiamo ricevuto i dati di <strong>{m['hotel_name']}</strong> (file: <strong>{m.get('original_filename') or 'profilo registrato'}</strong>).</p>
            <p style="font-size:15px;">⏳ <strong>Prossimo passo:</strong> Il nostro analista FP&amp;A sta elaborando margini, commissioni OTA e copertura costi fissi. Riceverà il report definitivo in PDF con <strong>commento operativo personalizzato</strong> entro <strong>1 giorno lavorativo</strong> su: {dest_str}.</p>
            <p style="font-size:14px; margin-bottom:0;">🔑 Codice Struttura per i prossimi invii settimanali: <strong>{m['access_code']}</strong></p>
        </div>
        """,
            unsafe_allow_html=True,
        )

        st.write("")
        if st.button("✏️ Hai notato un errore? Modifica i dati o ricarica il file"):
            st.session_state["submitted_meta"] = None
            st.rerun()

    # 5. ACCESSO CLIENTE / PRIMA REGISTRAZIONE
    else:
        tab_reg, tab_login = st.tabs(
            ["➕ Richiedi Analisi Diagnostica / Prima Registrazione", "🔑 Accedi (Clienti Registrati)"]
        )

        # --- TAB 1: PRIMA REGISTRAZIONE / PROVA GRATUITA ---
        with tab_reg:
            st.write(
                "Compila questi dati **una sola volta** per attivare la prova diagnostica gratuita di 2 settimane "
                "o registrare la tua struttura. Dalla settimana successiva accederai in 5 secondi con il tuo Codice Struttura."
            )
            r1, r2, r3 = st.columns([2, 1, 1])
            reg_name = r1.text_input("Nome Hotel / Agriturismo *", placeholder="es. Hotel Porta Camollia")
            reg_rooms = r2.number_input("Totale Camere *", 1, 300, 28)
            reg_code = r3.text_input("Scegli un Codice Accesso *", placeholder="es. CAMOLLIA28").strip().upper()

            st.markdown("**Moduli di interesse per la tua struttura (seleziona uno o più):**")
            mod1, mod2, mod3 = st.columns(3)
            m_weekly = mod1.checkbox("📊 Controllo Settimanale & Margini OTA", value=True, key="mod_weekly")
            m_usali = mod2.checkbox("📑 Conto Economico Gestionale per Reparto", value=False, key="mod_usali")
            m_cashflow = mod3.checkbox("💶 Cash Flow & Budget Stagionale", value=False, key="mod_cashflow")

            st.markdown("**Dove desideri ricevere il report PDF? (Puoi selezionare entrambi)**")
            rd1, rd2 = st.columns(2)
            reg_we = rd1.checkbox("📧 Ricevi via Email", value=True, key="reg_we")
            reg_email = rd1.text_input(
                "Indirizzo Email", placeholder="direzione@hotel.it", disabled=not reg_we, key="reg_em"
            )
            reg_ww = rd2.checkbox("💬 Ricevi via WhatsApp", value=False, key="reg_ww")
            reg_wa = rd2.text_input(
                "Numero WhatsApp", placeholder="+39 333 1234567", disabled=not reg_ww, key="reg_wa"
            )

            # Valori di default se il modulo settimanale non è selezionato
            reg_wf, reg_cf, reg_tc, reg_sc, reg_bu = 4500, 1.5, 18.0, 4.5, 6.5

            if m_weekly:
                with st.expander("⚙️ Parametri Controllo Settimanale (Costi Fissi e Variabili — modificabili)", expanded=False):
                    rs1, rs2, rs3 = st.columns(3)
                    reg_wf = rs1.slider("Costi Fissi Settimanali (€)", 500, 25000, 4500, step=100, key="reg_wf")
                    reg_cf = rs1.slider("Commissione POS (%)", 0.0, 4.0, 1.5, step=0.1, key="reg_cf")
                    reg_tc = rs2.slider("Pulizia Cambio Camera (€)", 5.0, 50.0, 18.0, step=0.5, key="reg_tc")
                    reg_sc = rs2.slider("Riassetto Giornaliero (€)", 0.0, 20.0, 4.5, step=0.5, key="reg_sc")
                    reg_bu = rs3.slider("Colazione + Utenze (€)", 0.0, 25.0, 6.5, step=0.5, key="reg_bu")

            usali_info = None
            if m_usali:
                with st.expander("📑 Dettagli per Conto Economico Gestionale per Reparto", expanded=True):
                    u1, u2 = st.columns(2)
                    u_depts = u1.multiselect(
                        "Reparti attivi nella struttura",
                        [
                            "Camere",
                            "Colazioni / Bar",
                            "Ristorante",
                            "SPA / Wellness",
                            "Degustazioni / Vino & Olio",
                            "Eventi / Matrimoni",
                        ],
                        default=["Camere", "Colazioni / Bar"],
                        key="u_depts",
                    )
                    u_staff = u2.selectbox(
                        "Numero medio collaboratori",
                        ["1–5 persone", "6–15 persone", "16–30 persone", "Oltre 30 persone"],
                        key="u_staff",
                    )
                    u_freq = st.radio(
                        "Frequenza di reporting desiderata",
                        ["Mensile", "Trimestrale", "Chiusura Annuale"],
                        horizontal=True,
                        key="u_freq",
                    )
                    st.caption(
                        "Per il Conto Economico USALI sarà sufficiente condividere in seguito il bilancino di verifica "
                        "del commercialista (anche in Excel/PDF) durante la call conoscitiva."
                    )
                    usali_info = {
                        "departments": u_depts,
                        "staff_size": u_staff,
                        "frequency": u_freq,
                    }

            cashflow_info = None
            if m_cashflow:
                with st.expander("💶 Dettagli per Cash Flow, Budget & Pianificazione Finanziaria", expanded=True):
                    cf1, cf2 = st.columns(2)
                    cf_season = cf1.selectbox(
                        "Tipo di apertura",
                        ["Annuale (12 mesi)", "Stagionale (es. Aprile–Ottobre)"],
                        key="cf_season",
                    )
                    cf_horizon = cf2.selectbox(
                        "Orizzonte di pianificazione",
                        ["6 mesi", "12 mesi", "24 mesi"],
                        index=1,
                        key="cf_horizon",
                    )
                    cf_goals = st.multiselect(
                        "Obiettivo principale",
                        [
                            "Gestione liquidità in bassa stagione",
                            "Budget & tariffe prossima stagione",
                            "Simulazione investimenti / ristrutturazione",
                            "Reportistica per banca / finanziamento",
                        ],
                        default=["Gestione liquidità in bassa stagione", "Budget & tariffe prossima stagione"],
                        key="cf_goals",
                    )
                    cf_notes = st.text_area(
                        "Note o priorità finanziarie (opzionale)",
                        placeholder="es. Stiamo valutando una ristrutturazione o vogliamo pianificare il cash flow invernale...",
                        height=80,
                        key="cf_notes",
                    )
                    cashflow_info = {
                        "seasonality": cf_season,
                        "horizon": cf_horizon,
                        "goals": cf_goals,
                        "notes": cf_notes.strip(),
                    }

            upload_label = (
                "Carica l'export dal tuo PMS (CSV o Excel) oppure un bilancino contabile (opzionale ora)"
                if (m_usali or m_cashflow)
                else "Carica l'export dal tuo PMS (CSV o Excel — così com'è, senza modificare le colonne)"
            )
            up_col1, up_col2 = st.columns([3, 1])
            with up_col1:
                reg_file = st.file_uploader(
                    upload_label,
                    type=["csv", "xlsx", "xls", "pdf"],
                    key="reg_upload",
                )
            with up_col2:
                st.write("")
                st.write("")
                st.download_button(
                    "📄 Scarica CSV di esempio",
                    data=SAMPLE_CSV_TEMPLATE,
                    file_name="esempio_export_pms.csv",
                    mime="text/csv",
                )

            if st.button("✅ Completa Registrazione e Invia per l'Analisi", type="primary"):
                if not reg_name.strip() or not reg_code:
                    st.error("Inserisci sia il Nome della Struttura che il Codice Accesso.")
                elif reg_code in profiles:
                    st.error("Questo Codice Accesso è già in uso. Scegline un altro o accedi dalla scheda 'Clienti Registrati'.")
                else:
                    selected_modules = []
                    if m_weekly:
                        selected_modules.append("Controllo Settimanale & Margini OTA")
                    if m_usali:
                        selected_modules.append("Conto Economico Gestionale per Reparto")
                    if m_cashflow:
                        selected_modules.append("Cash Flow & Budget Stagionale")

                    profile_data = {
                        "access_code": reg_code,
                        "hotel_name": reg_name.strip(),
                        "total_rooms": int(reg_rooms),
                        "email": reg_email.strip() if reg_we else "",
                        "whatsapp": reg_wa.strip() if reg_ww else "",
                        "modules_of_interest": selected_modules,
                        "usali_info": usali_info,
                        "cashflow_info": cashflow_info,
                        "weekly_fixed": reg_wf,
                        "turnover_cost": reg_tc,
                        "stayover_cost": reg_sc,
                        "breakfast_util": reg_bu,
                        "card_fee_pct": reg_cf,
                    }
                    profiles[reg_code] = profile_data
                    save_profiles(profiles)
                    st.session_state["logged_in_code"] = reg_code

                    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                    meta_data = dict(profile_data)
                    meta_data["submitted_at"] = ts

                    file_bytes = None
                    orig_name = ""
                    if reg_file is not None:
                        ext = os.path.splitext(reg_file.name)[1].lower() or ".csv"
                        saved_filename = f"{ts}_{reg_code}{ext}"
                        file_bytes = reg_file.getvalue()
                        orig_name = reg_file.name
                        with open(os.path.join(SUBMISSIONS_DIR, saved_filename), "wb") as f:
                            f.write(file_bytes)
                        meta_data["csv_filename"] = saved_filename
                        meta_data["original_filename"] = orig_name
                        with open(os.path.join(SUBMISSIONS_DIR, f"{ts}_{reg_code}_meta.json"), "w", encoding="utf-8") as f:
                            json.dump(meta_data, f, indent=2, ensure_ascii=False)

                    send_submission_backup_email(meta_data, file_bytes, orig_name)
                    st.session_state["submitted_meta"] = meta_data
                    st.rerun()

        # --- TAB 2: ACCESSO RAPIDO SETTIMANALE ---
        with tab_login:
            if not st.session_state["logged_in_code"]:
                st.write(
                    "Inserisci il tuo **Codice Struttura** per caricare direttamente il file della settimana "
                    "(senza reinserire i dati)."
                )
                code_input = st.text_input("Codice Struttura", placeholder="es. CAMOLLIA28").strip().upper()
                if st.button("Accedi al Profilo", type="primary"):
                    if code_input in profiles:
                        st.session_state["logged_in_code"] = code_input
                        st.rerun()
                    else:
                        st.error(
                            "Codice non trovato. Se è la tua prima volta, usa la scheda "
                            "'Richiedi Analisi Diagnostica / Prima Registrazione'."
                        )
            else:
                code = st.session_state["logged_in_code"]
                p = profiles[code]
                col_head1, col_head2 = st.columns([4, 1])
                with col_head1:
                    st.success(f"👋 Bentornato, **{p['hotel_name']}** ({p['total_rooms']} camere) — Codice: **{code}**")
                with col_head2:
                    if st.button("Esci / Cambia"):
                        st.session_state["logged_in_code"] = None
                        st.rerun()

                st.subheader("📤 Carica l'export settimanale dal PMS (CSV o Excel)")
                uploaded_file = st.file_uploader(
                    "Trascina qui il file CSV o Excel della settimana",
                    type=["csv", "xlsx", "xls"],
                    key="login_upload",
                )

                with st.expander("⚙️ Modifica dati struttura, recapiti o stima costi (opzionale)", expanded=False):
                    c1, c2 = st.columns([3, 1])
                    hotel_name = c1.text_input("Nome Struttura", value=p["hotel_name"], key="ed_name")
                    total_rooms = c2.number_input("Totale Camere", 1, 300, int(p["total_rooms"]), key="ed_rooms")

                    d1, d2 = st.columns(2)
                    want_email = d1.checkbox("📧 Email", value=bool(p["email"]), key="ed_we")
                    client_email = d1.text_input("Indirizzo Email", value=p["email"], disabled=not want_email, key="ed_em")
                    want_wa = d2.checkbox("💬 WhatsApp", value=bool(p["whatsapp"]), key="ed_ww")
                    client_wa = d2.text_input("Numero WhatsApp", value=p["whatsapp"], disabled=not want_wa, key="ed_wa")

                    s1, s2, s3 = st.columns(3)
                    weekly_fixed = s1.slider("Costi Fissi Settimanali (€)", 500, 25000, int(p["weekly_fixed"]), step=100, key="ed_wf")
                    card_fee_pct = s1.slider("Commissione POS (%)", 0.0, 4.0, float(p["card_fee_pct"]), step=0.1, key="ed_cf")
                    turnover_cost = s2.slider("Pulizia Cambio Camera (€)", 5.0, 50.0, float(p["turnover_cost"]), step=0.5, key="ed_tc")
                    stayover_cost = s2.slider("Riassetto Giornaliero (€)", 0.0, 20.0, float(p["stayover_cost"]), step=0.5, key="ed_sc")
                    breakfast_util = s3.slider("Colazione + Utenze (€)", 0.0, 25.0, float(p["breakfast_util"]), step=0.5, key="ed_bu")

                if st.button("📤 Invia Dati Settimanali per l'Analisi", type="primary", key="btn_login_send"):
                    if uploaded_file is None:
                        st.error("Carica prima il file CSV o Excel delle prenotazioni.")
                    else:
                        profile_data = {
                            "access_code": code,
                            "hotel_name": hotel_name.strip(),
                            "total_rooms": int(total_rooms),
                            "email": client_email.strip() if want_email else "",
                            "whatsapp": client_wa.strip() if want_wa else "",
                            "weekly_fixed": weekly_fixed,
                            "turnover_cost": turnover_cost,
                            "stayover_cost": stayover_cost,
                            "breakfast_util": breakfast_util,
                            "card_fee_pct": card_fee_pct,
                        }
                        profiles[code] = profile_data
                        save_profiles(profiles)

                        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                        ext = os.path.splitext(uploaded_file.name)[1].lower() or ".csv"
                        saved_filename = f"{ts}_{code}{ext}"
                        file_bytes = uploaded_file.getvalue()
                        with open(os.path.join(SUBMISSIONS_DIR, saved_filename), "wb") as f:
                            f.write(file_bytes)

                        meta_data = dict(profile_data)
                        meta_data["csv_filename"] = saved_filename
                        meta_data["original_filename"] = uploaded_file.name
                        meta_data["submitted_at"] = ts
                        with open(os.path.join(SUBMISSIONS_DIR, f"{ts}_{code}_meta.json"), "w", encoding="utf-8") as f:
                            json.dump(meta_data, f, indent=2, ensure_ascii=False)

                        send_submission_backup_email(meta_data, file_bytes, uploaded_file.name)
                        st.session_state["submitted_meta"] = meta_data
                        st.rerun()

    # 6. FOOTER ISTITUZIONALE
    st.markdown(
        """
<div class="corp-footer">
  <div>
    <div class="tag">Kerdari Analisi • Hospitality FP&amp;A Advisory</div>
    <strong>Controllo di Gestione, Margini per Reparto &amp; Pianificazione Finanziaria</strong><br>
    Sede Operativa: Siena, Toscana • Motore Analitico Proprietario • Dati 100% Riservati
  </div>
  <div>
    <div class="tag">Contatti Diretti Direzione</div>
    📧 <strong>kerdari.analisi@gmail.com</strong><br>
    📞 <strong>+39 351 507 1573</strong>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )
