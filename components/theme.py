"""Thème visuel Floussi : jetons de design, composants CSS et styles Streamlit.

Les couleurs, espacements et rayons viennent de `components/tokens.py`. Les
classes historiques `sb-*` sont conservées pour ne pas casser les pages
existantes. Le thème sombre est un aperçu : il repose sur les mêmes jetons
sémantiques et sur une surcharge CSS des surfaces Streamlit.
"""

from __future__ import annotations

import streamlit as st

from components.tokens import css_variables

THEME_KEY = "theme_mode"
LIGHT = "light"
DARK = "dark"

BASE_CSS = """
html, body, [class*="css"], .stApp {
  font-family: var(--fl-font-sans);
  color: var(--fl-color-text);
  background: var(--fl-color-bg);
}
.block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1180px; }
h1, h2, h3, h4 {
  color: var(--fl-color-ink); letter-spacing: -0.015em;
  font-family: var(--fl-font-display);
}
h1 { font-size: 1.75rem !important; font-weight: 750; }
h2 { font-size: 1.3rem !important; font-weight: 700; }
h3 { font-size: 1.08rem !important; font-weight: 650; }
.sb-header { margin-bottom: 1.1rem; }
.sb-header h1 { margin: 0; }
.sb-header p { color: var(--fl-color-muted); margin: .3rem 0 0; font-size: .95rem; }
.sb-section { margin: 1.6rem 0 .7rem; }
.sb-section h3 { margin: 0; }
.sb-section p { color: var(--fl-color-muted); font-size: .85rem; margin: .2rem 0 0; }
.sb-card {
  background: var(--fl-color-surface); border: 1px solid var(--fl-color-border);
  border-radius: var(--fl-radius-lg); padding: .95rem 1rem;
  box-shadow: var(--fl-shadow-sm); min-height: 124px;
}
.sb-label { font-size: .82rem; color: var(--fl-color-muted); font-weight: 500; }
.sb-value {
  font-size: clamp(0.92rem, 1.05vw, 1.22rem); font-weight: 650; color: var(--fl-color-ink);
  margin-top: .35rem; font-variant-numeric: tabular-nums; white-space: nowrap;
  letter-spacing: -0.01em;
}
.sb-unit { font-size: .72em; font-weight: 600; color: var(--fl-color-muted); letter-spacing: 0; }
h1 a[href^="#"], h2 a[href^="#"], h3 a[href^="#"] { display: none; }
[data-testid="stAppDeployButton"], .stAppDeployButton { display: none; }
.sb-hint { font-size: .8rem; margin-top: .4rem; color: var(--fl-color-muted); }
.sb-hint.positive { color: var(--fl-color-mint); }
.sb-hint.negative { color: var(--fl-color-coral); }
.sb-alert {
  border-radius: var(--fl-radius-md); padding: .75rem 1rem; margin-bottom: .6rem;
  border: 1px solid transparent; font-size: .92rem; line-height: 1.45;
}
.sb-alert strong { display: block; margin-bottom: .15rem; }
.sb-alert.danger { background: var(--fl-color-coral-soft); border-color: #E7C3B7; color: #7A2E27; }
.sb-alert.warning { background: var(--fl-color-gold-soft); border-color: #E4D0A2; color: #5F4512; }
.sb-alert.success { background: var(--fl-color-mint-soft); border-color: #C3DDCF; color: #1F5C41; }
.sb-alert.info { background: var(--fl-color-sky-soft); border-color: #CFDFE2; color: #2D4A50; }
.sb-empty {
  text-align: center; padding: 2.2rem 1rem; border: 1px dashed var(--fl-color-border);
  border-radius: var(--fl-radius-lg); background: var(--fl-color-surface);
  color: var(--fl-color-muted);
}
.sb-empty strong { display: block; color: var(--fl-color-ink); font-size: 1rem; margin-bottom: .3rem; }
.sb-badge {
  display: inline-block; background: var(--fl-color-gold-soft); color: var(--fl-color-gold-dark);
  border: 1px solid #E4D0A2; border-radius: var(--fl-radius-pill); padding: .15rem .6rem;
  font-size: .75rem; font-weight: 600;
}
.sb-muted { color: var(--fl-color-muted); font-size: .85rem; }
.sb-user { display: flex; gap: .7rem; align-items: center; margin: .25rem 0 .6rem; }
.sb-avatar {
  width: 36px; height: 36px; border-radius: 50%;
  background: var(--fl-color-petrol); border: 1px solid var(--fl-color-sage);
  color: var(--fl-color-ivory); display: flex; align-items: center; justify-content: center;
  font-weight: 650; font-size: .9rem;
}
.sb-user-name { font-weight: 600; color: var(--fl-color-ink); font-size: .92rem; }
.sb-user-profile { font-size: .78rem; color: var(--fl-color-muted); }
.sb-brand { font-weight: 800; font-size: 1.1rem; color: var(--fl-color-ink); padding: .2rem 0 .9rem; }
.sb-brand span { color: var(--fl-color-emerald); }
.sb-login-hero { text-align: center; margin: 1rem 0 1.6rem; }
.sb-login-hero h1 { margin: 0; font-size: 2rem !important; }
.sb-login-hero h1 span { color: var(--fl-color-emerald); }
.sb-login-hero p { color: var(--fl-color-muted); margin-top: .4rem; }
.sb-right { text-align: right; font-weight: 650; color: var(--fl-color-ink); font-variant-numeric: tabular-nums; }
[data-testid="stSidebar"] { border-right: 1px solid var(--fl-color-border); }
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
  border-radius: var(--fl-radius-md); font-weight: 600; padding: .45rem 1.1rem;
}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
  background: var(--fl-color-emerald); border-color: var(--fl-color-emerald); color: var(--fl-color-ivory);
}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover {
  background: var(--fl-color-emerald-dark); border-color: var(--fl-color-emerald-dark);
}
footer, [data-testid="stStatusWidget"], .stDeployButton, [data-testid="stToolbarActions"] {
  visibility: hidden; display: none;
}

/* --- Marque et offre --------------------------------------------------- */
.fl-brand-row { display: flex; align-items: center; gap: .55rem; padding: .2rem 0 .8rem; }
.fl-brand { font-weight: 800; font-size: 1.18rem; color: var(--fl-color-ink); letter-spacing: -.02em; line-height: 1.1; }
.fl-brand span { color: var(--fl-color-emerald); }
.fl-brand-tag { font-size: .68rem; color: var(--fl-color-muted); letter-spacing: .04em; text-transform: uppercase; }
.fl-plan-badge {
  display: inline-block; border-radius: var(--fl-radius-pill); padding: .18rem .65rem;
  font-size: .72rem; font-weight: 700; letter-spacing: .03em; border: 1px solid transparent;
}
.fl-plan-badge.free { background: var(--fl-color-surface-alt); color: var(--fl-color-muted); border-color: var(--fl-color-border); }
.fl-plan-badge.premium {
  background: var(--fl-color-gold-soft); color: var(--fl-color-gold-dark);
  border-color: var(--fl-color-gold);
}
.fl-plan-line { display: flex; align-items: center; gap: .45rem; margin: .1rem 0 .55rem; }

/* --- Mascotte ---------------------------------------------------------- */
.fl-mascot {
  display: inline-block; vertical-align: middle;
  filter: drop-shadow(0 6px 10px rgba(23, 63, 59, .12));
  animation: fl-float 7s ease-in-out infinite;
}
.fl-mascot-inline { display: flex; align-items: center; gap: .7rem; margin: .4rem 0 .8rem; }
.fl-mascot-inline p { margin: 0; color: var(--fl-color-muted); font-size: .9rem; }
@keyframes fl-float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-3px); }
}
@media (prefers-reduced-motion: reduce) {
  .fl-mascot { animation: none; }
}

/* --- Paywall / offre Premium ------------------------------------------ */
.fl-paywall {
  border: 1px solid var(--fl-color-border); border-left: 3px solid var(--fl-color-gold);
  border-radius: var(--fl-radius-lg); padding: 1.2rem 1.35rem;
  background: var(--fl-color-surface); box-shadow: var(--fl-shadow-sm); margin: .6rem 0 1rem;
}
.fl-paywall-grid { display: flex; gap: 1.2rem; align-items: center; }
.fl-paywall h3 { margin: 0 0 .25rem; }
.fl-paywall p { color: var(--fl-color-muted); margin: .2rem 0 .65rem; font-size: .92rem; }
.fl-paywall ul { margin: .2rem 0 0 1.1rem; padding: 0; color: var(--fl-color-text); font-size: .9rem; }
.fl-paywall li { margin: .18rem 0; }
.fl-paywall .fl-mascot { flex: 0 0 auto; }
.fl-paywall-note { font-size: .78rem; color: var(--fl-color-muted); margin-top: .65rem; }
@media (max-width: 640px) {
  .fl-paywall-grid { flex-direction: column; align-items: flex-start; }
}

/* --- Quota de l'assistant --------------------------------------------- */
.fl-quota {
  display: flex; flex-wrap: wrap; align-items: center; gap: .5rem;
  border: 1px solid var(--fl-color-border); border-radius: var(--fl-radius-md);
  padding: .55rem .8rem; background: var(--fl-color-surface-alt);
  font-size: .86rem; color: var(--fl-color-text); margin: .4rem 0 .8rem;
}
.fl-quota strong { color: var(--fl-color-ink); }
.fl-quota .fl-plan-badge { margin-left: auto; }

/* --- Floussi Card (maquette) ------------------------------------------ */
.fl-card-stage { display: flex; justify-content: center; padding: .6rem 0 1.2rem; }
.fl-card-visual {
  position: relative; width: min(420px, 100%); aspect-ratio: 1.586;
  border-radius: var(--fl-radius-xl); padding: 1.15rem 1.3rem; overflow: hidden;
  border: 1px solid rgba(255, 255, 255, .16);
  box-shadow: var(--fl-shadow-card);
}
.fl-card-visual::after {
  content: ""; position: absolute; inset: auto -30% -65% -30%; height: 85%;
  background: radial-gradient(circle, rgba(255,255,255,.14), transparent 62%);
  pointer-events: none;
}
.fl-card-visual.design-petrol { background: var(--fl-color-petrol); color: var(--fl-color-ivory); }
.fl-card-visual.design-sage { background: var(--fl-color-sage); color: var(--fl-color-charcoal); border-color: #8FB39F; }
.fl-card-visual.design-ivory { background: var(--fl-color-ivory); color: var(--fl-color-charcoal); border-color: var(--fl-color-gold); }
.fl-card-visual.design-terracotta { background: var(--fl-color-terracotta); color: #2B1A14; border-color: #BC735C; }
.fl-card-visual.design-special { background: var(--fl-color-charcoal); color: var(--fl-color-ivory); border-color: var(--fl-color-gold); }
.fl-card-top { display: flex; justify-content: space-between; align-items: flex-start; position: relative; z-index: 1; }
.fl-card-brand { font-weight: 800; letter-spacing: .02em; font-size: 1.05rem; }
.fl-card-brand span { color: var(--fl-color-gold); }
.design-sage .fl-card-brand span, .design-ivory .fl-card-brand span { color: var(--fl-color-petrol); }
.design-terracotta .fl-card-brand span { color: #4A2A1F; }
.design-special .fl-card-brand span { color: var(--fl-color-gold); }
.fl-card-mock {
  font-size: .58rem; text-transform: uppercase; letter-spacing: .12em;
  background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.32);
  border-radius: var(--fl-radius-pill); padding: .18rem .5rem;
}
.design-sage .fl-card-mock, .design-ivory .fl-card-mock {
  background: rgba(23,63,59,.08); border-color: rgba(23,63,59,.24);
}
.design-terracotta .fl-card-mock { background: rgba(43,26,20,.10); border-color: rgba(43,26,20,.24); }
.fl-card-chip {
  width: 42px; height: 32px; border-radius: 7px; margin-top: 1.05rem;
  background: var(--fl-color-gold); position: relative; z-index: 1;
  border: 1px solid rgba(80,55,10,.28);
}
.fl-card-chip::before {
  content: ""; position: absolute; inset: 6px 7px; border: 1px solid rgba(80,55,10,.35);
  border-radius: 4px;
}
.fl-card-number {
  font-family: var(--fl-font-mono); font-size: 1.08rem; letter-spacing: .13em;
  margin-top: 1rem; position: relative; z-index: 1;
}
.fl-card-bottom {
  display: flex; justify-content: space-between; align-items: flex-end;
  margin-top: .9rem; font-size: .76rem; text-transform: uppercase; letter-spacing: .06em;
  position: relative; z-index: 1;
}
.fl-card-bottom small { display: block; font-size: .56rem; opacity: .72; letter-spacing: .12em; }
.fl-card-status {
  display: inline-block; border-radius: var(--fl-radius-pill); padding: .18rem .65rem;
  font-size: .72rem; font-weight: 700; border: 1px solid transparent;
}
.fl-card-status.active { background: var(--fl-color-mint-soft); color: #1F5C41; border-color: #C3DDCF; }
.fl-card-status.frozen { background: var(--fl-color-sky-soft); color: #2D4A50; border-color: #CFDFE2; }
.fl-card-status.soon { background: var(--fl-color-gold-soft); color: var(--fl-color-gold-dark); border-color: #E4D0A2; }
.fl-legal-note {
  border-left: 3px solid var(--fl-color-gold); background: var(--fl-color-gold-soft);
  padding: .7rem .9rem; border-radius: var(--fl-radius-sm); color: #5A4310;
  font-size: .86rem; line-height: 1.45;
}
.fl-legal-note strong { color: #4A3608; }

/* --- Comparaison des offres ------------------------------------------- */
.fl-compare { width: 100%; border-collapse: collapse; font-size: .9rem; }
.fl-compare th, .fl-compare td {
  text-align: left; padding: .6rem .7rem; border-bottom: 1px solid var(--fl-color-border);
  vertical-align: top;
}
.fl-compare th { color: var(--fl-color-ink); font-weight: 650; font-size: .82rem; }
.fl-compare td.yes { color: var(--fl-color-mint); font-weight: 700; }
.fl-compare td.no { color: var(--fl-color-muted); }
.fl-compare tr:last-child td { border-bottom: 0; }

/* --- Liens et pied de page -------------------------------------------- */
.fl-footer-links { display: flex; gap: .9rem; flex-wrap: wrap; font-size: .78rem; color: var(--fl-color-muted); }
.fl-footer-links a { color: var(--fl-color-emerald); text-decoration: none; }
.fl-footer-links a:hover { text-decoration: underline; }
.fl-legal-page h2 { margin-top: 1.4rem; }
.fl-legal-page h3 { margin-top: 1.1rem; }
.fl-legal-page p, .fl-legal-page li { line-height: 1.6; }

/* --- Assistant flottant (bulle mascotte) ------------------------------ */
.fl-assistant-title { font-weight: 750; color: var(--fl-color-ink); font-size: .95rem; line-height: 1.15; }
.fl-assistant-sub { font-size: .72rem; color: var(--fl-color-muted); }
.st-key-floating-assistant {
  position: fixed; right: 1.35rem; bottom: 5.5rem; z-index: 1000;
  width: min(370px, calc(100vw - 2rem));
  pointer-events: none;
}
.st-key-floating-assistant .stButton,
.st-key-floating-assistant-panel { pointer-events: auto; }
.st-key-floating_assistant_toggle { width: 100%; }
.st-key-floating_assistant_toggle .stButton { width: 100%; display: flex; justify-content: flex-end; }
.st-key-floating_assistant_toggle .stButton button {
  width: 76px; height: 76px; border-radius: 50%; padding: 0; margin-left: auto;
  background-color: var(--fl-color-surface) !important;
  background-size: 86% !important; background-position: center !important;
  background-repeat: no-repeat !important;
  border: 2px solid var(--fl-color-gold) !important;
  box-shadow: 0 10px 26px rgba(23, 63, 59, .24) !important;
  font-size: 0 !important; color: transparent !important; line-height: 0 !important;
  transition: transform .15s ease, box-shadow .15s ease;
}
.st-key-floating_assistant_toggle .stButton button:hover {
  transform: translateY(-2px) scale(1.03);
  box-shadow: 0 14px 30px rgba(23, 63, 59, .30) !important;
}
.st-key-floating-assistant-panel {
  background: var(--fl-color-surface);
  border: 1px solid var(--fl-color-border) !important;
  border-radius: var(--fl-radius-lg) !important;
  box-shadow: var(--fl-shadow-md);
  padding: .7rem .8rem .5rem !important;
  margin-bottom: .65rem;
  max-height: 64vh; overflow-y: auto;
}
.st-key-floating-assistant-panel [data-testid="stChatMessage"] { padding: .35rem .4rem; }
.st-key-floating-assistant-panel [data-testid="stChatMessage"] p { font-size: .86rem; }
.st-key-floating-assistant-panel .fl-quota { font-size: .76rem; padding: .4rem .55rem; }
.st-key-floating-assistant-panel .stForm { border: 0; padding: 0; }
.st-key-floating-assistant-panel .stTextInput input { font-size: .86rem; }
.st-key-floating-assistant-panel [data-testid="stAudioInput"] { margin-top: .2rem; }

/* --- Carte interne Floussi (e-wallet) --------------------------------- */
.fl-card-internal-badge {
  font-size: .58rem; text-transform: uppercase; letter-spacing: .12em;
  background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.32);
  border-radius: var(--fl-radius-pill); padding: .18rem .5rem;
}
.fl-card-matricule {
  font-family: var(--fl-font-mono); font-size: 1.02rem; letter-spacing: .08em;
  margin-top: 1rem; position: relative; z-index: 1;
}
.fl-wallet-hero {
  display: flex; flex-wrap: wrap; gap: 1.1rem; align-items: center;
  border: 1px solid var(--fl-color-border); border-radius: var(--fl-radius-lg);
  background: var(--fl-color-surface); padding: 1rem 1.1rem; box-shadow: var(--fl-shadow-sm);
}
.fl-wallet-amount { font-size: 1.8rem; font-weight: 800; color: var(--fl-color-ink); letter-spacing: -.02em; }
.fl-wallet-label { font-size: .78rem; color: var(--fl-color-muted); text-transform: uppercase; letter-spacing: .08em; }
.fl-wallet-meta { font-size: .86rem; color: var(--fl-color-muted); }
.fl-product-price { font-weight: 750; color: var(--fl-color-ink); }
.fl-product-card {
  border: 1px solid var(--fl-color-border); border-radius: var(--fl-radius-md);
  padding: .8rem .9rem; background: var(--fl-color-surface); min-height: 132px;
}
.fl-product-card strong { color: var(--fl-color-ink); }
.fl-product-card p { margin: .25rem 0 .5rem; color: var(--fl-color-muted); font-size: .84rem; }

@media (max-width: 640px) {
  .st-key-floating-assistant { right: .7rem; bottom: 5rem; width: calc(100vw - 1.4rem); }
  .st-key-floating_assistant_toggle .stButton button { width: 64px; height: 64px; }
  .st-key-floating-assistant-panel { max-height: 58vh; }
}

@media (max-width: 768px) {
  .block-container { padding: 1.2rem .8rem 2rem; }
  .sb-value { font-size: 1.25rem; }
  h1 { font-size: 1.4rem !important; }
  .sb-card { min-height: 0; }
}
"""

DARK_CSS = """
.stApp, [data-testid="stAppViewContainer"] { background: var(--fl-color-bg); color: var(--fl-color-text); }
[data-testid="stSidebar"] { background: var(--fl-color-surface); }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] span, label, .stCaption { color: var(--fl-color-text); }
.stTextInput input, .stNumberInput input, .stDateInput input, .stTextArea textarea {
  background: var(--fl-color-surface); color: var(--fl-color-text);
  border-color: var(--fl-color-border);
}
div[data-baseweb="select"] > div {
  background: var(--fl-color-surface); color: var(--fl-color-text);
  border-color: var(--fl-color-border);
}
div[data-baseweb="popover"] ul { background: var(--fl-color-surface); color: var(--fl-color-text); }
.stButton > button, .stDownloadButton > button {
  background: var(--fl-color-surface); color: var(--fl-color-text);
  border-color: var(--fl-color-border);
}
[data-testid="stExpander"] details {
  background: var(--fl-color-surface); border-color: var(--fl-color-border);
}
[data-testid="stMetricValue"], [data-testid="stMetricLabel"] { color: var(--fl-color-text); }
hr { border-color: var(--fl-color-border); }
.sb-alert.danger { border-color: #5A3A33; color: #F0C7BC; }
.sb-alert.warning { border-color: #5A4A28; color: #E8D3A4; }
.sb-alert.success { border-color: #2F4A3D; color: #BFDCCB; }
.sb-alert.info { border-color: #2F4548; color: #C7DDE0; }
.sb-badge, .fl-card-status.soon { border-color: #5A4A28; }
.fl-card-status.active { color: #BFDCCB; border-color: #2F4A3D; }
.fl-card-status.frozen { color: #C7DDE0; border-color: #2F4548; }
.fl-legal-note { color: #E8D3A4; }
.fl-legal-note strong { color: #F4E3BC; }
"""


def current_theme() -> str:
    """Thème actif pour la session. Clair par défaut."""
    return DARK if st.session_state.get(THEME_KEY) == DARK else LIGHT


def build_css(dark: bool = False) -> str:
    """Feuille de style complète, claire ou sombre."""
    variables = css_variables(dark=dark)
    extra = DARK_CSS if dark else ""
    return f"<style>\n:root {{\n  {variables}\n}}\n{BASE_CSS}\n{extra}\n</style>"


CSS = build_css()


def inject_css(dark: bool | None = None) -> None:
    """Injecte le thème dans la page. `dark=None` lit la préférence de session."""
    active = current_theme() == DARK if dark is None else dark
    st.markdown(build_css(active), unsafe_allow_html=True)
