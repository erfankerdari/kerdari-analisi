import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime

# ==========================================
# CONFIGURAZIONE SISTEMA
# ==========================================
ANALYST_PASSWORD = "kerdari2026"
PROFILES_FILE = "clients_db.json"
SUBMISSIONS_DIR = "submissions"
os.makedirs(SUBMISSIONS_DIR, exist_ok=True)

st.set_page_config(
    page_title="Kerdari Analisi | Portale FP&A Hospitality",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Nasconde il menu Streamlit + Hero Video Full-Screen
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display: none;}
    header {visibility: hidden;}
    .block-container {padding-top: 1rem;}

    .video-hero {
        position: relative;
        width: 100%;
        height: 88vh;
        min-height: 520px;
        border-radius: 14px;
        overflow: hidden;
        margin-bottom: 36px;
        box-shadow: 0 12px 32px rgba(0,0,0,0.28);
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
        background: linear-gradient(180deg, rgba(20, 10, 14, 0.45) 0%, rgba(91, 25, 41, 0.72) 100%);
        z-index: 2;
    }
    .hero-content {
        position: relative;
        z-index: 3;
        color: #ffffff;
        padding: 0 24px;
        max-width: 780px;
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
        opacity: 0.94;
        line-height: 1.6;
        max-width: 640px;
    }
    .scroll-cue {
        margin-top: 34px;
        display: inline-block;
        padding: 10px 22px;
        border: 1px solid rgba(255,255,255,0.6);
        border-radius: 30px;
        font-size: 13px;
        letter-spacing: 1px;
        color: #ffffff;
        background: rgba(255,255,255,0.1);
    }
    .thank-you-box {
        background-color: #ecfdf5;
        border: 1px solid #10b981;
        border-radius: 10px;
        padding: 28px;
        color: #064e3b;
        margin-top: 10px;
    }
</style>
""", unsafe_allow_html=True)

def load_profiles():
    if os.path.exists(PROFILES_FILE):
        with open(PROFILES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_profiles(data):
    with open(PROFILES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

profiles = load_profiles()
is_admin_mode = st.query_params.get("admin") == "true"

# Hero Video Full-Screen di Benvenuto
st.markdown("""
<div class="video-hero">
    <video autoplay muted loop playsinline poster="https://images.unsplash.com/photo-1518098268026-4e89f1a2cd8e?auto=format&fit=crop&w=1600&q=80">
        <source src="https://videos.pexels.com/video-files/4124024/4124024-hd_1920_1080_25fps.mp4" type="video/mp4">
    </video>
    <div class="video-overlay"></div>
    <div class="hero-content">
        <div class="eyebrow">Toscana • Hospitality Financial Control</div>
        <h1>Kerdari Analisi</h1>
        <p>Controllo margini, commissioni OTA e redditività settimanale per hotel indipendenti e agriturismi. Carica i dati del tuo PMS e ricevi il report con commento strategico entro 1 giorno lavorativo.</p>
        <div class="scroll-cue">↓ Scorri in basso per accedere o registrarti</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ==============================================================================
# MODALITÀ 1: AREA ANALISTA SEGRETA (Solo via ?admin=true)
# ==============================================================================
if is_admin_mode:
    st.subheader("🔒 Area Analista Riservata — Kerdari Analisi")
    pwd = st.text_input("Inserisci password analista:", type="password")

    if pwd == ANALYST_PASSWORD:
        meta_files = sorted(
            [f for f in os.listdir(SUBMISSIONS_DIR) if f.endswith("_meta.json")],
            reverse=True
        )
        if not meta_files:
            st.info("Nessun invio cliente trovato.")
        else:
            selected_meta = st.selectbox("Seleziona invio cliente da revisionare:", meta_files)
            with open(os.path.join(SUBMISSIONS_DIR, selected_meta), "r", encoding="utf-8") as f:
                meta = json.load(f)

            csv_path = os.path.join(SUBMISSIONS_DIR, meta["csv_filename"])
            df = pd.read_csv(csv_path)
            df_active = df[df["Status"] == "Checked-Out"].copy()

            df_active["Check_In_Dt"] = pd.to_datetime(df_active["Check_In"])
            span_days = (df_active["Check_In_Dt"].max() - df_active["Check_In_Dt"].min()).days + 1
            period_days = 7 if span_days <= 8 else 14
            period_label = f"{df_active['Check_In_Dt'].min().strftime('%d/%m/%Y')} - {df_active['Check_In_Dt'].max().strftime('%d/%m/%Y')} ({period_days}gg)"

            df_active["Channel_Group"] = df_active["Channel"].apply(
                lambda x: "OTA (Booking/Expedia)" if x in ["Booking.com", "Expedia"] else "Direct (Web/Phone/Corp)"
            )
            df_active["Room_Nights"] = df_active["Nights"] * df_active["Rooms"]
            df_active["Guest_Nights"] = df_active["Nights"] * df_active["Guests"]
            df_active["Net_Revenue"] = df_active["Gross_Room_EUR"] / 1.10
            df_active["Cleaning_Cost"] = (df_active["Rooms"] * meta["turnover_cost"]) + (
                df_active["Rooms"] * (df_active["Nights"] - 1) * meta["stayover_cost"]
            )
            df_active["Guest_Var_Cost"] = df_active["Guest_Nights"] * meta["breakfast_util"]
            df_active["Card_Fee"] = df_active["Gross_Room_EUR"] * (meta["card_fee_pct"] / 100)
            df_active["Total_Var_Cost"] = (
                df_active["Commission_EUR"] + df_active["Cleaning_Cost"] + df_active["Guest_Var_Cost"] + df_active["Card_Fee"]
            )
            df_active["Contribution_Margin"] = df_active["Net_Revenue"] - df_active["Total_Var_Cost"]
            df_active["Margin_Per_Room_Night"] = df_active["Contribution_Margin"] / df_active["Room_Nights"]

            avail_nights = meta["total_rooms"] * period_days
            sold_nights = int(df_active["Room_Nights"].sum())
            occ_pct = (sold_nights / avail_nights) * 100
            gross_rev = df_active["Gross_Room_EUR"].sum()
            net_rev = df_active["Net_Revenue"].sum()
            adr = gross_rev / sold_nights
            revpar = gross_rev / avail_nights
            total_ota = df_active["Commission_EUR"].sum()
            total_contrib = df_active["Contribution_Margin"].sum()
            period_fixed = meta["weekly_fixed"] * (period_days / 7)
            net_op_result = total_contrib - period_fixed

            one_n_ota = df_active[(df_active["Nights"] == 1) & (df_active["Channel_Group"].str.startswith("OTA"))]
            multi_dir = df_active[(df_active["Nights"] >= 2) & (df_active["Channel_Group"].str.startswith("Direct"))]
            avg_1n_ota = one_n_ota["Margin_Per_Room_Night"].mean() if not one_n_ota.empty else 0.0
            avg_multi_dir = multi_dir["Margin_Per_Room_Night"].mean() if not multi_dir.empty else 0.0

            ch_summary = df_active.groupby("Channel_Group").agg(
                Prenotazioni=("Reservation_ID", "count"),
                Camere_Notte=("Room_Nights", "sum"),
                Ricavo_Lordo=("Gross_Room_EUR", "sum"),
                Commissioni_OTA=("Commission_EUR", "sum"),
                Margine_Contribuzione=("Contribution_Margin", "sum"),
            ).reset_index()
            ch_summary["Utile_Netto_Notte"] = ch_summary["Margine_Contribuzione"] / ch_summary["Camere_Notte"]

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
                ch_summary.style.format({
                    "Ricavo_Lordo": "€{:,.2f}",
                    "Commissioni_OTA": "-€{:,.2f}",
                    "Margine_Contribuzione": "€{:,.2f}",
                    "Utile_Netto_Notte": "€{:,.2f}"
                }),
                width="stretch"
            )

            st.markdown("### ✍️ Il Tuo Commento Strategico (Personalizzabile)")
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
  .container {{ max-width: 900px; margin: auto; background: #fff; border-radius: 10px; box-shadow: 0 4px 15px rgba(0,0,0,0.08); overflow: hidden; }}
  .header {{ background: #5b1929; color: #fff; padding: 22px 28px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 14px; padding: 22px 28px; }}
  .card {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 14px; }}
  .label {{ font-size: 11px; color: #64748b; text-transform: uppercase; font-weight: 700; }}
  .val {{ font-size: 21px; font-weight: 700; margin-top: 6px; }}
  .section {{ padding: 8px 28px 24px; }}
  .table-wrap {{ width: 100%; overflow-x: auto; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 13px; }}
  th {{ background: #f1f5f9; text-align: left; padding: 8px 10px; color: #334155; }}
  td {{ padding: 8px 10px; border-bottom: 1px solid #e2e8f0; }}
  .note {{ background: #eff6ff; border-left: 4px solid #1d4ed8; padding: 16px; border-radius: 6px; margin-top: 18px; line-height: 1.55; font-size: 14px; }}
  .footer {{ background: #f8fafc; padding: 14px 28px; font-size: 12px; color: #64748b; text-align: right; border-top: 1px solid #e2e8f0; }}
</style></head><body>
<div class="container">
  <div class="header">
    <h1 style="margin:0;font-size:21px;">Report Controllo Margini — {meta['hotel_name']}</h1>
    <p style="margin:6px 0 0;opacity:0.85;font-size:13px;">Periodo: {period_label} | Preparato da Erfan Kerdari — Kerdari Analisi</p>
  </div>
  <div class="grid">
    <div class="card"><div class="label">Occupazione & ADR</div><div class="val">{occ_pct:.1f}%</div><div style="font-size:12px;">ADR: €{adr:.2f} | RevPAR: €{revpar:.2f}</div></div>
    <div class="card"><div class="label">Ricavi Netti (ex IVA)</div><div class="val">€{net_rev:,.0f}</div><div style="font-size:12px;">Lordo: €{gross_rev:,.0f}</div></div>
    <div class="card"><div class="label">Margine Contribuzione</div><div class="val">€{total_contrib:,.0f}</div><div style="font-size:12px;">OTA: -€{total_ota:,.0f}</div></div>
    <div class="card"><div class="label">Risultato Operativo</div><div class="val" style="color:{status_color};">€{net_op_result:,.0f}</div><div style="font-size:12px;">Fissi: €{period_fixed:,.0f}</div></div>
  </div>
  <div class="section">
    <h2 style="color:#5b1929;font-size:16px;margin-bottom:6px;">Redditività per Canale</h2>
    <div class="table-wrap">
      <table><thead><tr><th>Canale</th><th>Pren.</th><th>Notti</th><th>Lordo</th><th>OTA</th><th>Contrib.</th><th>Utile/Notte</th></tr></thead><tbody>{rows_html}</tbody></table>
    </div>
    <div class="note"><strong>💡 Commento del Consulente FP&A:</strong><br>{analyst_comment.replace(chr(10), '<br>')}</div>
  </div>
  <div class="footer">Kerdari Analisi — Controllo Gestione Hospitality | kerdari.analisi@gmail.com</div>
</div></body></html>"""

            st.download_button(
                label="📥 Scarica Report Finale (HTML pronto per Email / WhatsApp)",
                data=html_report,
                file_name=f"Report_FPA_{meta['hotel_name'].replace(' ', '_')}.html",
                mime="text/html"
            )
    elif pwd != "":
        st.error("Password errata.")

# ==============================================================================
# MODALITÀ 2: PORTALE CLIENTE (Privacy + Login Semplice + Registrazione)
# ==============================================================================
else:
    if "submitted_meta" not in st.session_state:
        st.session_state["submitted_meta"] = None
    if "logged_in_code" not in st.session_state:
        st.session_state["logged_in_code"] = None

    # SCHERMATA DI RINGRAZIAMENTO
    if st.session_state["submitted_meta"] is not None:
        m = st.session_state["submitted_meta"]
        channels_list = []
        if m["email"]:
            channels_list.append(f"📧 Email (<strong>{m['email']}</strong>)")
        if m["whatsapp"]:
            channels_list.append(f"💬 WhatsApp (<strong>{m['whatsapp']}</strong>)")
        dest_str = " e ".join(channels_list) if channels_list else "i recapiti registrati"

        st.markdown(f"""
        <div class="thank-you-box">
            <h2 style="margin-top:0; color:#065f46;">✅ Grazie! Invio completato con successo</h2>
            <p style="font-size:16px;">Abbiamo ricevuto i dati settimanali di <strong>{m['hotel_name']}</strong> (file: <strong>{m['original_filename']}</strong>).</p>
            <p style="font-size:15px;">⏳ <strong>Prossimo passo:</strong> Il tuo consulente FP&A sta analizzando margini, commissioni OTA e copertura costi fissi. Riceverai il report definitivo con <strong>commento operativo personalizzato</strong> entro <strong>1 giorno lavorativo</strong> su: {dest_str}.</p>
            <p style="font-size:14px; margin-bottom:0;">🔑 Ricorda il tuo Codice Struttura per i prossimi invii settimanali: <strong>{m['access_code']}</strong></p>
        </div>
        """, unsafe_allow_html=True)

        st.write("")
        if st.button("✏️ Hai notato un errore? Modifica i dati o ricarica il file"):
            st.session_state["submitted_meta"] = None
            st.rerun()

    # ACCESSO CLIENTE GIÀ REGISTRATO vs PRIMA REGISTRAZIONE
    else:
        tab_login, tab_reg = st.tabs(["🔑 Accedi (Clienti Registrati)", "➕ Prima Registrazione Struttura"])

        # --- TAB 1: ACCESSO RAPIDO SETTIMANALE ---
        with tab_login:
            if not st.session_state["logged_in_code"]:
                st.write("Inserisci il tuo **Codice Struttura** per caricare direttamente il file della settimana (senza reinserire i dati).")
                code_input = st.text_input("Codice Struttura", placeholder="es. CAMOLLIA28").strip().upper()
                if st.button("Accedi al Profilo", type="primary"):
                    if code_input in profiles:
                        st.session_state["logged_in_code"] = code_input
                        st.rerun()
                    else:
                        st.error("Codice non trovato. Se è la tua prima volta, usa la scheda 'Prima Registrazione Struttura'.")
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

                st.subheader("📤 Carica l'export settimanale dal PMS (CSV)")
                uploaded_file = st.file_uploader("Trascina qui il file CSV della settimana", type=["csv"], key="login_upload")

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
                        st.error("Carica prima il file CSV delle prenotazioni.")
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
                            "card_fee_pct": card_fee_pct
                        }
                        profiles[code] = profile_data
                        save_profiles(profiles)

                        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                        csv_filename = f"{ts}_{code}.csv"
                        with open(os.path.join(SUBMISSIONS_DIR, csv_filename), "wb") as f:
                            f.write(uploaded_file.getbuffer())

                        meta_data = dict(profile_data)
                        meta_data["csv_filename"] = csv_filename
                        meta_data["original_filename"] = uploaded_file.name
                        meta_data["submitted_at"] = ts
                        with open(os.path.join(SUBMISSIONS_DIR, f"{ts}_{code}_meta.json"), "w", encoding="utf-8") as f:
                            json.dump(meta_data, f, indent=2, ensure_ascii=False)

                        st.session_state["submitted_meta"] = meta_data
                        st.rerun()

        # --- TAB 2: PRIMA REGISTRAZIONE ---
        with tab_reg:
            st.write("Compila questi dati **una sola volta**. Dalla settimana prossima accederai in 5 secondi con il tuo Codice Struttura.")
            r1, r2, r3 = st.columns([2, 1, 1])
            reg_name = r1.text_input("Nome Hotel / Agriturismo *", placeholder="es. Hotel Porta Camollia")
            reg_rooms = r2.number_input("Totale Camere *", 1, 300, 28)
            reg_code = r3.text_input("Scegli un Codice Accesso *", placeholder="es. CAMOLLIA28").strip().upper()

            st.markdown("**Dove desideri ricevere il report? (Puoi selezionare entrambi)**")
            rd1, rd2 = st.columns(2)
            reg_we = rd1.checkbox("📧 Ricevi via Email", value=True, key="reg_we")
            reg_email = rd1.text_input("Indirizzo Email", placeholder="direzione@hotel.it", disabled=not reg_we, key="reg_em")
            reg_ww = rd2.checkbox("💬 Ricevi via WhatsApp", value=False, key="reg_ww")
            reg_wa = rd2.text_input("Numero WhatsApp", placeholder="+39 333 1234567", disabled=not reg_ww, key="reg_wa")

            with st.expander("⚙️ Stima iniziale Costi Fissi e Variabili", expanded=True):
                rs1, rs2, rs3 = st.columns(3)
                reg_wf = rs1.slider("Costi Fissi Settimanali (€)", 500, 25000, 4500, step=100, key="reg_wf")
                reg_cf = rs1.slider("Commissione POS (%)", 0.0, 4.0, 1.5, step=0.1, key="reg_cf")
                reg_tc = rs2.slider("Pulizia Cambio Camera (€)", 5.0, 50.0, 18.0, step=0.5, key="reg_tc")
                reg_sc = rs2.slider("Riassetto Giornaliero (€)", 0.0, 20.0, 4.5, step=0.5, key="reg_sc")
                reg_bu = rs3.slider("Colazione + Utenze (€)", 0.0, 25.0, 6.5, step=0.5, key="reg_bu")

            reg_file = st.file_uploader("Carica il tuo primo file CSV dal PMS (opzionale ora, puoi farlo anche dopo)", type=["csv"], key="reg_upload")

            if st.button("✅ Completa Registrazione e Invia", type="primary"):
                if not reg_name.strip() or not reg_code:
                    st.error("Inserisci sia il Nome della Struttura che il Codice Accesso.")
                elif reg_code in profiles:
                    st.error("Questo Codice Accesso è già in uso. Scegline un altro o accedi dalla prima scheda.")
                else:
                    profile_data = {
                        "access_code": reg_code,
                        "hotel_name": reg_name.strip(),
                        "total_rooms": int(reg_rooms),
                        "email": reg_email.strip() if reg_we else "",
                        "whatsapp": reg_wa.strip() if reg_ww else "",
                        "weekly_fixed": reg_wf,
                        "turnover_cost": reg_tc,
                        "stayover_cost": reg_sc,
                        "breakfast_util": reg_bu,
                        "card_fee_pct": reg_cf
                    }
                    profiles[reg_code] = profile_data
                    save_profiles(profiles)
                    st.session_state["logged_in_code"] = reg_code

                    if reg_file is not None:
                        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                        csv_filename = f"{ts}_{reg_code}.csv"
                        with open(os.path.join(SUBMISSIONS_DIR, csv_filename), "wb") as f:
                            f.write(reg_file.getbuffer())

                        meta_data = dict(profile_data)
                        meta_data["csv_filename"] = csv_filename
                        meta_data["original_filename"] = reg_file.name
                        meta_data["submitted_at"] = ts
                        with open(os.path.join(SUBMISSIONS_DIR, f"{ts}_{reg_code}_meta.json"), "w", encoding="utf-8") as f:
                            json.dump(meta_data, f, indent=2, ensure_ascii=False)
                        st.session_state["submitted_meta"] = meta_data
                    st.rerun()