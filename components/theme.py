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
.fl-card-hero {
  display: flex; justify-content: space-between; align-items: center; gap: 1rem;
  margin: .1rem 0 .9rem;
}
.fl-card-hero h1 { margin: .05rem 0 .1rem; font-size: 1.7rem !important; }
.fl-card-hero p { margin: 0; color: var(--fl-color-muted); font-size: .9rem; }
.fl-card-hero-avatar {
  width: 50px; height: 50px; border-radius: 50%; padding: 4px;
  display: flex; align-items: center; justify-content: center;
  background: var(--fl-color-surface); border: 1px solid var(--fl-color-border);
  box-shadow: var(--fl-shadow-sm);
}

.st-key-card-app { max-width: 520px; margin: 0 auto; }

.fl-card-stage { display: flex; justify-content: center; padding: .5rem 0 .7rem; }
.fl-card-visual {
  position: relative; width: 100%; max-width: 460px; aspect-ratio: 1.586;
  border-radius: 24px; padding: 1.2rem 1.3rem; overflow: hidden;
  border: 1px solid rgba(255, 255, 255, .14);
  box-shadow: 0 18px 40px rgba(23, 63, 59, .26);
  display: flex; flex-direction: column; justify-content: space-between;
  isolation: isolate;
}
.fl-card-visual::after {
  content: ""; position: absolute; inset: 0; z-index: 0;
  background: linear-gradient(155deg, rgba(255,255,255,.12), transparent 48%);
  pointer-events: none;
}
.fl-card-visual.design-petrol { background: linear-gradient(145deg, #1D544C, #12332F); color: #F4F0E7; }
.fl-card-visual.design-sage { background: linear-gradient(145deg, #B9D4C3, #9CC0AC); color: #17332F; border-color: #86A592; }
.fl-card-visual.design-ivory { background: linear-gradient(145deg, #F8F4E9, #E9E1CF); color: #293431; border-color: var(--fl-color-gold); }
.fl-card-visual.design-terracotta { background: linear-gradient(145deg, #DF9B83, #C97E64); color: #2B1A14; border-color: #B26E58; }
.fl-card-visual.design-special { background: linear-gradient(145deg, #33413D, #202926); color: #F4F0E7; border-color: #4C4430; }

.fl-card-palm {
  position: absolute; top: -10%; right: -8%; width: 74%; height: auto;
  color: rgba(255, 255, 255, .16); z-index: 0; pointer-events: none;
}
.design-sage .fl-card-palm, .design-ivory .fl-card-palm { color: rgba(23, 63, 59, .12); }
.design-terracotta .fl-card-palm { color: rgba(43, 26, 20, .13); }
.design-special .fl-card-palm { color: rgba(212, 184, 121, .13); }

.fl-card-balance { position: relative; z-index: 2; }
.fl-card-balance span {
  display: block; font-size: .68rem; letter-spacing: .14em; text-transform: uppercase;
  opacity: .72; margin-bottom: .15rem;
}
.fl-card-balance strong {
  font-size: clamp(1.55rem, 3.2vw, 2rem); font-weight: 800; letter-spacing: -.03em;
  font-variant-numeric: tabular-nums;
}
.fl-card-tier {
  position: absolute; top: 1.3rem; right: 1.35rem; z-index: 2;
  font-size: .64rem; letter-spacing: .24em; text-transform: uppercase; opacity: .82;
}
.fl-card-footer {
  display: flex; align-items: flex-end; justify-content: space-between; gap: 1rem;
  position: relative; z-index: 2;
}
.fl-card-holder small {
  display: block; font-size: .54rem; text-transform: uppercase;
  letter-spacing: .14em; opacity: .64; margin-bottom: .1rem;
}
.fl-card-holder span {
  display: block; font-size: .88rem; font-weight: 700;
  letter-spacing: .04em; text-transform: uppercase;
}
.fl-card-number {
  font-family: var(--fl-font-mono); font-size: .92rem; letter-spacing: .16em;
  margin-top: .35rem; opacity: .9;
}
.fl-card-corner { display: flex; flex-direction: column; align-items: flex-end; gap: .5rem; }
.fl-card-chip {
  width: 38px; height: 28px; border-radius: 6px; position: relative;
  background: linear-gradient(135deg, #EBDCA9, #C6A45C);
  border: 1px solid rgba(90, 60, 10, .4);
}
.fl-card-chip::before {
  content: ""; position: absolute; inset: 5px 6px;
  border: 1px solid rgba(80, 55, 10, .35); border-radius: 3px;
}
.fl-card-logo {
  font-weight: 850; font-size: .98rem; letter-spacing: .1em; text-transform: uppercase;
}
.fl-card-logo span { color: var(--fl-color-gold); }
.design-sage .fl-card-logo span, .design-ivory .fl-card-logo span { color: #8A6A2F; }
.design-terracotta .fl-card-logo span { color: #4A2A1F; }

.fl-card-status-line {
  display: flex; justify-content: center; align-items: center; gap: .45rem;
  margin: -.15rem 0 .9rem; font-size: .78rem; color: var(--fl-color-muted);
}
.fl-card-status-dot {
  width: 8px; height: 8px; border-radius: 50%;
  background: var(--fl-color-mint); box-shadow: 0 0 0 3px rgba(95, 138, 118, .16);
}
.fl-card-status-dot.frozen { background: var(--fl-color-gold); box-shadow: 0 0 0 3px rgba(212, 184, 121, .22); }

[class*="st-key-card_action"] { text-align: center; }
[class*="st-key-card_action"] .stButton { display: flex; justify-content: center; }
[class*="st-key-card_action"] .stButton button {
  width: 58px !important; height: 58px !important; border-radius: 50% !important; padding: 0 !important;
  background: var(--fl-color-surface) !important;
  color: var(--fl-color-emerald) !important;
  border: 1px solid var(--fl-color-border) !important;
  box-shadow: var(--fl-shadow-sm) !important;
  transition: transform .15s ease, box-shadow .15s ease;
}
[class*="st-key-card_action"] .stButton button:hover {
  transform: translateY(-2px);
  box-shadow: var(--fl-shadow-md) !important;
}
.fl-card-action-label {
  margin-top: .3rem; font-size: .76rem; font-weight: 650; color: var(--fl-color-ink);
  text-align: center;
}

.fl-card-tx-card {
  background: var(--fl-color-surface); border: 1px solid var(--fl-color-border);
  border-radius: 20px; padding: 1rem 1.1rem .35rem; margin: 1.1rem 0 .6rem;
  box-shadow: var(--fl-shadow-sm);
}
.fl-card-tx-title {
  font-size: .72rem; text-transform: uppercase; letter-spacing: .12em;
  color: var(--fl-color-muted); font-weight: 700; margin-bottom: .35rem;
}
.fl-card-tx {
  display: flex; align-items: center; gap: .8rem;
  padding: .6rem 0; border-bottom: 1px solid var(--fl-color-border);
}
.fl-card-tx:last-child { border-bottom: 0; }
.fl-card-tx-icon {
  width: 42px; height: 42px; border-radius: 50%; flex: 0 0 auto;
  display: flex; align-items: center; justify-content: center; font-size: 1.05rem;
  background: var(--fl-color-mint-soft);
}
.fl-card-tx-main { flex: 1; min-width: 0; }
.fl-card-tx-label {
  font-weight: 650; color: var(--fl-color-ink); font-size: .9rem;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.fl-card-tx-date { font-size: .74rem; color: var(--fl-color-muted); }
.fl-card-tx-amount {
  font-weight: 750; font-size: .9rem; color: var(--fl-color-ink);
  white-space: nowrap; font-variant-numeric: tabular-nums;
}
.fl-card-tx-amount.in { color: var(--fl-color-mint); }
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

/* --- Assistant IA (accueil) ------------------------------------------- */
.fl-ai-hero { text-align: center; padding: .8rem 0 .6rem; }
.fl-ai-orb {
  width: 104px; height: 104px; border-radius: 50%; margin: 0 auto 1.1rem;
  background:
    radial-gradient(circle at 34% 28%, #FFFFFF 0%, #DCEFE2 16%, #A8C8B5 40%, #4F8570 68%, #173F3B 100%);
  box-shadow:
    0 0 0 12px rgba(168, 200, 181, .16),
    0 0 42px 10px rgba(95, 138, 118, .32),
    0 20px 40px rgba(23, 63, 59, .24),
    inset -10px -12px 24px rgba(23, 63, 59, .35),
    inset 8px 8px 18px rgba(255, 255, 255, .55);
  position: relative;
  animation: fl-ai-float 6s ease-in-out infinite;
}
.fl-ai-orb::after {
  content: ""; position: absolute; inset: 17%; border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, .38);
  box-shadow: inset 0 0 18px rgba(255, 255, 255, .25);
}
@keyframes fl-ai-float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-6px); }
}
.fl-ai-hero h1 { margin: .1rem 0 .3rem; font-size: 1.9rem !important; letter-spacing: -.03em; }
.fl-ai-hero p { margin: 0 auto; max-width: 470px; color: var(--fl-color-muted); font-size: .92rem; }
.fl-ai-status {
  display: inline-flex; align-items: center; gap: .42rem; margin-top: .8rem;
  padding: .3rem .85rem; border-radius: 999px;
  background: var(--fl-color-mint-soft); color: #1F5C41;
  border: 1px solid #C3DDCF; font-size: .75rem; font-weight: 650;
}
.fl-ai-status.demo {
  background: var(--fl-color-gold-soft); color: var(--fl-color-gold-dark); border-color: #E4D0A2;
}
.fl-ai-status i { width: 7px; height: 7px; border-radius: 50%; background: currentColor; display: inline-block; }

.fl-ai-ask { display: flex; flex-direction: column; gap: .1rem; margin: 1.1rem 0 .7rem; }
.fl-ai-ask span { font-weight: 750; color: var(--fl-color-ink); font-size: 1.02rem; }
.fl-ai-ask small { color: var(--fl-color-muted); font-size: .78rem; }

[class*="st-key-ai_sugg_card"] { position: relative; }
.fl-ai-sugg {
  position: relative; z-index: 1;
  border: 1px solid var(--fl-color-border); border-radius: 18px;
  padding: 1rem 1.05rem; min-height: 120px;
  background: linear-gradient(160deg, var(--fl-color-surface), var(--fl-color-surface-alt));
  box-shadow: var(--fl-shadow-sm);
  transition: transform .15s ease, box-shadow .15s ease, border-color .15s ease;
}
[class*="st-key-ai_sugg_card"]:hover .fl-ai-sugg {
  transform: translateY(-2px);
  border-color: var(--fl-color-sage);
  box-shadow: var(--fl-shadow-md);
}
.fl-ai-sugg-icon {
  width: 38px; height: 38px; border-radius: 11px;
  display: flex; align-items: center; justify-content: center;
  background: var(--fl-color-mint-soft); font-size: 1.1rem; margin-bottom: .55rem;
}
.fl-ai-sugg-title { font-weight: 700; color: var(--fl-color-ink); font-size: .92rem; }
.fl-ai-sugg-desc { color: var(--fl-color-muted); font-size: .78rem; margin-top: .15rem; line-height: 1.35; }
[class*="st-key-ai_sugg_card"] .stButton { position: absolute; inset: 0; z-index: 2; }
[class*="st-key-ai_sugg_card"] .stButton button {
  width: 100%; height: 100%; opacity: 0; cursor: pointer;
  border: 0 !important; background: transparent !important;
}

[data-testid="stChatInput"] {
  border-radius: 999px; border: 1px solid var(--fl-color-border);
  background: var(--fl-color-surface);
  box-shadow: var(--fl-shadow-md);
  padding: .3rem .4rem .3rem .9rem;
}
[data-testid="stChatInput"] textarea { background: transparent; }
[data-testid="stChatInputSubmitButton"] {
  background: var(--fl-color-emerald) !important;
  color: #FFFFFF !important;
  border-radius: 50% !important;
}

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
.fl-wallet-amount { font-size: 1.8rem; font-weight: 800; color: var(--fl-color-ink); letter-spacing: -.02em; }
.fl-wallet-label { font-size: .78rem; color: var(--fl-color-muted); text-transform: uppercase; letter-spacing: .08em; }
.fl-product-price { font-weight: 750; color: var(--fl-color-ink); }
.fl-product-card {
  border: 1px solid var(--fl-color-border); border-radius: var(--fl-radius-md);
  padding: .8rem .9rem; background: var(--fl-color-surface); min-height: 132px;
}
.fl-product-card strong { color: var(--fl-color-ink); }
.fl-product-card p { margin: .25rem 0 .5rem; color: var(--fl-color-muted); font-size: .84rem; }

/* --- Tableau de bord (cartes analytiques) ----------------------------- */
.fl-dash-hero {
  display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
  gap: 1rem; padding: 1.15rem 1.35rem; margin: .1rem 0 1.1rem;
  border: 1px solid rgba(23, 63, 59, .10); border-radius: var(--fl-radius-xl);
  background:
    radial-gradient(circle at 12% 20%, rgba(168, 200, 181, .45), transparent 42%),
    radial-gradient(circle at 92% 10%, rgba(212, 184, 121, .40), transparent 46%),
    linear-gradient(120deg, #F7F4EC, #F1ECE0);
}
.fl-dash-eyebrow {
  font-size: .68rem; font-weight: 750; letter-spacing: .16em; text-transform: uppercase;
  color: var(--fl-color-muted);
}
.fl-dash-hero h1 { margin: .18rem 0 .15rem; font-size: 2rem !important; letter-spacing: -.03em; }
.fl-dash-hero p { margin: 0; color: var(--fl-color-muted); font-size: .92rem; }
.fl-dash-hero-side { display: flex; flex-direction: column; align-items: flex-end; gap: .4rem; }
.fl-dash-chip {
  display: inline-flex; align-items: center; gap: .35rem;
  background: var(--fl-color-surface); border: 1px solid var(--fl-color-border);
  border-radius: var(--fl-radius-pill); padding: .28rem .75rem;
  font-size: .78rem; font-weight: 650; color: var(--fl-color-ink);
  box-shadow: var(--fl-shadow-sm);
}
.fl-dash-date { font-size: .76rem; color: var(--fl-color-muted); }

[class*="st-key-dash-card"] {
  background: var(--fl-color-surface);
  border: 1px solid var(--fl-color-border);
  border-radius: var(--fl-radius-lg);
  padding: .95rem 1.05rem .35rem;
  box-shadow: var(--fl-shadow-sm);
}
[class*="st-key-dash-card"] [data-testid="stVerticalBlock"] { gap: .15rem; }
.fl-dash-card-head {
  display: flex; justify-content: space-between; align-items: center; gap: .6rem;
  margin-bottom: .3rem;
}
.fl-dash-card-head .fl-dash-title {
  font-size: .84rem; font-weight: 650; color: var(--fl-color-muted); letter-spacing: .01em;
}
.fl-dash-card-meta {
  font-size: .7rem; font-weight: 650; color: var(--fl-color-muted);
  background: var(--fl-color-surface-alt); border: 1px solid var(--fl-color-border);
  border-radius: var(--fl-radius-pill); padding: .1rem .55rem; white-space: nowrap;
}
.fl-dash-big {
  font-size: clamp(1.35rem, 1.7vw, 1.85rem); font-weight: 780; letter-spacing: -.03em;
  color: var(--fl-color-ink); line-height: 1.15; font-variant-numeric: tabular-nums;
}
.fl-dash-big .sb-unit { font-size: .62em; font-weight: 650; color: var(--fl-color-muted); }
.fl-dash-sub { font-size: .78rem; color: var(--fl-color-muted); margin: .2rem 0 .35rem; }
.fl-dash-sub.positive { color: var(--fl-color-mint); }
.fl-dash-sub.negative { color: var(--fl-color-coral); }
.fl-dash-perf { display: grid; grid-template-columns: 1fr 1fr; gap: .9rem; }
.fl-dash-perf .fl-dash-big { font-size: clamp(1.15rem, 1.35vw, 1.5rem); }
.fl-dash-perf-label {
  font-size: .74rem; color: var(--fl-color-muted); font-weight: 600;
  margin: .05rem 0 .18rem; line-height: 1.2;
}
[class*="st-key-dash-card"] [data-testid="stPlotlyChart"] { margin: -.25rem 0 -.4rem; }

@media (max-width: 640px) {
  .fl-dash-hero { padding: 1rem; }
  .fl-dash-hero-side { align-items: flex-start; }
  .fl-dash-perf { grid-template-columns: 1fr; gap: .4rem; }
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
