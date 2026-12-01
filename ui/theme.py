"""Streamlit theme: Apple-style monochrome with Liquid Glass chrome (see CLAUDE.md "UI rules").

Light canvas #F5F5F7; dark canvas pure #000000 so AMOLED pixels switch off.
One accent (system blue). Glass only on floating chrome: the brand header,
the voice panel frame and the bottom chat-input bar. Answers and legal text sit
on solid surfaces for legibility. Interactive transitions use the iOS curve,
never ease-in-out or linear.
"""

import streamlit as st

TOKENS_LIGHT = """
:root {
  --canvas: #F5F5F7; --surface: #FFFFFF; --surface-2: #FBFBFD;
  --fill: rgba(120,120,128,.12); --fill-strong: rgba(120,120,128,.2);
  --text: #1D1D1F; --text-2: #424245; --muted: #6E6E73;
  --sep: rgba(60,60,67,.14); --accent: #007AFF; --accent-press: #0062CC; --accent-soft: rgba(0,122,255,.10);
  --ok: #248A3D; --ok-soft: rgba(52,199,89,.14); --warn: #B25000; --warn-soft: rgba(255,149,0,.14);
  --bad: #D70015; --bad-soft: rgba(255,59,48,.12);
  --glass-fill: rgba(255,255,255,.65); --glass-rim: rgba(255,255,255,.3); --glass-spec: rgba(255,255,255,.5);
  --glass-edge: rgba(0,0,0,.06); --lift: 0 8px 32px -12px rgba(0,0,0,.18), 0 1px 3px rgba(0,0,0,.06);
}
"""

TOKENS_DARK = """
:root {
  --canvas: #000000; --surface: #1C1C1E; --surface-2: #141416;
  --fill: rgba(118,118,128,.24); --fill-strong: rgba(118,118,128,.36);
  --text: #F5F5F7; --text-2: #D1D1D6; --muted: #98989D;
  --sep: rgba(84,84,88,.55); --accent: #0A84FF; --accent-press: #409CFF; --accent-soft: rgba(10,132,255,.18);
  --ok: #30D158; --ok-soft: rgba(48,209,88,.16); --warn: #FF9F0A; --warn-soft: rgba(255,159,10,.16);
  --bad: #FF453A; --bad-soft: rgba(255,69,58,.16);
  --glass-fill: rgba(28,28,32,.65); --glass-rim: rgba(255,255,255,.14); --glass-spec: rgba(255,255,255,.12);
  --glass-edge: rgba(0,0,0,.6); --lift: 0 10px 40px -12px rgba(0,0,0,.8);
}
"""

THEME_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;500;600;700&display=swap');

:root {
  --font: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "Noto Sans Devanagari",
          system-ui, "Segoe UI", Roboto, sans-serif;
  --ease: cubic-bezier(.32,.72,0,1);
  --spring: cubic-bezier(.34,1.32,.64,1);
}

/* ---------- canvas & type ---------- */
html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] { background: var(--canvas) !important; }
html, body, [class*="css"], .stApp, .stMarkdown, button, input, textarea {
  font-family: var(--font) !important; color: var(--text); -webkit-font-smoothing: antialiased;
}
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li, label,
[data-testid="stWidgetLabel"] p, .stRadio label p { color: var(--text) !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p, .stCaption { color: var(--muted) !important; }
h1, h2, h3 { color: var(--text) !important; font-family: var(--font) !important; font-weight: 700; letter-spacing: -0.02em; }
[lang="hi"] { line-height: 1.75; }
#MainMenu, footer { visibility: hidden; }
[data-testid="stHeader"] { background: transparent !important; }
.block-container { max-width: 820px; padding-top: 1.2rem; padding-bottom: 7rem; }
hr { border-color: var(--sep) !important; }
a { color: var(--accent) !important; }

/* ---------- Liquid Glass (floating chrome only) ---------- */
.bn-header, [data-testid="stBottomBlockContainer"] [data-testid="stChatInput"] {
  background: var(--glass-fill) !important;
  -webkit-backdrop-filter: blur(24px) saturate(180%); backdrop-filter: blur(24px) saturate(180%);
  border: 1px solid var(--glass-rim) !important;
  box-shadow: inset 0 1px 0 var(--glass-spec), 0 0 0 .5px var(--glass-edge), var(--lift) !important;
}

/* header: floating glass pill */
.bn-header {
  position: sticky; top: 10px; z-index: 50; display: flex; align-items: center; gap: 12px;
  padding: 10px 18px 10px 10px; border-radius: 999px; margin: 0 0 18px;
}
.bn-mark {
  width: 44px; height: 44px; display: grid; place-items: center; border-radius: 13px;
  background: var(--text); color: var(--canvas); font-size: 22px; font-weight: 700;
}
.bn-brand { font-size: 20px; font-weight: 700; letter-spacing: -0.02em; color: var(--text); line-height: 1.1; }
.bn-brand-hi { font-weight: 600; color: var(--muted); margin-left: 4px; }
.bn-tagline { font-size: 13px; color: var(--muted); margin-top: 2px; }

/* bottom chat bar */
[data-testid="stBottom"], [data-testid="stBottomBlockContainer"] { background: transparent !important; }
[data-testid="stBottomBlockContainer"] [data-testid="stChatInput"] { border-radius: 28px !important; padding: 4px 6px; }
[data-testid="stChatInput"] > div { background: transparent !important; border: 0 !important; }
[data-testid="stChatInput"] textarea { font-size: 17px !important; color: var(--text) !important; background: transparent !important; }
[data-testid="stChatInputSubmitButton"] {
  background: var(--accent) !important; color: #fff !important; border-radius: 50% !important;
  min-width: 40px; min-height: 40px; transition: transform .35s var(--spring), background-color .2s var(--ease);
}
[data-testid="stChatInputSubmitButton"]:active { transform: scale(.92); }
[data-testid="stChatInputSubmitButton"] svg { fill: #fff !important; color: #fff !important; }

/* ---------- welcome & notices (solid) ---------- */
.bn-welcome { background: var(--surface); border-radius: 22px; padding: 26px 26px 22px; margin: 18px 0; }
.bn-welcome h2 { font-size: clamp(30px, 6vw, 44px) !important; line-height: 1.06; margin: 0 0 12px !important; }
.bn-welcome p { font-size: 18px; color: var(--muted) !important; margin: 0; }
.bn-coverage { margin-top: 14px; font-size: 14px; color: var(--muted); line-height: 1.6; }
.bn-disclaimer { background: var(--warn-soft); color: var(--text); border-radius: 14px; padding: 12px 16px; font-size: 14.5px; margin: 18px 0 8px; }
.bn-voice-title { font-size: 19px; font-weight: 700; letter-spacing: -0.02em; color: var(--text); }

/* ---------- widgets ---------- */
.stButton > button, .stLinkButton > a, [data-testid="stBaseButton-secondary"] {
  min-height: 44px; border-radius: 999px !important; border: 0 !important; background: var(--fill) !important;
  color: var(--text) !important; font-weight: 600; transition: background-color .2s var(--ease), transform .35s var(--spring);
}
.stButton > button:hover, .stLinkButton > a:hover { background: var(--fill-strong) !important; color: var(--text) !important; }
.stButton > button:active, .stLinkButton > a:active { transform: scale(.97); }
.stButton > button[kind="primary"] { background: var(--accent) !important; color: #fff !important; }
.stButton > button p, .stLinkButton > a p { color: inherit !important; }
.stTextInput input, .stTextArea textarea {
  border-radius: 10px !important; border: 0 !important; background: var(--fill) !important; color: var(--text) !important; min-height: 44px;
}
.stRadio [role="radiogroup"] { background: var(--fill); border-radius: 999px; padding: 3px; gap: 0 !important; display: inline-flex; }
.stRadio [role="radiogroup"] > label {
  margin: 0 !important; padding: 8px 16px; min-height: 38px; border-radius: 999px; transition: background-color .3s var(--ease);
}
.stRadio [role="radiogroup"] > label > div:first-child { display: none; }
.stRadio [role="radiogroup"] > label:has(input:checked) { background: var(--surface); box-shadow: 0 1px 4px rgba(0,0,0,.14); }
.stRadio [role="radiogroup"] > label p { font-weight: 600; }

[data-testid="stExpander"] details { border: 0 !important; border-radius: 14px !important; background: var(--surface) !important; }
[data-testid="stExpander"] summary { min-height: 48px; color: var(--accent) !important; }
[data-testid="stExpander"] summary p { color: var(--accent) !important; font-weight: 500; }

/* voice panel: glass frame, solid recorder */
.st-key-voice_panel [data-testid="stVerticalBlockBorderWrapper"] { border-radius: 26px !important; padding: 6px 4px; }
[data-testid="stAudioInput"] { border: 0 !important; border-radius: 999px !important; background: var(--surface) !important; overflow: hidden; }
[data-testid="stAudioInput"] > div { background: transparent !important; }
[data-testid="stAudioInput"] button { min-width: 44px; min-height: 44px; }

[data-testid="stAlert"] { border-radius: 14px !important; border: 0 !important; }

/* ---------- conversation ---------- */
[data-testid="stChatMessage"] { background: transparent !important; padding: 6px 0 !important; gap: 10px; }
[data-testid="stChatMessageAvatarUser"], [data-testid="stChatMessageAvatarAssistant"] {
  background: var(--fill) !important; border-radius: 50% !important; color: var(--text) !important;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] {
  background: var(--accent); border-radius: 22px 22px 6px 22px; padding: 10px 16px;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] * { color: #fff !important; }
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stChatMessageContent"] {
  background: var(--surface); border-radius: 22px; padding: 16px 18px;
}

/* ---------- answer ---------- */
.bn-answer { font-size: 16.5px; line-height: 1.6; }
.bn-answer p { margin: 4px 0; }
.bn-summary { font-size: 20px; font-weight: 600; letter-spacing: -0.02em; line-height: 1.4; margin: 2px 0 12px; color: var(--text); }
[lang="hi"] .bn-summary, .bn-summary[lang="hi"] { letter-spacing: 0; line-height: 1.65; }
.bn-notice { font-size: 14.5px; color: var(--text); background: var(--warn-soft); border-radius: 12px; padding: 10px 14px; margin: 8px 0; }
.bn-sec { margin: 16px 0; padding-top: 14px; border-top: .5px solid var(--sep); }
.bn-sec-title { font-size: 17px; font-weight: 600; letter-spacing: -0.01em; color: var(--text); margin-bottom: 8px; }
.bn-sec ul, .bn-sec ol { margin: 0 0 0 1.2em; padding: 0; }
.bn-sec li { margin: 4px 0; }
.bn-steps li { margin: 8px 0; }
.bn-muted { color: var(--muted); }
.bn-small { font-size: 13.5px; color: var(--muted); margin-top: 14px; border-top: .5px solid var(--sep); padding-top: 10px; }
.bn-followup { background: var(--fill); border-radius: 14px; padding: 14px 16px; margin: 10px 0 14px; }
.bn-followup-title { font-weight: 600; color: var(--text); }
.bn-followup-hint { font-size: 14px; color: var(--muted); margin: 4px 0; }

.bn-prov { border: .5px solid var(--sep); border-radius: 14px; background: var(--surface-2); padding: 14px 16px; margin: 10px 0; }
.bn-prov-head { display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px 10px; }
.bn-cite { font-weight: 600; font-size: 14px; color: var(--accent); background: var(--accent-soft); border-radius: 999px; padding: 3px 10px; }
.bn-prov-title { color: var(--text); font-weight: 600; }
.bn-verified { font-size: 12.5px; font-weight: 500; color: var(--ok); background: var(--ok-soft); border-radius: 999px; padding: 2px 9px; }
.bn-tag { display: inline-block; font-size: 12.5px; font-weight: 500; border-radius: 999px; padding: 2px 9px; margin-right: 4px; background: var(--fill); color: var(--text-2); }
.bn-why { margin-top: 8px; color: var(--text-2); }
.bn-official { margin-top: 8px; }
.bn-official summary { cursor: pointer; font-size: 15px; color: var(--accent); font-weight: 500; min-height: 44px; display: flex; align-items: center; }
.bn-official-note { font-size: 13px; color: var(--muted); margin: 6px 0 2px; }
.bn-official blockquote { font-size: 15.5px; line-height: 1.7; margin: 6px 0 0; padding: 12px 14px; border: 0; border-radius: 10px;
  background: var(--surface); color: var(--text); white-space: pre-wrap; max-height: 420px; overflow: auto; }
.bn-warn { background: var(--bad-soft); border-radius: 12px; padding: 10px 14px; }

.bn-source { border-radius: 14px; background: var(--surface-2); padding: 12px 14px; margin: 8px 0; }
.bn-source-title { font-weight: 600; color: var(--text); line-height: 1.4; }
.bn-source-meta { font-size: 13px; color: var(--muted); margin: 4px 0 8px; }
.bn-source-label { font-size: 13px; color: var(--muted); }
.bn-source-content { font-size: 15px; line-height: 1.65; white-space: pre-wrap; color: var(--text); }
.bn-badge-omitted { font-size: 12px; background: var(--fill); border-radius: 999px; padding: 1px 8px; }

.bn-agent-progress { display: flex; flex-direction: column; gap: 6px; margin: 4px 0 8px; background: var(--surface); border-radius: 18px; padding: 14px 16px; }
.bn-progress-row { display: flex; gap: 10px; align-items: center; font-size: 15px; color: var(--muted); }
.bn-progress-row.active { color: var(--accent); font-weight: 600; }
.bn-progress-row.completed { color: var(--text); }
.bn-progress-dot { width: 20px; text-align: center; }
.bn-progress-detail { font-size: 13px; color: var(--muted); }
.bn-agent-step { border-left: 3px solid var(--sep); padding: 4px 10px; margin: 8px 0; font-size: 14px; }

/* answer HTML rendered via st.html sits outside the markdown container */
[data-testid="stHtml"], [data-testid="stHtml"] li, .bn-answer, .bn-answer li, .bn-followup li { color: var(--text); }

/* ---------- chat bar: round mic button beside the text box ---------- */
[data-testid="stBottom"] > div { background: linear-gradient(to top, var(--canvas) 62%, color-mix(in srgb, var(--canvas) 0%, transparent)) !important; }
[data-testid="stBottomBlockContainer"] { padding-top: 22px !important; padding-bottom: 18px !important; }
[data-testid="stBottomBlockContainer"] [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; align-items: center; gap: 10px !important; }
[data-testid="stBottomBlockContainer"] [data-testid="stColumn"]:first-child { flex: 0 0 56px !important; width: 56px !important; min-width: 56px !important; }
[data-testid="stBottomBlockContainer"] [data-testid="stColumn"]:last-child { flex: 1 1 auto !important; min-width: 0 !important; width: auto !important; }
[data-testid="stBottomBlockContainer"] [data-testid="stAudioInput"] {
  width: 56px !important; height: 56px !important; border-radius: 50% !important; overflow: hidden !important; padding: 0 !important;
  background: var(--accent) !important; border: 0 !important; display: flex !important; align-items: center; justify-content: flex-start;
  box-shadow: 0 6px 20px -6px color-mix(in srgb, var(--accent) 70%, transparent);
  transition: transform .35s var(--spring);
}
[data-testid="stBottomBlockContainer"] [data-testid="stAudioInput"]:active { transform: scale(.94); }
[data-testid="stBottomBlockContainer"] [data-testid="stAudioInput"] > div { background: transparent !important; padding: 0 !important; margin: 0 !important; height: 56px; border: 0 !important; }
[data-testid="stBottomBlockContainer"] [data-testid="stAudioInput"] button {
  width: 56px !important; height: 56px !important; min-width: 56px !important; margin: 0 !important; padding: 0 !important;
  color: #FFFFFF !important; background: transparent !important; flex-shrink: 0;
}
[data-testid="stBottomBlockContainer"] [data-testid="stAudioInput"] button svg { width: 28px !important; height: 28px !important; fill: #FFFFFF !important; color: #FFFFFF !important; }
[data-testid="stBottomBlockContainer"] [data-testid="stAudioInput"] canvas,
[data-testid="stBottomBlockContainer"] [data-testid="stAudioInput"] [data-testid="stAudioInputWaveSurfer"],
[data-testid="stBottomBlockContainer"] [data-testid="stAudioInput"] [data-testid="stAudioInputWaveformTimeCode"] { display: none !important; }
/* recording: turn red so it is obvious the mic is live */
[data-testid="stBottomBlockContainer"] [data-testid="stAudioInput"]:has(button[aria-label*="top" i]) { background: var(--bad) !important; }

/* ---------- Streamlit widgets in dark mode (its own theme is light) ---------- */
[data-testid="stChatInput"] textarea::placeholder { color: var(--muted) !important; opacity: 1 !important; }
[data-testid="stCaptionContainer"] { opacity: 1 !important; }
[data-testid="stAudioInput"] *, [data-testid="stSpinner"] *, [data-testid="stAlert"] * { color: inherit; }
[data-testid="stSpinner"], [data-testid="stSpinner"] p { color: var(--text) !important; }
[data-testid="stAlert"] p { color: var(--text) !important; }
.stButton > button { color: var(--text) !important; }
[data-testid="stChatMessageAvatarUser"] svg, [data-testid="stChatMessageAvatarAssistant"] svg { color: var(--text) !important; fill: var(--text) !important; }
[data-testid="stExpander"] svg { color: var(--accent) !important; fill: var(--accent) !important; }
audio { color-scheme: inherit; }

/* toolbar stays one row on phones */
[data-testid="stHorizontalBlock"]:has(.st-key-theme_toggle) { flex-wrap: nowrap !important; gap: 6px !important; }
[data-testid="stHorizontalBlock"]:has(.st-key-theme_toggle) > [data-testid="stColumn"] { min-width: 0 !important; width: auto !important; flex: 1 1 auto !important; }
[data-testid="stHorizontalBlock"]:has(.st-key-theme_toggle) .stButton > button, [data-testid="stHorizontalBlock"]:has(.st-key-theme_toggle) .stLinkButton > a { padding: 0 12px; white-space: nowrap; }
[data-testid="stChatInput"] [data-baseweb], [data-testid="stChatInput"] textarea { border: 0 !important; box-shadow: none !important; background: transparent !important; }

@media (max-width: 640px) {
  [data-testid="stHorizontalBlock"]:has(.st-key-theme_toggle) > [data-testid="stColumn"]:last-child { display: none; }
  [data-testid="stHorizontalBlock"]:has(.st-key-theme_toggle) > [data-testid="stColumn"]:first-child { flex: 0 0 auto !important; }
  [data-testid="stHorizontalBlock"]:has(.st-key-theme_toggle) .stRadio [role="radiogroup"] > label { padding: 8px 10px; }
  .block-container { padding-left: 1rem; padding-right: 1rem; }
  .bn-header { top: 6px; padding: 8px 14px 8px 8px; }
  .bn-brand { font-size: 18px; }
  .bn-welcome { padding: 20px 18px; }
  .bn-welcome p { font-size: 16.5px; }
  .bn-summary { font-size: 18.5px; }
}
@media (prefers-reduced-motion: reduce) { * { transition-duration: .01ms !important; } }
"""


def inject_theme(dark: bool = False):
    css = (TOKENS_DARK if dark else TOKENS_LIGHT) + THEME_CSS
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
