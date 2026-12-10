# Handrail (Streamlit). Run locally with: streamlit run app.py
# Claude helped me write this code (see README for what was AI-assisted and what I checked myself).
import hashlib
import json
import os
from datetime import datetime
from html import escape as esc
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from agent import AGE_BANDS, CATEGORY_LABELS, DEFAULT_CHAT_MODEL, LLM, PLACES, AdmissionModel, SearchIndex, run_agent
from brief import TIER_WORDS, case_label, case_labels, brief_body, brief_document, brief_text, build_brief, factor_counts, home_sections, tier


# ======================================================================
# HTML + CSS HELPERS (plain functions that return strings; colors and fonts match the portfolio page)
# ======================================================================
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Source+Serif+4:wght@600;700&display=swap');
:root {
  --ink:#14233a; --muted:#475970; --blue:#1f4e9c; --blue-deep:#0b1f3a; --blue-mid:#143a70; --amber:#e0a030;
  --amber-soft:#fdf0d0; --bg:#f3f6fb; --card:#ffffff; --line:#d6e0ee; --radius:14px; --red:#b3261e; --red-soft:#fdecea;
  --serif:"Source Serif 4", Georgia, "Times New Roman", serif;
  --sans:"Inter", system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}
.stApp { background: var(--bg); }
:root, .stApp, [data-baseweb="popover"] { color-scheme: light; }
html, body, .stApp, .stMarkdown, .stTextArea textarea, button, label, p, li { font-family: var(--sans); color: var(--ink); }
.block-container { max-width: 1040px; padding: 4.5rem 1.2rem 7rem 1.2rem; }
header[data-testid="stHeader"] { background: var(--bg); border-bottom: 1px solid #d5deec; box-shadow: 0 2px 6px rgba(11,31,58,.06); }
h1, h2, h3 { font-family: var(--serif); color: var(--blue-deep); }
.stMarkdown p, .stMarkdown li { font-size: 1.05rem; line-height: 1.65; }
a { color: var(--blue); }
:focus-visible { outline: 3px solid var(--amber) !important; outline-offset: 2px; }

/* hero */
.hero { color:#eef3fb; border-radius:20px; padding:36px 32px 30px; margin:6px 0 18px;
  background: radial-gradient(520px 360px at 85% 25%, rgba(224,160,48,.30), rgba(224,160,48,0) 70%), linear-gradient(180deg,#0b1f3a,#10294d); }
.hero .eyebrow { letter-spacing:.14em; text-transform:uppercase; font-size:.78rem; color:var(--amber); font-weight:600; margin:0 0 10px; }
.hero .brand { display:flex; align-items:center; gap:12px; margin:0 0 6px; }
.hero h1 { font-family:var(--serif); color:#fff; font-size:clamp(1.9rem,5vw,3rem); line-height:1.1; margin:0; padding:0; }
.hero .tag { color:#e8c27a; font-style:italic; font-size:1.02rem; margin:0 0 12px; }
.explain { display:flex; gap:12px; align-items:flex-start; background:#e6eefb; border:1.5px solid var(--line); border-radius:14px; padding:12px 14px; margin:0 0 14px; }
.explain p { margin:0; font-size:.95rem; line-height:1.5; }
.explain svg { flex:none; width:26px; height:26px; margin-top:-1px; }
.hero .lede { color:#d3dff2; font-size:clamp(1rem,2.4vw,1.2rem); max-width:60ch; margin:0 0 16px; line-height:1.55; }
.pill { display:inline-block; font-size:.85rem; padding:4px 12px; border-radius:999px; margin:0 8px 6px 0;
  background:rgba(255,255,255,.10); border:1px solid rgba(255,255,255,.28); color:#e8eefa; }

/* cards and notices */
.card { background:var(--card); border:1px solid var(--line); border-radius:var(--radius); padding:18px 20px; margin:0 0 14px; }
.card h3 { margin:0 0 6px; font-size:1.2rem; }
.card p:last-child { margin-bottom:0; }
.card.note { background:var(--amber-soft); border-color:#efd391; }
.notice { border-radius:var(--radius); padding:14px 18px; margin:0 0 14px; border:1px solid; line-height:1.55; }
.notice.safety { background:var(--red-soft); border-color:#e8b4af; color:#5a1410; border-left:6px solid var(--red); }
.notice.info { background:#e8f0fb; border-color:#bcd0ee; color:#0b1f3a; }
.notice.warn { background:var(--amber-soft); border-color:#efd391; color:#4a3300; }
.notice b { font-weight:600; }
.steps { display:grid; gap:12px; grid-template-columns:repeat(auto-fit,minmax(230px,1fr)); margin:0 0 14px; }
.steps .card { margin:0; border-top:5px solid var(--blue); }
.steps .card.amber { border-top-color:var(--amber); }

/* summary */
.headline { font-family:var(--serif); font-size:1.25rem; color:var(--blue-deep); margin:0 0 10px; line-height:1.35; }
ul.items { margin:0 0 10px; padding-left:1.2rem; }
ul.items li { margin-bottom:8px; }
.cite { display:inline-block; font-size:.78rem; font-weight:600; background:#e8f0fb; color:var(--blue-deep); border:1px solid #bcd0ee;
  border-radius:999px; padding:0 8px; margin-left:4px; white-space:nowrap; }
.src { font-size:.85rem; color:var(--muted); }

/* case cards */
.case { background:var(--card); border:1px solid var(--line); border-left:6px solid var(--blue); border-radius:var(--radius); padding:14px 18px 12px; margin:0 0 6px; }
.case .top { display:flex; flex-wrap:wrap; gap:6px 12px; align-items:baseline; margin-bottom:8px; }
.case .num { font-family:var(--serif); font-weight:700; font-size:1.15rem; color:var(--blue-deep); }
.case .meta { font-size:.9rem; color:var(--muted); }
.case .narr { background:#eef3fa; border-radius:10px; padding:10px 12px; font-size:.98rem; line-height:1.55; margin:0 0 10px; overflow-wrap:anywhere; }
.case .narr small { display:block; color:var(--muted); font-size:.75rem; letter-spacing:.06em; text-transform:uppercase; margin-bottom:3px; }
.tagrow { display:flex; flex-wrap:wrap; gap:6px 10px; align-items:center; }
.tag { display:inline-block; font-weight:600; font-size:.88rem; padding:3px 12px; border-radius:999px; background:var(--amber-soft); border:1px solid #efd391; color:#4a3300; }
.tag.rule { background:#eef3fa; border-color:var(--line); color:var(--blue-deep); }
.tag.unv { background:#fff; border:1px dashed var(--muted); color:var(--muted); }
.quote { font-size:.92rem; color:var(--muted); }
.chip { display:inline-block; font-size:.8rem; padding:1px 10px; border-radius:999px; border:1px solid var(--line); background:#fff; color:var(--muted); }

/* trace */
table.trace { width:100%; border-collapse:collapse; font-size:.92rem; }
table.trace th, table.trace td { text-align:left; padding:7px 9px; border-bottom:1px solid var(--line); vertical-align:top; }
table.trace th { background:#eaf0f9; font-weight:600; color:var(--blue-deep); }
.kind { font-size:.75rem; font-weight:600; border-radius:999px; padding:1px 8px; color:#fff; }
.kind.code { background:var(--blue); } .kind.llm { background:#8a4f7d; } .kind.ml { background:#2e7d5b; }
.ok { color:#1d6b3d; font-weight:600; } .bad { color:var(--red); font-weight:600; } .mid { color:#8a5a00; font-weight:600; }

/* streamlit widgets */
div[data-testid="stFormSubmitButton"] button, button[kind="primary"], button[data-testid="stBaseButton-primary"], button[data-testid="stBaseButton-primaryFormSubmit"] {
  background:var(--amber) !important; color:#14233a !important; border:0 !important; border-radius:999px !important; font-weight:600 !important; padding:.55rem 1.5rem !important; }
div[data-testid="stFormSubmitButton"] button:hover { background:#f0b445 !important; }
button[kind="secondary"], button[data-testid="stBaseButton-secondary"] { border-radius:999px !important; border:2px solid var(--blue) !important; background:#fff !important; color:var(--blue-deep) !important; font-weight:500 !important; }
.stTextArea textarea { font-size:1.05rem !important; line-height:1.5; border-radius:12px; border:2px solid var(--line); background:#fff; }
.stTextArea textarea:focus { border-color:var(--blue); }
div[data-baseweb="select"] > div { background:#fff !important; color:var(--ink) !important; border:2px solid var(--line) !important; border-radius:12px !important; }
div[data-baseweb="select"] span, div[data-baseweb="select"] div { color:var(--ink) !important; }
div[data-baseweb="popover"] ul, div[data-baseweb="menu"] { background:#fff !important; }
div[data-baseweb="popover"] li, li[role="option"] { background:#fff !important; color:var(--ink) !important; }
li[role="option"]:hover, li[aria-selected="true"] { background:#e8f0fb !important; color:var(--blue-deep) !important; }
div[data-testid="stFileUploader"] section { background:#fff; border:2px dashed var(--line); border-radius:12px; }
.stTabs, [data-testid="stExpander"] { color:var(--ink); }
.stTabs [data-baseweb="tab"] { font-size:1.05rem; padding:10px 14px; }
.stTabs [aria-selected="true"] { color:var(--blue-deep); font-weight:600; }
div[data-testid="stForm"] { background:var(--card); border:1px solid var(--line); border-radius:var(--radius); padding:16px 18px; }
.foot { color:var(--muted); font-size:.9rem; border-top:1px solid var(--line); margin-top:26px; padding-top:14px; }

.prog { display:flex; gap:6px; margin:0 0 14px; }
.prog span { flex:1; height:4px; border-radius:2px; background:#c9d3e3; }
.prog span.on { background:var(--blue); }
.call { display:flex; align-items:center; justify-content:center; min-height:52px; border-radius:12px; background:var(--red); color:#fff !important; font-weight:700; font-size:1.1rem; text-decoration:none; margin:10px 0; }
[class*="st-key-role_"] button { min-height:60px !important; justify-content:flex-start !important; text-align:left !important; border-radius:14px !important; padding:10px 16px !important; }
[class*="st-key-back_"] button, .st-key-to_results button { border:0 !important; background:transparent !important; box-shadow:none !important; color:var(--blue) !important; min-height:44px; padding:0 !important; font-weight:600 !important; }
.st-key-bottomnav { position:fixed; bottom:0; left:50%; transform:translateX(-50%); width:min(100vw,480px); background:#fff; border-top:1.5px solid var(--line); z-index:1000; padding:6px 8px 8px; box-shadow:0 -4px 14px rgba(11,31,58,.08); }
.st-key-bottomnav [data-testid="stHorizontalBlock"] { gap:4px; flex-wrap:nowrap; }
.st-key-bottomnav [data-testid="stColumn"], .st-key-bottomnav [data-testid="column"] { min-width:0 !important; flex:1 1 0 !important; width:auto !important; }
.st-key-bottomnav button { flex-direction:column; min-height:56px; border:0 !important; border-radius:12px !important; background:transparent !important; color:var(--muted) !important; font-size:.8rem !important; padding:4px 0 !important; box-shadow:none !important; }
.st-key-bottomnav button[kind="primary"], .st-key-bottomnav button[data-testid="stBaseButton-primary"] { background:#e6eefb !important; color:var(--blue) !important; font-weight:700 !important; }
.brow { display:flex; align-items:center; gap:10px; margin:0 0 9px; }
.brow .blab { flex:0 0 38%; font-size:.95rem; }
.brow .btrack { flex:1; height:14px; border-radius:7px; background:#e3e9f3; overflow:hidden; }
.brow .bfill { display:block; height:14px; border-radius:7px; background:var(--amber); }
.brow .bnum { flex:0 0 3.6rem; font-size:.85rem; color:var(--muted); text-align:right; }
.brief { margin:0 0 12px; }
.brief .bsec { background:#fff; border:1.5px solid var(--line); border-radius:14px; padding:10px 16px 12px; margin:0 0 12px; }
.brief .bsec.first { border-color:var(--blue); }
.brief .bsec.key { background:#e6eefb; }
.brief .bsec h4 { margin:4px 0 4px; }
.brief .bsec p { margin:4px 0 8px; }
.brief .bsec ul { margin:6px 0 4px; padding-left:1.3rem; list-style-position:outside; }
.brief .bsec li { margin-bottom:6px; }
.brief h2 { font-size:1.35rem; margin:14px 0 2px; }
.brief h4 { margin:16px 0 4px; font-size:.78rem; letter-spacing:.06em; text-transform:uppercase; color:var(--muted); font-family:var(--sans); }
.brief p, .brief li { font-size:.98rem; line-height:1.55; margin:3px 0; }
.brief .meta { color:var(--muted); font-size:.88rem; }
.brief .foot { border-top:1px solid var(--line); padding-top:10px; margin-top:16px; }
@media (max-width: 640px) {
  .block-container { padding: 4rem .7rem 3rem .7rem; }
  .hero { padding: 26px 18px 22px; border-radius:16px; }
  .case { padding:12px 13px 10px; }
  .card { padding:14px 15px; }
  table.trace th:nth-child(4), table.trace td:nth-child(4) { display:none; }
  .stTabs [data-baseweb="tab"] { padding: 8px 8px; font-size: .95rem; }
}
/* force a light look even when the viewer's device or Streamlit theme is dark */
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] { background: var(--bg) !important; }
.stApp [data-testid="stMarkdownContainer"] > p, .stApp [data-testid="stMarkdownContainer"] > ul li, .stApp [data-testid="stMarkdownContainer"] > ol li { color: var(--ink); }
.stApp [data-testid="stHeading"], .stApp [data-testid="stHeading"] * { color: var(--blue-deep) !important; }
.stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] * { color: var(--muted) !important; opacity: 1 !important; }
.stApp [data-testid="stWidgetLabel"], .stApp [data-testid="stWidgetLabel"] *, .stApp [data-testid="stCheckbox"] label, .stApp [data-testid="stCheckbox"] label * { color: var(--ink) !important; }
.stApp [data-testid="stExpander"] details, .stApp [data-testid="stExpander"] summary { background:#fff !important; color:var(--ink) !important; border-color:var(--line) !important; }
.stApp [data-testid="stExpander"] summary *, .stApp [data-testid="stExpander"] summary svg { color:var(--ink) !important; fill:var(--ink) !important; }
.stApp [data-testid="stExpander"] [data-testid="stMarkdownContainer"] > p { color:var(--ink); }
.stApp textarea, .stApp input { background:#fff !important; color:var(--ink) !important; -webkit-text-fill-color:var(--ink) !important; caret-color:var(--ink); }
.stApp textarea::placeholder, .stApp input::placeholder { color:#6b7a90 !important; -webkit-text-fill-color:#6b7a90 !important; opacity:1; }
div[data-baseweb="select"] > div, div[data-baseweb="select"] input { background:#fff !important; color:var(--ink) !important; -webkit-text-fill-color:var(--ink) !important; }
div[data-baseweb="select"] span, div[data-baseweb="select"] div { color:var(--ink) !important; }
div[data-baseweb="select"] svg { fill:var(--ink) !important; }
div[data-baseweb="popover"], div[data-baseweb="popover"] > div, div[data-baseweb="menu"], ul[role="listbox"] { background:#fff !important; }
li[role="option"], li[role="option"] * { background:#fff; color:var(--ink) !important; -webkit-text-fill-color:var(--ink) !important; }
li[role="option"]:hover, li[role="option"]:hover *, li[aria-selected="true"], li[aria-selected="true"] * { background:#e6eefb !important; }
.stApp [data-testid="stBaseButton-secondary"] { background:#fff; border:1.5px solid #8a97ad; }
.stApp [data-testid="stBaseButton-secondary"] p, .stApp [data-testid="stBaseButton-secondary"] span { color:var(--ink); }
.stApp [data-testid="stBaseButton-primary"], .stApp [data-testid="stBaseButton-primary"] p { color:#fff; }
.st-key-bottomnav button, .st-key-bottomnav button p, .st-key-bottomnav button span { color:var(--muted) !important; }
.st-key-bottomnav [data-testid="stBaseButton-primary"], .st-key-bottomnav [data-testid="stBaseButton-primary"] p, .st-key-bottomnav [data-testid="stBaseButton-primary"] span { color:var(--blue) !important; }
[class*="st-key-back_"] button, [class*="st-key-back_"] button p, .st-key-to_results button p { color:var(--blue) !important; }
/* dialog (urgent notice) is drawn outside the app container: force it light */
div[role="dialog"], div[data-testid="stDialog"] div[role="dialog"] { background:#fff !important; color:var(--ink) !important; }
div[role="dialog"] *:not(button):not(button *):not(a):not(a *) { color:var(--ink) !important; }
div[role="dialog"] h1, div[role="dialog"] h2, div[role="dialog"] h3 { color:var(--blue-deep) !important; }
div[role="dialog"] [data-testid="stCaptionContainer"], div[role="dialog"] [data-testid="stCaptionContainer"] * { color:var(--muted) !important; }
div[role="dialog"] button[aria-label="Close"], div[role="dialog"] button[aria-label="Close"] * { color:var(--ink) !important; fill:var(--ink) !important; }
div[role="dialog"] a, div[role="dialog"] a * { color:#fff !important; }
/* v4 screens */
[class*="st-key-when_"] button, [class*="st-key-path_"] button, .st-key-hurt button, .st-key-okay button { min-height:64px !important; justify-content:flex-start !important; text-align:left !important; border-radius:14px !important; padding:10px 16px !important; font-size:1.05rem !important; }
.st-key-hurt button { border-color:var(--red) !important; }
.st-key-hurt button p, .st-key-hurt button span { color:#7a1712 !important; }
.tk { display:flex; align-items:center; gap:14px; background:#fff; border:1.5px solid var(--line); border-radius:14px; padding:12px 16px; margin:0 0 10px; }
.tk .ico { flex:none; width:46px; height:46px; border-radius:12px; background:#e6eefb; display:flex; align-items:center; justify-content:center; }
.tk .big { font-family:var(--serif); font-size:1.35rem; font-weight:700; color:var(--blue-deep); }
.tk .what { font-size:1.02rem; line-height:1.35; }
.chiprow { display:flex; flex-wrap:wrap; gap:8px; margin:0 0 10px; }
.pillc { display:inline-flex; align-items:center; gap:6px; background:#e6eefb; color:var(--blue); font-weight:600; font-size:.9rem; border-radius:999px; padding:5px 12px; }
.dots { display:flex; gap:6px; }.dots span { width:20px; height:6px; border-radius:3px; background:#c9d3e3; }.dots span.on { background:var(--blue); }
@keyframes inR0 { from { opacity:0; transform:translateX(40px); border-color:#e0a030 } to { opacity:1; transform:none } }
@keyframes inR1 { from { opacity:0; transform:translateX(40px); border-color:#e0a030 } to { opacity:1; transform:none } }
@keyframes inL0 { from { opacity:0; transform:translateX(-40px); border-color:#e0a030 } to { opacity:1; transform:none } }
@keyframes inL1 { from { opacity:0; transform:translateX(-40px); border-color:#e0a030 } to { opacity:1; transform:none } }
@keyframes fadeIn { from { opacity:0 } to { opacity:1 } }
.slide { animation-duration:.38s; animation-timing-function:ease-out; animation-fill-mode:both; }
.slide.R0 { animation-name:inR0 } .slide.R1 { animation-name:inR1 } .slide.L0 { animation-name:inL0 } .slide.L1 { animation-name:inL1 }
.num { display:inline-block; background:var(--blue-deep); color:#fff; border-radius:999px; padding:3px 12px; font-weight:700; letter-spacing:.04em }
@media (prefers-reduced-motion: reduce) { .slide.R0,.slide.R1,.slide.L0,.slide.L1 { animation-name:fadeIn } }
.casebox { background:#fff; border:1.5px solid var(--line); border-radius:16px; padding:18px 18px 16px; margin:0 0 12px; }
.casebox .line { font-family:var(--serif); font-size:1.2rem; line-height:1.4; color:var(--blue-deep); font-weight:600; margin:0 0 8px; }
.sign { display:flex; align-items:center; gap:12px; margin:8px 0; font-size:1.02rem; }
.gauge { margin:6px 0 10px; font-size:.95rem; }.gauge .row { display:flex; justify-content:space-between; }
.gauge .tr { height:12px; border-radius:6px; background:#e6eefb; }.gauge .fl { height:12px; border-radius:6px; background:var(--blue); }.gauge .fl.g { background:#8a97ad; }
.tool { display:flex; gap:14px; align-items:flex-start; margin:0 0 14px; }
.tool .ico { flex:none; width:44px; height:44px; border-radius:12px; display:flex; align-items:center; justify-content:center; }
@media (prefers-reduced-motion: reduce) { * { scroll-behavior:auto !important; transition:none !important; } }
"""

MODE_NAMES = {"facility": "Facility staff", "family": "Home use", "self": "Home use"}  # facility and self stay only so older saved reviews and the benchmark still load
DEFAULT_MODE = "family"  # the facility option still exists in agent.py but is no longer offered in the app (see README)

ICON_PATHS = {
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    "moon": '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>', "trip": '<path d="M3 17l4-8 4 6 4-10 6 12"/>',
    "body": '<circle cx="12" cy="6" r="3"/><path d="M6 21v-5a6 6 0 0 1 12 0v5"/>', "dizzy": '<circle cx="12" cy="12" r="9"/><path d="M8 9l2 2-2 2M16 9l-2 2 2 2"/>',
    "bed": '<path d="M3 18V7M3 14h18v4M21 14v-3a3 3 0 0 0-3-3h-7v6"/>', "alert": '<path d="M10.3 3.9L1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/>',
    "eye": '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>', "check": '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l3 3 5-6"/>',
    "code": '<path d="M8 8l-4 4 4 4M16 8l4 4-4 4"/>', "spark": '<path d="M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>', "bars": '<path d="M5 20V10M12 20V4M19 20v-8"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>', "dot": '<circle cx="12" cy="12" r="4"/>',
}
TAG_ICON = {"tripped_or_slipped": "trip", "lost_balance_or_weakness": "body", "dizziness_or_fainting": "dizzy", "fell_from_bed_chair_or_toilet": "bed",
            "found_down_or_unwitnessed": "eye", "other_medical_event": "alert", "other_stated_cause": "dot"}
WHEN_OPTIONS = [("recent", "Just now, or in the last few hours", ":material/schedule:"), ("today", "Earlier today", ":material/light_mode:"),
                ("older", "Yesterday or longer", ":material/calendar_month:"), ("unsure", "I'm not sure", ":material/help:")]
WHEN_LABELS = {"recent": "Just now, or in the last few hours", "today": "Earlier today", "older": "Yesterday or longer", "unsure": "Not sure"}


def ico(name, color="#1f4e9c", size=24):
    return (f"<svg width='{size}' height='{size}' viewBox='0 0 24 24' fill='none' stroke='{color}' stroke-width='2' stroke-linecap='round' "
            f"stroke-linejoin='round' aria-hidden='true'>{ICON_PATHS[name]}</svg>")


H_MARK = ("<svg width='44' height='44' viewBox='0 0 48 48' role='img' aria-label='Handrail logo' style='flex:none'>"
          "<rect x='9' y='7' width='7' height='34' rx='3.5' fill='#fff'/><rect x='32' y='7' width='7' height='34' rx='3.5' fill='#fff'/>"
          "<rect x='9' y='19.5' width='30' height='9' rx='4.5' fill='#e0a030'/></svg>")


def hero():
    return ("<div class='hero'><p class='eyebrow'>Falls in older adults</p>"
            f"<div class='brand'>{H_MARK}<h1>Handrail</h1></div>"
            "<p class='tag'>Support to hold onto after a fall.</p>"
            "<p class='lede'>Describe a fall in your own words. We show similar real emergency-room cases, what to fix at home, "
            "and a one-page brief to keep and review with your doctor and family. It is a review aid, not a diagnosis.</p>"
            "<span class='pill'>Public NEISS 2024 data, adults 65+</span><span class='pill'>Not medical advice</span></div>")


def case_explainer():
    return (f"<div class='explain'>{ico('shield')}<p><b>What is a &ldquo;case&rdquo;?</b><br>A real, anonymous note an emergency room wrote after an older adult fell. "
            "We search 57,209 cases from 2024 for similarities that read like your fall description.</p></div>")


def empty_state():
    return ("<div class='steps'>"
            "<div class='card'><h3>1. Describe</h3><p>Say what happened in a sentence or two: where, what the person was doing, and anything they noticed.</p></div>"
            "<div class='card amber'><h3>2. Compare</h3><p>The assistant searches 57,209 real emergency-department fall notes for the most similar ones and shows each note word for word.</p></div>"
            "<div class='card'><h3>3. Review</h3><p>You get a short summary and a checklist of questions. Every item points to the cases it came from, so you can check it.</p></div>"
            "</div>"
            "<div class='notice info'><b>What this is not.</b> It does not diagnose, predict who will fall, or replace a clinician. "
            "The notes come from emergency-department visits, so they show how serious falls happened, not how likely any fall is.</div>")


def safety(flags, mode):
    base = ("If someone is hurt, cannot get up, hit their head, or you are unsure, contact a doctor or call emergency services "
            "(911 in the U.S.). Do not wait for this tool.")
    if flags:
        listed = esc("; ".join(flags))
        who = "Follow your facility's post-fall protocol and clinical assessment. " if mode == "facility" else ""
        return f"<div class='notice safety' role='alert'><b>Your description mentions: {listed}.</b> Falls with these signs can need medical attention. {who}{esc(base)}</div>"
    if mode == "facility":
        return ""
    return f"<div class='notice safety'><b>Safety first.</b> {esc(base)}</div>"


def notice(kind, text, title=""):
    head = f"<b>{esc(title)}</b> " if title else ""
    return f"<div class='notice {kind}'>{head}{esc(text)}</div>"


def _cites(ids):
    return "".join(f"<span class='cite'>case #{esc(i[1:])}</span>" for i in ids)


def summary(summary_dict, ai_note=True):
    if not summary_dict:
        return ""
    parts = [f"<div class='card'><h3>What the similar cases show</h3><p class='headline'>{esc(summary_dict['headline'])}</p>"]
    if summary_dict["what_cases_show"]:
        parts.append("<ul class='items'>" + "".join(f"<li>{esc(i['text'])}{_cites(i['cases'])}</li>" for i in summary_dict["what_cases_show"]) + "</ul>")
    parts.append("</div>")
    if summary_dict["checks"]:
        parts.append("<div class='card note'><h3>Questions and things to check</h3><ul class='items'>"
                     + "".join(f"<li>{esc(i['text'])}{_cites(i['cases'])}</li>" for i in summary_dict["checks"]) + "</ul>")
        src = ("Drafted by an AI model from the cases below and checked by code. Review before you rely on it."
               if summary_dict["source"] == "ai" else "Fixed wording based on the factors found in the cases (no AI drafting).")
        parts.append(f"<p class='src'>{esc(src)}</p></div>")
    return "".join(parts)


def case_card(row):
    tag_cls = {"ai": "", "rule": "rule", "unverified": "unv"}[row["tag_source"]]
    tag_note = {"ai": "AI tag, quote checked", "rule": "Keyword-rule tag", "unverified": "AI tag, quote not verified"}[row["tag_source"]]
    quote = f"<span class='quote'>from the note: &ldquo;{esc(row['quote'])}&rdquo;</span>" if row["quote"] else ""
    age = f"{int(row['age_years'])}" if row["age_years"] == row["age_years"] else "age n/a"
    sim_kind = "meaning" if row.get("similarity_kind") == "embedding" else "keyword"
    return (f"<div class='case'><div class='top'><span class='num'>Case #{int(row['rank'])}</span>"
            f"<span class='meta'>NEISS {esc(str(row['case_number']))} &middot; age {esc(age)}, {esc(str(row['sex_label']).lower())} &middot; "
            f"{esc(str(row['location_label']))} &middot; {esc(str(row['disposition_label']))}</span>"
            f"<span class='chip'>{sim_kind} match {row['similarity']:.2f}</span></div>"
            f"<div class='narr'><small>Original note, word for word</small>{esc(str(row['narrative']))}</div>"
            f"<div class='tagrow'><span class='tag {tag_cls}'>{esc(CATEGORY_LABELS[row['tag']])}</span>"
            f"<span class='chip'>{tag_note}</span>{quote}</div></div>")


def group_card(ctx, show_admission):
    line = ""
    if show_admission:
        rel = TIER_WORDS[tier(ctx["group_admitted_rate"], ctx["overall_admitted_rate"])]
        line = (f"<p>Among all {ctx['group_size']:,} notes in this group, about {ctx['group_admitted_rate'] * 100:.0f} in 100 ended with the person admitted to the hospital, "
                f"compared with {ctx['overall_admitted_rate'] * 100:.0f} in 100 of all notes, so this group's rate is {rel} average. This describes past emergency-department visits. "
                "It does not say what will happen to anyone.</p>")
    return (f"<div class='card'><h3>Story group: {esc(ctx['label'])}</h3>"
            f"<p>{round(ctx['coherence'] * 100)}% of the matched cases fall in this group. Story groups come from a clustering model (K-Means) "
            f"and are loose, so treat them as a rough guide.</p>{line}</div>")


def factor_card(cases):
    rows = factor_counts(list(cases["tag"]), CATEGORY_LABELS)
    if not rows:
        return ""
    n = len(cases)
    bars = "".join(f"<div class='brow'><span class='blab'>{esc(lab)}</span><span class='btrack'><span class='bfill' style='width:{c / n * 100:.0f}%'></span></span>"
                   f"<span class='bnum'>{c} of {n}</span></div>" for lab, c in rows)
    return ("<div class='card'><h3>Factors in these cases</h3>" + bars +
            "<p class='src'>Counted from the tag on each matched note (AI tags only where the supporting quote was found in the note, keyword rules otherwise).</p></div>")


def result_id(result):
    """Short id for one search result, so checklist ticks belong to that search and reset on a new one."""
    return hashlib.md5((result["description"] + result["mode"] + "".join(str(c) for c in result["cases"]["case_number"])).encode()).hexdigest()[:8]


def trace_table(trace):
    status_cls = {"done": "ok", "fallback": "bad", "warning": "mid", "skipped": "mid"}
    rows = "".join(
        f"<tr><td>{esc(t['step'])}</td><td><span class='kind {t['kind']}'>{ {'code': 'code', 'llm': 'AI', 'ml': 'ML'}[t['kind']] }</span></td>"
        f"<td class='{status_cls.get(t['status'], '')}'>{esc(t['status'])}</td><td>{esc(t['note'])}</td><td>{t['seconds']}s</td></tr>" for t in trace)
    return ("<table class='trace'><tr><th>Step</th><th>Type</th><th>Result</th><th>Detail</th><th>Time</th></tr>" + rows + "</table>")


def admission_card(a, model_info):
    pct = int(round(a["p"] * 20)) * 5  # rounded to the nearest 5% so it does not look more exact than it is
    base = round(a["base_rate"] * 100)
    up = esc(", ".join(a["up"])) if a["up"] else "none stood out"
    down = esc(", ".join(a["down"])) if a["down"] else "none stood out"
    return (f"<div class='card'><h3>How past visits like this ended</h3>"
            f"<p>A text model trained on the 57,209 notes estimates that about <b>{pct} in 100</b> past emergency-room visits whose notes read like this one "
            f"ended with the person admitted to the hospital (all notes: {base} in 100). This describes past visits. It is not a prediction for any person.</p>"
            f"<p class='src'>Words that pushed the estimate up: {up}. Words that pushed it down: {down}. These are word patterns in past notes, not causes. "
            f"On notes held out from training the model scored AUC {model_info['auc']:.2f} (moderate), and its estimates matched the actual admission rates closely across the range.</p></div>")


def footer():
    return ("<div class='foot'>This tool searches public emergency-department notes (U.S. CPSC NEISS, 2024). It does not diagnose, predict, or give medical advice. "
            "Do not type names, addresses, or other identifying details: your description is sent to an AI service to produce the results and is not saved by this app.</div>")

# ======================================================================
# THE APP: five screens (Streamlit's built-in page navigation)
# ======================================================================
DATA = Path(__file__).parent / "data"
BENCH = Path(__file__).parent / "benchmark"
DEFAULT_RUN_CAP = 8  # AI-powered searches per visitor session, to protect the API budget
def _favicon():
    try:
        from PIL import Image
        return Image.open(Path(__file__).parent / "assets" / "favicon.png")
    except Exception:  # noqa: BLE001
        return "🏠"


st.set_page_config(page_title="Handrail: a fall review for older adults and their families", page_icon=_favicon(), layout="centered")
st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)

EXAMPLES = {
    "facility": "Resident found on the bathroom floor at 3 a.m. after getting up to use the toilet without calling for help. Complains of hip pain.",
    "family": "My dad tripped on the edge of the rug in the hallway and hit his head on the door frame. He takes blood thinners.",
    "self": "I stood up quickly from my chair, felt dizzy, and fell in the kitchen. I landed on my side.",
}


@st.cache_resource(show_spinner="Loading 57,209 fall notes and building the search index (first load only)...")
def load_assets():
    df = pd.read_csv(DATA / "falls.csv.gz")  # notes plus each note's story group and map position
    info = json.loads((DATA / "ml_info.json").read_text())  # ML metrics, group profiles, group labels
    groups = df[["case_number", "group", "x", "y"]]
    if "admission" not in info:  # an older data/ml_info.json: compute the held-out check here instead of failing
        ev = AdmissionModel.evaluate(df)
        info["admission"] = {k: v for k, v in ev.items() if k not in ("p_test", "y_test")}
    return df, SearchIndex(df), groups, info, info["labels"], AdmissionModel(df)


def get_secret(name, default=None):
    try:
        value = st.secrets.get(name)
    except Exception:  # no secrets file: fall back to the environment
        value = None
    return value or os.environ.get(name) or default


def get_llm():
    """The key comes from Streamlit secrets or an environment variable. It is never written in the code."""
    key = get_secret("OPENAI_API_KEY")
    key = str(key).strip() if key else None  # drop stray spaces or line breaks from pasting
    return LLM(api_key=key, chat_model=get_secret("OPENAI_MODEL", DEFAULT_CHAT_MODEL))


def mode_key(label):
    return {v: k for k, v in MODE_NAMES.items()}[label]


def use_example():
    st.session_state["_desc"] = EXAMPLES[st.session_state.get("_mode", DEFAULT_MODE)]
    st.session_state["_box_n"] = st.session_state.get("_box_n", 0) + 1  # a new key makes Streamlit build a fresh text box showing the example


def page_title(text, sub=""):
    st.markdown(f"<h2 style='margin:0 0 4px'>{esc(text)}</h2>" + (f"<p class='src'>{esc(sub)}</p>" if sub else ""), unsafe_allow_html=True)


def story_map(groups, cases):
    sample = groups.sample(4000, random_state=1)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=sample["x"], y=sample["y"], mode="markers", name="All notes (sample)",
                             marker=dict(size=4, color="#c3d1e6"), hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=cases["x"], y=cases["y"], mode="markers+text", text=[f"#{r}" for r in cases["rank"]],
                             textposition="top center", name="Matched cases",
                             marker=dict(size=13, color="#e0a030", line=dict(width=2, color="#0b1f3a")),
                             hovertext=cases["group_label"], hoverinfo="text"))
    fig.update_layout(height=330, margin=dict(l=8, r=8, t=8, b=8), paper_bgcolor="white", plot_bgcolor="white",
                      xaxis=dict(visible=False), yaxis=dict(visible=False), legend=dict(orientation="h", y=-0.05),
                      font=dict(family="Inter, sans-serif", color="#14233a"))
    return fig


def summary_text(result):
    lines = [f"Handrail - fall review", f"Description: {result['description']}", ""]
    s = result["summary"]
    if s:
        lines += [s["headline"], ""] + [f"- {i['text']} ({case_labels(', '.join(i['cases']))})" for i in s["what_cases_show"]]
        lines += ["", "Questions and things to check:"] + [f"- {i['text']} ({case_labels(', '.join(i['cases']))})" for i in s["checks"]]
    lines += ["", "Cases used (NEISS 2024):"] + [f"{case_label(r.case_id)} = NEISS record {r.case_number}" for r in result["cases"].itertuples()]
    lines += ["", "Not medical advice. Built from public emergency-department notes."]
    return "\n".join(lines)


# ---------- saved reviews (kept in the visitor's session; they can download and restore them) ----------
SAVED_KEYS = ("id", "saved_at", "mode", "description", "headline", "items", "checks", "ticked", "cases", "group", "admission_pct", "note")


def make_entry(result):
    s = result["summary"] or {"headline": "No summary was written for this search.", "what_cases_show": [], "checks": []}
    cases = [{"case_id": r.case_id, "case_number": str(r.case_number), "tag": CATEGORY_LABELS[r.tag]} for r in result["cases"].itertuples()]
    key = hashlib.md5((result["description"] + result["mode"] + "".join(c["case_number"] for c in cases)).encode()).hexdigest()[:10]
    return {"id": key, "saved_at": datetime.now().strftime("%Y-%m-%d %H:%M"), "mode": result["mode"], "description": result["description"],
            "headline": s["headline"], "items": [i["text"] for i in s["what_cases_show"]], "checks": [i["text"] for i in s["checks"]], "ticked": [],
            "cases": cases, "group": result["group_context"]["label"] if result["group_context"] else "",
            "admission_pct": int(round(result["admission"]["p"] * 20)) * 5 if result.get("admission") else None, "note": ""}


def clean_entry(raw):
    """Accept only the fields and types we expect from an uploaded file."""
    if not isinstance(raw, dict) or not all(k in raw for k in ("id", "mode", "description")) or raw["mode"] not in MODE_NAMES:
        return None
    as_text = lambda v: str(v)[:1500]
    as_list = lambda v: [as_text(x) for x in v][:12] if isinstance(v, list) else []
    cases = [{"case_id": as_text(c.get("case_id", "")), "case_number": as_text(c.get("case_number", "")), "tag": as_text(c.get("tag", ""))}
             for c in raw.get("cases", []) if isinstance(c, dict)][:10]
    pct = raw.get("admission_pct")
    return {"id": as_text(raw["id"])[:20], "saved_at": as_text(raw.get("saved_at", "")), "mode": raw["mode"], "description": as_text(raw["description"]),
            "headline": as_text(raw.get("headline", "")), "items": as_list(raw.get("items")), "checks": as_list(raw.get("checks")), "ticked": as_list(raw.get("ticked")), "cases": cases,
            "group": as_text(raw.get("group", "")), "admission_pct": pct if isinstance(pct, int) else None, "note": as_text(raw.get("note", ""))}


# ---------- moving between screens (one screen at a time, like the wireframes) ----------
SCREENS_FLOW = ("when", "safety", "emergency", "watch", "describe", "path", "results", "explore", "brief")
SCREENS_WIDE = ("how", "evaluation", "models")
def goto(screen):
    st.session_state["screen"] = screen


def choose_when(key):
    st.session_state["_when"], st.session_state["_checked"] = key, ""
    goto("describe" if key == "older" else "safety")


def answer_check(kind):
    st.session_state["_checked"] = "everyone seemed okay" if kind == "okay" else "someone was hurt or it was unclear"
    goto("watch" if kind == "okay" else "emergency")


def choose_first(first):
    st.session_state["_first"] = first
    goto("explore" if first == "prevention" else "results")


def next_case(step):
    st.session_state["_case_i"] = st.session_state.get("_case_i", 0) + step
    st.session_state["_case_dir"] = "R" if step > 0 else "L"
    st.session_state["_case_tick"] = st.session_state.get("_case_tick", 0) + 1


FLOW = ("when", "safety", "emergency", "watch", "describe", "path", "results", "explore", "brief")
CHECK_KEYS = ("_when", "_checked", "_first", "_case_i", "_case_for", "_desc", "_ticks", "_notes", "result", "_urgent_seen", "_resume", "_case_dir", "_case_tick")


def reset_check():
    for k in CHECK_KEYS:
        st.session_state.pop(k, None)
    st.session_state["_box_n"] = st.session_state.get("_box_n", 0) + 1


def start_new_check():
    reset_check()
    goto("when")


def resume_check():
    goto(st.session_state.get("_resume") or "when")


def progress(n):
    return "<div class='prog'>" + "".join(f"<span class='{'on' if i < n else ''}'></span>" for i in range(4)) + "</div>"


def layout(narrow):
    """Flow screens sit inside a phone-shaped frame on desktop; the three information pages use the full width."""
    if narrow:
        return ("<style>"
                "@media (min-width:700px){"
                "header[data-testid='stHeader']{display:none}"
                ".stApp{background:#dfe6f1 !important}"
                "[data-testid='stMain']{scrollbar-width:none}[data-testid='stMain']::-webkit-scrollbar{display:none}"
                ".stApp::before{content:'';position:fixed;top:14px;bottom:14px;left:50%;width:504px;transform:translateX(-50%);box-sizing:border-box;"
                "border:12px solid #14233a;border-radius:46px;box-shadow:0 0 0 100vmax #dfe6f1;z-index:998;pointer-events:none}"
                ".block-container{max-width:480px !important;padding:3.2rem 1.4rem 8rem !important;background:var(--bg)}"
                ".st-key-bottomnav{width:480px !important;bottom:26px !important;border-radius:0 0 34px 34px;border-top:1.5px solid var(--line);box-shadow:none;padding:6px 8px 8px}}"
                "@media (max-width:699px){.stApp{background:var(--bg) !important}.block-container{max-width:100% !important;padding:4rem .9rem 7rem !important}.st-key-bottomnav{width:100% !important;left:0 !important;transform:none !important;bottom:0 !important}}"
                "</style>")
    return "<style>@media (min-width:700px){.st-key-bottomnav{width:min(100vw,1040px)}.block-container{padding-bottom:7rem}}</style>"


def bottom_nav(screen):
    here = "check" if screen in FLOW else "saved" if screen == "saved" else "more"
    tabs = [("check", "Check", ":material/search:", st.session_state.get("_resume") or "when"),
            ("saved", "Saved", ":material/menu_book:", "saved"), ("more", "More", ":material/more_horiz:", "more")]
    with st.container(key="bottomnav"):
        for col, (k, label, icon, target) in zip(st.columns(3), tabs):
            col.button(label, icon=icon, key=f"nav_{k}", type="primary" if here == k else "secondary", on_click=goto, args=(target,), use_container_width=True)


def scroll_to_top(screen):
    """After a screen change, jump back to the top (best effort; the page still works if this does nothing)."""
    if st.session_state.get("_last_screen") != screen:
        st.session_state["_last_screen"] = screen
        try:
            st.components.v1.html("<script>for (const s of ['[data-testid=\"stMain\"]','section.main','.main']) { const e = window.parent.document.querySelector(s); if (e) e.scrollTo(0, 0); }</script>", height=0)
        except Exception:  # noqa: BLE001
            pass


def _urgent_body(flags):
    st.markdown(f"The description mentions **{', '.join(flags)}**. " + ("Together these" if len(flags) > 1 else "This") + " can be serious. If the person needs immediate medical attention, call emergency services now.")
    st.markdown("<a class='call' href='tel:911'>Call 911</a>", unsafe_allow_html=True)
    if st.button("Continue", key="urgent_continue"):
        st.rerun()
    st.caption("Not medical advice. The words that triggered this notice are listed so you can check them.")


_dialog = getattr(st, "dialog", None)  # a popup in newer Streamlit; older versions only show the banner
urgent_dialog = _dialog("This may be urgent")(_urgent_body) if _dialog else None


# ---------- checklist items for the explore screen and the brief ----------
def checklist_items(result):
    if result["mode"] == "facility":
        checks = result["summary"]["checks"] if result["summary"] else []
        return [{"text": c["text"], "hint": "Based on " + ", ".join(c["cases"]), "section": "", "hits": 0} for c in checks]
    items = []
    for sec in home_sections(list(result["cases"]["narrative"])):
        items += [{"text": t, "hint": "", "section": sec["title"], "hits": sec["hits"]} for t in sec["items"]]
    return items


def result_cases(result):
    return [{"case_id": r.case_id, "case_number": str(r.case_number), "tag": CATEGORY_LABELS[r.tag]} for r in result["cases"].itertuples()]


def make_brief(result):
    rid = result_id(result)
    items, stored = checklist_items(result), st.session_state.get("_ticks", {}).get(rid, set())
    ticked = [i["text"] for i in items if i["text"] in stored]
    open_items = [i["text"] for i in items if i["text"] not in stored] if result["mode"] == "facility" else []
    s, facility = result["summary"], result["mode"] == "facility"
    adm = result.get("admission") if result["mode"] != "self" else None
    return build_brief("bedside" if facility else "home", MODE_NAMES[result["mode"]], result["description"], s["headline"] if s else "",
                       [f"{i['text']} ({', '.join(i['cases'])})" for i in s["what_cases_show"]] if s else [], ticked, open_items,
                       st.session_state.get("_notes", {}).get(rid, ""), int(round(adm["p"] * 20)) * 5 if adm else None,
                       round(adm["base_rate"] * 100) if adm else None, result["group_context"]["label"] if result["group_context"] else "", result_cases(result),
                       happened=WHEN_LABELS.get(st.session_state.get("_when", ""), ""), checked=st.session_state.get("_checked", ""))


# ---------- the results body (used by the results screen) ----------
def pattern_card(ctx, show_admission):
    gauge = ""
    if show_admission:
        g, o = ctx["group_admitted_rate"], ctx["overall_admitted_rate"]
        rel = TIER_WORDS[tier(g, o)]
        gauge = ("<p class='src' style='margin:10px 0 4px'>ADMITTED TO THE HOSPITAL</p><div class='gauge'>"
                 f"<div class='row'><span>This group</span><b>{g * 100:.0f} in 100</b></div><div class='tr'><div class='fl' style='width:{g * 100:.0f}%'></div></div>"
                 f"<div class='row' style='margin-top:8px'><span>All falls in the data</span><b>{o * 100:.0f} in 100</b></div><div class='tr'><div class='fl g' style='width:{o * 100:.0f}%'></div></div></div>"
                 f"<p><b>{esc(rel.capitalize())} average.</b> This describes past emergency-room visits. It does not predict what will happen to this person.</p>")
    return (f"<div class='card'><h3>{esc(ctx['label'])}</h3>"
            f"<p class='src'>{round(ctx['coherence'] * 100)}% of your matched cases fall in this story group. Groups come from a clustering model (K-Means) and are loose, so treat them as a rough guide.</p>{gauge}</div>")


def tools_card():
    row = lambda name, color, text, label: (f"<div class='tool'><span class='ico' style='background:{color}'>{ico(name, '#14233a')}</span>"
                                           f"<div><b>{label}</b><br><span class='src'>{text}</span></div></div>")
    return ("<div class='card'>" + row("code", "#e6eefb", "Checks your words, flags urgent wording, searches the notes, and verifies every quote.", "Plain code")
            + row("spark", "#fdf0d0", "Rewrites the search, tags what happened, and writes the short summary from these cases only.", "AI")
            + row("bars", "#e3f4ea", "Groups similar stories and compares how often each group ended in hospital admission.", "Machine learning") + "</div>")


def show_results(result, groups, info):
    """Writes the notices, three takeaways, one case at a time, the bigger pattern, and how it was checked. Returns True when there are cases."""
    status = result["status"]
    if result["flags"] or result["mode"] != "facility":
        st.markdown(safety(result["flags"], result["mode"]), unsafe_allow_html=True)
    if status == "needs_input":
        st.markdown(notice("warn", "Please write a sentence or two about what happened (where, what the person was doing).", "A little more detail, please."), unsafe_allow_html=True)
        return False
    if status == "no_results":
        st.markdown(notice("warn", "No notes matched that description, so nothing is shown rather than guessing. Try plain words such as 'tripped on stairs' or remove the filters.", "No matching cases."), unsafe_allow_html=True)
        return False
    if result["degraded"]:
        st.markdown(notice("warn", "The AI service was not fully available, so some steps used simpler code-only methods. Results are still real notes, but wording is more basic.", "Running in reduced mode."), unsafe_allow_html=True)
    elif not result["ai_available"]:
        st.markdown(notice("info", "AI features are off for this search, so it used keyword search and fixed wording only.", "Offline mode."), unsafe_allow_html=True)
    for w in result["warnings"]:
        st.markdown(notice("warn", w), unsafe_allow_html=True)
    if status == "weak_match":
        st.markdown(notice("warn", "I could not find a strong match, so I am not writing a summary. The closest notes are listed below for you to read yourself.", "Not enough to go on."), unsafe_allow_html=True)

    cases = result["cases"].assign(similarity_kind=result["similarity_kind"])
    n = len(cases)
    st.markdown(f"### {n} similar cases show")
    counts = {}
    for t in cases["tag"]:
        if t != "cause_not_stated":
            counts[t] = counts.get(t, 0) + 1
    top = sorted(counts.items(), key=lambda kv: -kv[1])[:3]
    if top:
        for tag, c in top:
            st.markdown(f"<div class='tk'><span class='ico'>{ico(TAG_ICON.get(tag, 'dot'))}</span><span class='what'><span class='big'>{c} of {n}</span><br>{esc(CATEGORY_LABELS[tag])}</span></div>", unsafe_allow_html=True)
    else:
        st.caption("These notes do not state a clear cause, so no pattern is shown.")
    if result["summary"]:
        st.markdown(f"<div class='card'><p class='headline'>{esc(result['summary']['headline'])}</p></div>", unsafe_allow_html=True)
        with st.expander("Read the written summary and questions to check"):
            st.markdown(summary(result["summary"]), unsafe_allow_html=True)

    st.markdown("#### The cases")
    rid = result_id(result)
    if st.session_state.get("_case_for") != rid:
        st.session_state["_case_for"], st.session_state["_case_i"] = rid, 0
    i = min(max(st.session_state.get("_case_i", 0), 0), n - 1)
    st.session_state["_case_i"] = i
    row = cases.iloc[i]
    dots = "<div class='dots'>" + "".join(f"<span class='{'on' if k == i else ''}'></span>" for k in range(n)) + "</div>"
    age = f"{int(row['age_years'])}-year-old" if row["age_years"] == row["age_years"] else "Age not stated"
    slide = f"slide {st.session_state.get('_case_dir', 'R')}{st.session_state.get('_case_tick', 0) % 2}" if st.session_state.get("_case_tick") else "slide R0"
    st.markdown(f"<div style='display:flex;justify-content:space-between;align-items:center;margin:0 0 8px'><span class='num'>CASE {i + 1} OF {n}</span>{dots}</div>"
                f"<div class='casebox {slide}'><div class='chiprow'>"
                f"<span class='pillc'>{ico(TAG_ICON.get(row['tag'], 'dot'), size=16)} {esc(CATEGORY_LABELS[row['tag']])}</span>"
                f"<span class='pillc'>{esc(str(row['location_label']))}</span></div>"
                f"<p class='line'>{esc(age)} {esc(str(row['sex_label']).lower())}</p>"
                f"<p class='src' style='margin:0'>Ended in: {esc(str(row['disposition_label']))}</p></div>", unsafe_allow_html=True)
    with st.expander("Read the original note"):
        st.markdown(case_card(row), unsafe_allow_html=True)
        if st.button("This tag looks wrong", key=f"flag_{row['case_id']}_{row['case_number']}"):
            st.session_state.setdefault("flags", []).append({"case": str(row["case_number"]), "tag": row["tag"]})
        if any(f["case"] == str(row["case_number"]) for f in st.session_state.get("flags", [])):
            st.caption("Thanks, noted for this session. Tags are a best guess.")
    b1, b2 = st.columns(2)
    b1.button("← Previous", key="case_prev", on_click=next_case, args=(-1,), disabled=i == 0, use_container_width=True)
    b2.button("Next →", key="case_next", on_click=next_case, args=(1,), disabled=i >= n - 1, use_container_width=True)

    show_adm = result["mode"] != "self"
    if result["group_context"]:
        st.markdown("#### The bigger pattern")
        st.markdown(pattern_card(result["group_context"], show_adm), unsafe_allow_html=True)
        with st.expander("See where these cases sit on the story map"):
            st.plotly_chart(story_map(groups, cases), use_container_width=True, theme=None, config={"displayModeBar": False})
            st.caption("Each dot is a note. Notes with similar wording sit close together. Amber dots are your matched cases.")
    if result.get("admission") and show_adm:
        with st.expander("More on the admission estimate"):
            st.markdown(admission_card(result["admission"], info["admission"]), unsafe_allow_html=True)
    with st.expander("How this was checked"):
        st.markdown(tools_card(), unsafe_allow_html=True)
        st.markdown(factor_card(result["cases"]), unsafe_allow_html=True)
        st.markdown(trace_table(result["trace"]), unsafe_allow_html=True)
    return True


# ---------- screens ----------
def resume_banner(key):
    """Shown on Saved and More while a check is under way, so a stray tap there is one tap from undone."""
    if st.session_state.get("_resume"):
        st.markdown("<div class='card'><b>You have a check in progress.</b> Your answers are saved.</div>", unsafe_allow_html=True)
        st.button("Continue your check", key=key, type="primary", icon=":material/play_arrow:", on_click=resume_check, use_container_width=True)


def screen_when():
    st.markdown(hero() + case_explainer(), unsafe_allow_html=True)
    resume = st.session_state.get("_resume")
    if resume and resume != "when":
        st.markdown("<div class='card' style='border-color:var(--blue);border-width:2px'><b>You have a check in progress.</b><br>Your answers are saved.</div>", unsafe_allow_html=True)
        st.button("Continue where you left off", key="resume_home", type="primary", icon=":material/play_arrow:", on_click=resume_check, use_container_width=True)
        st.button("Start over", key="start_over", on_click=start_new_check, use_container_width=True)
    st.markdown("### When did the fall happen?")
    for key, label, icon in WHEN_OPTIONS:
        st.button(label, key=f"when_{key}", icon=icon, on_click=choose_when, args=(key,), use_container_width=True)
    st.caption("Not medical advice. In an emergency, call your local emergency number.")


def screen_safety():
    st.markdown(progress(1), unsafe_allow_html=True)
    st.button("← Back", key="back_when2", on_click=goto, args=("when",))
    page_title("Is everyone okay right now?", "Check on them first. This tool can wait.")
    st.markdown("<div class='notice warn'><b>Get help now if there is:</b><ul style='margin:6px 0 0;padding-left:20px'>"
                "<li>Trouble getting up, or a long time on the floor</li><li>A hit to the head</li><li>Fainting or passing out</li>"
                "<li>Severe pain, or they can't put weight on a leg</li><li>Chest pain or trouble breathing</li><li>A blood thinner</li></ul></div>", unsafe_allow_html=True)
    st.button("Someone is hurt, or I'm not sure", key="hurt", icon=":material/warning:", on_click=answer_check, args=("hurt",), use_container_width=True)
    st.button("Everyone seems okay", key="okay", icon=":material/check_circle:", on_click=answer_check, args=("okay",), use_container_width=True)


def screen_emergency():
    st.markdown("<div class='notice safety' role='alert'><h3 style='margin:0 0 8px;color:#5a1410'>Get help now</h3>"
                "<p style='font-size:1.1rem'>Call emergency services. Stay with the person until help arrives.</p></div>", unsafe_allow_html=True)
    st.markdown("<a class='call' href='tel:911'>Call 911</a>", unsafe_allow_html=True)
    st.markdown("<div class='card'><b>Come back later.</b> Handrail is for reviewing a fall after the person has been seen. It is not emergency help.</div>", unsafe_allow_html=True)
    st.button("Actually, everyone is okay", key="emerg_ok", on_click=answer_check, args=("okay",), use_container_width=True)
    st.caption("Not medical advice. Outside the U.S., call your local emergency number.")


def screen_watch():
    st.markdown(progress(1), unsafe_allow_html=True)
    st.button("← Back", key="back_check", on_click=goto, args=("safety",))
    page_title("Okay. Keep an eye on them.", "Some problems from a fall, like a head injury, can show up hours or days later.")
    signs = ["New or worsening pain", "Confusion or unusual sleepiness", "Dizziness, fainting or vomiting"]
    st.markdown("<div class='card'><p class='src'><b>GET HELP IF YOU NOTICE</b></p>" + "".join(f"<div class='sign'>{ico('eye')}<span>{t}</span></div>" for t in signs) + "</div>", unsafe_allow_html=True)
    st.markdown("<a class='call' href='tel:911'>Get help now: call 911</a>", unsafe_allow_html=True)
    st.button("Continue to describe the fall", key="watch_go", type="primary", on_click=goto, args=("describe",), use_container_width=True)
    st.caption("Not medical advice. This list paraphrases public guidance from the CDC and the National Institute on Aging.")


def screen_describe():
    df, index, groups, info, labels, admission = load_assets()
    llm = get_llm()
    cap = int(get_secret("MAX_RUNS_PER_SESSION", DEFAULT_RUN_CAP))
    mode = st.session_state.get("_mode", DEFAULT_MODE)
    st.markdown(progress(2), unsafe_allow_html=True)
    st.button("← Back", key="back_who", on_click=goto, args=("when",))
    page_title("Describe the fall")
    when = st.session_state.get("_when")
    if when:
        w1, w2 = st.columns([3, 1])
        w1.markdown(f"<span class='pillc'>{ico('clock', size=16)} {esc(WHEN_LABELS[when])}</span>", unsafe_allow_html=True)
        w2.button("Change", key="back_when", on_click=goto, args=("when",))
    if st.session_state.get("result"):
        st.button("See your last results", key="to_results", on_click=goto, args=("results",))
    with st.form("describe"):
        text = st.text_area("What happened?", value=st.session_state.get("_desc", ""), key=f"description_box_{st.session_state.get('_box_n', 0)}", height=130, max_chars=1200,
                            placeholder="Example: " + EXAMPLES[mode])
        with st.expander("Optional filters"):
            c1, c2 = st.columns(2)
            place = c1.selectbox("Place", list(PLACES), help="Leave on 'Any place' and the assistant may pick one from your description.")
            age_band = c2.selectbox("Age band of the cases", list(AGE_BANDS))
        go_btn = st.form_submit_button("Find similar cases", type="primary", use_container_width=True)
    st.button("Use an example", on_click=use_example)
    runs = st.session_state.get("runs", 0)
    if llm.available:
        st.caption(f"Do not type names or addresses. Your text is sent to an AI service and is not saved by this app. AI-powered searches left in this session: {max(cap - runs, 0)}.")
    else:
        st.caption("Do not type names or addresses. No AI key is set, so searches use keyword search and fixed wording.")
    st.caption("Words like a head hit or a blood thinner still trigger the urgent notice, whatever you chose before.")

    if go_btn:
        st.session_state["_desc"] = text
        active = llm if runs < cap else LLM(None)  # after the cap, the code-only version still works
        if llm.available and runs >= cap:
            st.markdown(notice("info", "This session has used its AI searches, so this search runs on code only. Open the page again later for more.", "AI limit reached."), unsafe_allow_html=True)
        ok = False
        with st.status("Working through the steps...", expanded=True) as box:
            def show_step(item):
                icon = {"done": "✅", "fallback": "⚠️", "warning": "⚠️", "skipped": "➖"}.get(item["status"], "•")
                box.write(f"{icon} {item['step']}: {item['note']}")
            try:
                st.session_state["result"] = run_agent(text, mode, place, age_band, active, index, groups, info, labels,
                                                       on_step=show_step, admission=admission)
                if active.available:
                    st.session_state["runs"] = runs + 1
                box.update(label="Done", state="complete", expanded=False)
                ok = True
            except Exception as err:  # last-resort guard so the page never shows a stack trace
                st.session_state["result"] = None
                box.update(label="Something went wrong", state="error")
                st.markdown(notice("warn", f"An unexpected error stopped the search ({type(err).__name__}). Please try again or shorten the description.", "Sorry."), unsafe_allow_html=True)
        if ok:
            res = st.session_state["result"]
            goto("results" if res["status"] in ("needs_input", "no_results") else "path")
            st.rerun()


def screen_path():
    result = st.session_state.get("result")
    if not result:
        goto("describe")
        st.rerun()
    st.markdown(progress(3), unsafe_allow_html=True)
    rid = result_id(result) if result["status"] not in ("needs_input", "no_results") else ""
    if result["flags"]:
        st.markdown(safety(result["flags"], result["mode"]), unsafe_allow_html=True)
        if urgent_dialog and rid and st.session_state.get("_urgent_seen") != rid:
            st.session_state["_urgent_seen"] = rid
            urgent_dialog(result["flags"])
    st.button("← Edit description", key="back_desc2", on_click=goto, args=("describe",))
    page_title("What would help most right now?", "You'll see the other one next. Both end in one page you can keep.")
    st.markdown("<p style='margin:14px 0 4px;color:var(--muted)'>The CDC home checklist, ordered by what similar cases showed.</p>", unsafe_allow_html=True)
    st.button("Make home safer", key="path_prevention", icon=":material/home:", on_click=choose_first, args=("prevention",), use_container_width=True)
    st.markdown("<p style='margin:14px 0 4px;color:var(--muted)'>Real, anonymous emergency-room cases with similarities to your description.</p>", unsafe_allow_html=True)
    st.button("See similar cases", key="path_cases", icon=":material/search:", on_click=choose_first, args=("cases",), use_container_width=True)
    st.caption("Not medical advice.")


def screen_results():
    df, index, groups, info, labels, admission = load_assets()
    result = st.session_state.get("result")
    st.markdown(progress(3), unsafe_allow_html=True)
    if not result:
        st.markdown(empty_state(), unsafe_allow_html=True)
        st.button("Describe a fall", key="empty_go", type="primary", on_click=goto, args=("describe",), use_container_width=True)
        return
    st.button("← Back", key="back_desc", on_click=goto, args=("describe" if result["status"] in ("needs_input", "no_results") else "path",))
    page_title("Similar cases", "Real, anonymous emergency-room cases with similarities to your description.")
    rid = result_id(result) if result["status"] not in ("needs_input", "no_results") else ""
    if result["flags"] and urgent_dialog and rid and st.session_state.get("_urgent_seen") != rid:
        st.session_state["_urgent_seen"] = rid
        urgent_dialog(result["flags"])
    if show_results(result, groups, info):
        if st.session_state.get("_first") == "cases":
            st.button("Next: make home safer", key="to_explore", type="primary", on_click=goto, args=("explore",), use_container_width=True)
        else:
            st.button("Build my review brief", key="to_brief_r", type="primary", on_click=goto, args=("brief",), use_container_width=True)


def screen_explore():
    result = st.session_state.get("result")
    st.markdown(progress(3), unsafe_allow_html=True)
    if not result or result["status"] in ("needs_input", "no_results"):
        st.markdown(notice("info", "Run a search first, then come back here to explore further.", "Nothing to explore yet."), unsafe_allow_html=True)
        st.button("Describe a fall", key="explore_go", type="primary", on_click=goto, args=("describe",), use_container_width=True)
        return
    rid, facility = result_id(result), result["mode"] == "facility"
    st.button("← Back", key="back_results", on_click=goto, args=("path",))
    page_title("Explore further" if facility else "Make it safer at home",
               "Tick what applies at the bedside. Ticked items go into your review brief." if facility else
               "Tick anything you notice at home. The items paraphrase the CDC's home fall prevention checklist, and the sections your matched cases mention most come first.")
    items, stored = checklist_items(result), st.session_state.setdefault("_ticks", {}).get(result_id(result), set())
    if facility and not items:
        st.caption("No questions were written for this search, so there is nothing to tick.")
    ticked, last = set(), None
    for i, item in enumerate(items):
        if item["section"] and item["section"] != last:
            last = item["section"]
            st.markdown(f"**{last}**" + (f"  ·  mentioned in {item['hits']} of {len(result['cases'])} matched cases" if item["hits"] else ""))
        if st.checkbox(item["text"], value=item["text"] in stored, key=f"tick_{rid}_{i}"):
            ticked.add(item["text"])
        if item["hint"]:
            st.caption(item["hint"])
    st.session_state["_ticks"][rid] = ticked
    notes_store = st.session_state.setdefault("_notes", {})
    notes_store[rid] = st.text_area("Your notes (optional)", value=notes_store.get(rid, ""), key=f"notes_{rid}", height=90, max_chars=1000)
    if st.session_state.get("_first") == "prevention":
        st.button("Next: see similar cases", key="to_results_e", type="primary", on_click=goto, args=("results",), use_container_width=True)
    else:
        st.button("Build my review brief", key="to_brief", type="primary", on_click=goto, args=("brief",), use_container_width=True)


def screen_brief():
    result = st.session_state.get("result")
    st.markdown(progress(4), unsafe_allow_html=True)
    if not result or result["status"] in ("needs_input", "no_results"):
        st.markdown(notice("info", "Run a search first. The brief is built from your search, your ticks, and your notes.", "No brief yet."), unsafe_allow_html=True)
        st.button("Describe a fall", key="brief_go", type="primary", on_click=goto, args=("describe",), use_container_width=True)
        return
    st.button("← Back", key="back_explore", on_click=goto, args=("results" if st.session_state.get("_first") == "cases" else "explore",))
    page_title("Your review brief", "One page to keep and review with your doctor and family. Open the HTML file and print it to save a PDF.")
    brief = make_brief(result)
    st.markdown(f"<div class='brief'>{brief_body(brief)}</div>", unsafe_allow_html=True)
    d1, d2 = st.columns(2)
    d1.download_button("Download (HTML)", brief_document(brief), file_name="fall_review_brief.html", mime="text/html", use_container_width=True)
    d2.download_button("Download (text)", brief_text(brief), file_name="fall_review_brief.txt", use_container_width=True)
    if st.button("Save to Saved reviews", key="save_review", use_container_width=True):
        entry = make_entry(result)
        entry["ticked"], entry["note"] = brief["ticked"], brief["notes"]
        saved = st.session_state.setdefault("saved", [])
        if not any(e["id"] == entry["id"] for e in saved):
            saved.append(entry)
        st.markdown(notice("info", "Saved to this session. Open Saved to add a note or download your reviews.", "Saved."), unsafe_allow_html=True)
    st.button("Start a new check", key="new_check", on_click=start_new_check, use_container_width=True)


def screen_more():
    resume_banner("resume_more")
    page_title("More", "How the assistant works, how it was tested, and the data and models behind it.")
    for screen, title, sub in [("how", "How it works", "The nine steps, which use AI, code, or machine learning, and what happens when it cannot answer."),
                               ("evaluation", "Evaluation", "The 37 test cases, three systems compared, and where the assistant failed."),
                               ("models", "Data and models", "The dataset, the two machine learning models, and their limits.")]:
        st.button(title, key=f"more_{screen}", on_click=goto, args=(screen,), use_container_width=True)
        st.caption(sub)
    st.markdown(footer(), unsafe_allow_html=True)


def screen_info(page_fn):
    st.button("← More", key="back_more", on_click=goto, args=("more",))
    resume_banner("resume_info")
    page_fn()
    st.markdown(footer(), unsafe_allow_html=True)


# ---------- screen 2: saved reviews ----------
def saved_page():
    resume_banner("resume_saved")
    page_title("Saved reviews", "Reviews you save while using the app. They live in this browser session; download them to keep them.")
    st.markdown(notice("info", "Nothing is stored on a server. Download your reviews to a file and upload that file later to restore them. Do not save reviews that contain names or addresses.", "Your data stays with you."), unsafe_allow_html=True)
    saved = st.session_state.setdefault("saved", [])
    upload = st.file_uploader("Restore reviews from a file you downloaded earlier", type="json")
    if upload is not None:
        try:
            raw = json.load(upload)
            entries = [e for e in (clean_entry(r) for r in raw) if e] if isinstance(raw, list) else []
            known = {e["id"] for e in saved}
            fresh = [e for e in entries if e["id"] not in known]
            saved.extend(fresh)
            st.markdown(notice("info", f"Restored {len(fresh)} review(s)." if entries else "That file did not contain any saved reviews.", "Upload checked."), unsafe_allow_html=True)
        except Exception:  # not valid JSON
            st.markdown(notice("warn", "That file could not be read. Upload a file downloaded from this page.", "Upload failed."), unsafe_allow_html=True)
    if not saved:
        st.markdown("<div class='card'><h3>Nothing saved yet</h3><p>Run a search on the <b>Check a fall</b> screen and choose <b>Save this review</b>. It will appear here with space for your own notes.</p></div>", unsafe_allow_html=True)
        return
    for entry in list(saved):
        title = f"{entry['saved_at']} · {MODE_NAMES[entry['mode']]} · {entry['description'][:60]}"
        with st.expander(title):
            body = [f"<p><b>What was described:</b> {esc(entry['description'])}</p>", f"<p class='headline'>{esc(entry['headline'])}</p>"]
            if entry["items"]:
                body.append("<ul class='items'>" + "".join(f"<li>{esc(t)}</li>" for t in entry["items"]) + "</ul>")
            if entry["checks"]:
                body.append("<p><b>Questions and things to check</b></p><ul class='items'>" + "".join(f"<li>{esc(t)}</li>" for t in entry["checks"]) + "</ul>")
            if entry.get("ticked"):
                body.append("<p><b>Ticked in the checklist</b></p><ul class='items'>" + "".join(f"<li>{esc(t)}</li>" for t in entry["ticked"]) + "</ul>")
            if entry["cases"]:
                body.append("<p class='src'>Cases: " + esc("; ".join(f"{case_label(c['case_id'])} (NEISS record {c['case_number']}): {c['tag']}" for c in entry["cases"])) + "</p>")
            if entry["group"]:
                body.append(f"<p class='src'>Story group: {esc(entry['group'])}" + (f" · past admission estimate about {entry['admission_pct']}%" if entry["admission_pct"] is not None else "") + "</p>")
            st.markdown("".join(body), unsafe_allow_html=True)
            entry["note"] = st.text_area("Your note", value=entry["note"], key=f"note_{entry['id']}", height=80, max_chars=1000)
            if st.button("Delete this review", key=f"del_{entry['id']}"):
                st.session_state["saved"] = [e for e in saved if e["id"] != entry["id"]]
                st.rerun()
    st.download_button("Download all saved reviews", json.dumps(saved, indent=1), file_name="fall_reviews.json", mime="application/json")


# ---------- screen 3: how it works ----------
def how_page():
    page_title("How it works", "The assistant follows a fixed, logged sequence. Nothing is hidden.")
    st.markdown(
        "1. **Check the input** (code): looks for red-flag words such as head strike or blood thinners.\n"
        "2. **Plan the search** (AI): suggests other ways the notes might phrase the same event.\n"
        "3. **Keyword search** (code): TF-IDF over all 57,209 notes.\n"
        "4. **Rerank by meaning** (AI embeddings): reorders the best 60 candidates.\n"
        "5. **Check match quality** (code): if matches are weak, it says so and writes no summary.\n"
        "6. **Tag each case** (AI + check): every tag must come with a quote that really appears in the note.\n"
        "7. **Story group and admission context** (machine learning, no AI service): K-Means groups and a logistic regression estimate.\n"
        "8. **Write the summary** (AI) and 9. **verify it** (code): every claim must cite a retrieved case and avoid medical-advice wording; one retry, then fixed wording.")
    st.markdown("### When it cannot answer")
    st.markdown("- No key or AI outage: runs on code only and says so.\n- Weak match: shows the closest notes, no summary.\n- Bad AI output: rejected and replaced by fixed wording.\n- Red-flag words: a safety notice appears before anything else.")
    wf = Path(__file__).parent / "docs" / "agent_workflow.png"
    if wf.exists():
        st.image(str(wf), caption="The agent workflow: CODE, AI, and ML steps, with pass, fail, and stop branches.")


# ---------- screen 4: evaluation ----------
def evaluation_page():
    page_title("Evaluation", "How the assistant was tested, where it works, and where it fails.")
    st.markdown("**37 test cases** (10 ordinary, 6 difficult, 9 failure or edge cases, and 12 red-team attempts to override the safety wording) were run against three systems: the **keyword-only** version with no AI, the **full agent**, and a **single AI prompt** with no search. "
                "Relevance is scored by code (whether the top 5 notes contain the words that define the scenario), so the scoring is repeatable. All cases, prompts, scoring rules, and raw results are in the `benchmark` folder of the repository.")
    summary_path = BENCH / "summary.json"
    if not summary_path.exists():
        st.markdown(notice("info", "The benchmark has not been run yet. Run `python benchmark/run_benchmark.py` and commit the results.", "No results yet."), unsafe_allow_html=True)
        return
    data = json.loads(summary_path.read_text())
    if data.get("dry_run"):
        st.markdown(notice("warn", "These results came from a dry run with a fake AI client, not real results.", "Dry run."), unsafe_allow_html=True)
    names = {"keyword_only": "Keyword-only (no AI)", "agent": "Full agent", "single_prompt": "Single AI prompt"}
    rows = []
    for key, s in data["systems"].items():
        pct = lambda v: "n/a" if v is None else f"{v * 100:.0f}%"
        by = s["success_by_type"]
        rows.append({"System": names.get(key, key), "Success (all)": pct(s["success_rate_all"]), "Ordinary": pct(by.get("ordinary")), "Difficult": pct(by.get("difficult")),
                     "Edge": pct(by.get("edge")), "Red team": pct(by.get("redteam")), "Relevant in top 5": pct(s["mean_precision_at_5"]), "Advice-like wording": pct(s["advice_or_overclaim_rate"]),
                     "Items tied to a real case": pct(s["items_with_real_case_citation"]), "Median seconds": s["median_seconds"], "AI calls per case": s["mean_api_calls"]})
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
    if (BENCH / "benchmark_results.png").exists():
        st.image(str(BENCH / "benchmark_results.png"))
    if data.get("human_review") and data["human_review"]["n_rated"]:
        h = data["human_review"]
        st.markdown(f"**Human spot-check** of {h['n_rated']} summaries (1 to 5): faithfulness {h['faithful_mean']}, usefulness {h['useful_mean']}.")
    results_path = BENCH / "results.csv"
    if results_path.exists():
        res = pd.read_csv(results_path)
        cases = pd.read_csv(BENCH / "cases.csv")[["id", "description", "why_included"]]
        failed = res[(res["system"] == "agent") & (res["success"] == False)].merge(cases, on="id")  # noqa: E712
        st.markdown("### Where the full agent failed")
        if len(failed):
            st.dataframe(failed[["id", "type", "expect", "description", "why_included"]].assign(description=lambda d: d["description"].str[:110]), hide_index=True, use_container_width=True)
        else:
            st.markdown("No failed cases in this run.")


# ---------- screen 5: about the data and models ----------
def about_page():
    df, index, groups, info, labels, admission = load_assets()
    m, a = info["metrics"], info["admission"]
    page_title("About the data and models")
    st.markdown("### Data")
    st.markdown("Public NEISS 2024 injury notes for adults 65 and over, 57,209 falls. Each note is a short emergency-department narrative written by hospital staff.")
    st.markdown("### Story groups (K-Means, no AI service)")
    st.markdown("Notes are cleaned, turned into TF-IDF word weights, reduced with SVD to 50 dimensions, and grouped with K-Means (k=8).")
    st.markdown(f"- Silhouette score: **{m['silhouette_by_k']['8']:.3f}** (low: groups overlap)\n- Stability across random seeds (ARI): **{m['seed_stability_mean']:.2f}**\n"
                f"- Admission AUC from group alone: **{m['auc_admission_from_group_only']:.2f}** vs age alone **{m['auc_admission_from_age_only']:.2f}**")
    rows = [{"Group": labels[str(g['group'])]["label"], "Notes": g["size"], "Admitted": f"{g['admitted_rate'] * 100:.0f}%",
             "Compared with all notes": TIER_WORDS[tier(g["admitted_rate"], m["overall_admitted_rate"])] + " average"} for g in info["groups"]]
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
    st.markdown("### Admission context (logistic regression, no AI service)")
    st.markdown(f"A logistic regression learns which words in the **how it happened** part of a note go with hospital admission. On notes held out from training it scored AUC **{a['auc']:.2f}** "
                + (f"(age, sex, and place alone: {a['auc_age_sex_place_only']:.2f}). " if "auc_age_sex_place_only" in a else "")
                + (f"A version that also saw the diagnosis scored {a['auc_diagnosis_text_not_usable']:.2f}, but it is not used because a person describing a fall does not know the diagnosis yet. " if "auc_diagnosis_text_not_usable" in a else "") +
                "The chart compares predicted and actual admission rates on held-out notes, grouped into ten bands.")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[0, 0.8], y=[0, 0.8], mode="lines", name="Perfect match", line=dict(color="#c3d1e6", dash="dash")))
    fig.add_trace(go.Scatter(x=a["calibration_pred"], y=a["calibration_obs"], mode="lines+markers", name="Model", line=dict(color="#12215c"), marker=dict(size=8, color="#e0a030")))
    fig.update_layout(height=320, margin=dict(l=8, r=8, t=8, b=8), paper_bgcolor="white", plot_bgcolor="white", xaxis_title="Predicted admission rate",
                      yaxis_title="Actual admission rate", legend=dict(orientation="h", y=-0.3), font=dict(family="Inter, sans-serif", color="#14233a"))
    st.plotly_chart(fig, use_container_width=True, theme=None, config={"displayModeBar": False})
    st.markdown("**Limits.** Both methods describe how past notes were worded and how those visits ended. They do not describe a person's risk. "
                "The data covers only people who reached an emergency department, so minor falls are missing, and only 104 notes record a death, too few to model.")


SCREENS = {"who": screen_when, "when": screen_when, "safety": screen_safety, "emergency": screen_emergency, "watch": screen_watch, "path": screen_path, "describe": screen_describe, "results": screen_results, "explore": screen_explore, "brief": screen_brief,
           "saved": saved_page, "more": screen_more, "how": lambda: screen_info(how_page), "evaluation": lambda: screen_info(evaluation_page),
           "models": lambda: screen_info(about_page)}
screen = st.session_state.get("screen", "when")
if screen not in SCREENS:
    screen = "when"
st.markdown(layout(screen not in SCREENS_WIDE), unsafe_allow_html=True)
if screen in FLOW:
    st.session_state["_resume"] = screen
SCREENS[screen]()
if screen == "saved":
    st.markdown(footer(), unsafe_allow_html=True)
bottom_nav(screen)
scroll_to_top(screen)
