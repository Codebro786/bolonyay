
import streamlit as st

THEME_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Noto+Sans+Devanagari:wght@400;500;600;700&display=swap');

:root {
    --green: #1F4D3A;
    --green-light: #2E6B50;
    --green-dark: #173B2D;
    --ivory: #FBF7EE;
    --card: #FFFDF8;
    --surface: #F1EADA;
    --saffron: #E8932E;
    --ink: #1E2A24;
    --muted: #758078;
    --border: #E7E1D4;
}

html, body, [class*="css"] {
    font-family: 'Inter', 'Noto Sans Devanagari', sans-serif;
    color: var(--ink);
}

.stApp {
    background: var(--ivory);
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: var(--green-dark);
}

[data-testid="stSidebar"] * {
    color: #FFFDF8;
}

.block-container {
    max-width: 900px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

#MainMenu, footer {
    visibility: hidden;
}

h1, h2, h3 {
    color: var(--green-dark);
    letter-spacing: -0.03em;
}

.bn-header {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 18px 0 24px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 24px;
}

.bn-mark {
    width: 48px;
    height: 48px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 15px;
    background: var(--green);
    color: white;
    font-size: 25px;
    font-weight: 800;
}

.bn-brand {
    color: var(--green-dark);
    font-size: 25px;
    font-weight: 800;
    line-height: 1.1;
}

.bn-tagline {
    color: var(--muted);
    font-size: 13px;
    margin-top: 5px;
}

.bn-welcome {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 28px;
    margin: 20px 0;
    box-shadow: 0 5px 20px rgba(31, 77, 58, 0.05);
}

.bn-welcome h2 {
    margin: 0 0 10px;
    font-size: 26px;
}

.bn-welcome p {
    color: var(--muted);
    line-height: 1.7;
    margin: 0;
}

.bn-source {
    border: 1px solid #E4DCC8;
    border-radius: 10px;
    padding: 12px 14px;
    margin: 10px 0;
    background: #FFFDF8;
}
.bn-source-title { font-weight: 700; color: #1F4D3A; line-height: 1.4; }
.bn-source-meta { font-size: 12px; color: #6B6A60; margin: 4px 0 8px; }
.bn-source-meta a { color: #1F4D3A; }
.bn-source-label {
    font-size: 11px; font-weight: 700; letter-spacing: .04em; text-transform: uppercase;
    color: #8A6A2F; margin-bottom: 4px;
}
.bn-source-content {
    font-family: Georgia, "Noto Serif", serif; font-size: 14px; line-height: 1.6;
    white-space: pre-wrap; overflow-wrap: anywhere; max-height: 320px; overflow-y: auto;
    border-left: 3px solid #E4DCC8; padding-left: 10px; color: #2B2B26;
}
.bn-badge-omitted {
    display: inline-block; font-size: 11px; font-weight: 600; color: #8A2B1F;
    background: #FBE4DF; border-radius: 6px; padding: 1px 6px; margin-left: 4px;
}
.bn-disclaimer {
    background: #FFF3DF;
    border-left: 4px solid var(--saffron);
    border-radius: 10px;
    padding: 13px 16px;
    color: #72501F;
    font-size: 13px;
    line-height: 1.6;
    margin: 18px 0;
}

.bn-user-message {
    background: var(--green);
    color: white;
    border-radius: 18px 18px 4px 18px;
    padding: 15px 18px;
    margin: 12px 0 12px auto;
    max-width: 85%;
    line-height: 1.7;
    overflow-wrap: anywhere;
}

.bn-assistant-message {
    background: var(--card);
    border: 1px solid var(--border);
    color: var(--ink);
    border-radius: 4px 18px 18px 18px;
    padding: 18px;
    margin: 12px auto 18px 0;
    max-width: 95%;
    line-height: 1.8;
    overflow-wrap: anywhere;
}

.bn-message-label {
    font-size: 12px;
    font-weight: 700;
    color: var(--green-light);
    margin-bottom: 8px;
}

.stButton > button {
    border-radius: 12px;
    border: 1px solid var(--border);
    font-weight: 600;
    min-height: 44px;
    transition: all 0.2s ease;
}

.stButton > button[kind="primary"] {
    background: var(--green);
    border-color: var(--green);
    color: white;
}

.stButton > button:hover {
    border-color: var(--green-light);
    color: var(--green);
}

.stButton > button[kind="primary"]:hover {
    background: var(--green-light);
    color: white;
}

.stTextInput input, .stTextArea textarea {
    border-radius: 12px;
    border-color: var(--border);
    background: var(--card);
    font-size: 16px;
}

.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: var(--green-light);
    box-shadow: 0 0 0 1px var(--green-light);
}

.stSelectbox > div > div {
    border-radius: 12px;
}

[data-testid="stExpander"] {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
}

[data-testid="stAudioInput"] {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 10px;
}

.stCaption {
    color: var(--muted);
}

hr {
    border-color: var(--border);
}

@media (max-width: 640px) {
    .block-container {
        padding: 1rem 1rem 2rem;
    }

    .bn-header {
        padding: 10px 0 18px;
    }

    .bn-mark {
        width: 42px;
        height: 42px;
        font-size: 22px;
    }

    .bn-brand {
        font-size: 21px;
    }

    .bn-welcome {
        padding: 20px;
        border-radius: 16px;
    }

    .bn-welcome h2 {
        font-size: 22px;
    }

    .bn-user-message {
        max-width: 94%;
    }

    .bn-assistant-message {
        max-width: 100%;
        padding: 15px;
    }
}

/* ---------- BoloNyay 1.0: brand, voice, structured answers ---------- */
.bn-brand-hi { font-family: 'Noto Sans Devanagari', sans-serif; font-weight: 600; color: var(--saffron);
               font-size: .8em; margin-left: 6px; }
.bn-coverage { margin-top: 12px; font-size: 12.5px; color: var(--muted); line-height: 1.6; }
[lang="hi"], .bn-tagline { font-family: 'Noto Sans Devanagari', 'Inter', sans-serif; line-height: 1.75; }

.bn-voice-title { font-size: 18px; font-weight: 700; color: var(--green-dark); }
[data-testid="stAudioInput"] { border: 2px solid var(--green); border-radius: 14px; background: #fff; }
[data-testid="stAudioInput"] button { transform: scale(1.25); }

.bn-answer { font-size: 15.5px; line-height: 1.65; }
.bn-answer p { margin: 4px 0; }
.bn-summary { font-size: 16.5px; font-weight: 500; background: #EEF5F0; border-left: 4px solid var(--green);
              border-radius: 10px; padding: 12px 14px; margin-bottom: 12px; }
.bn-notice { font-size: 12.5px; font-weight: 600; color: #8A6A2F; background: #FFF3DF; border-radius: 8px;
             padding: 6px 10px; margin-bottom: 10px; display: inline-block; }
.bn-sec { margin: 14px 0; }
.bn-sec-title { font-size: 13px; font-weight: 700; letter-spacing: .03em; text-transform: uppercase;
                color: var(--green-light); margin-bottom: 6px; }
[lang="hi"] .bn-sec-title { text-transform: none; letter-spacing: 0; font-size: 14.5px; }
.bn-sec ul, .bn-sec ol { margin: 0 0 0 1.2em; padding: 0; }
.bn-sec li { margin: 3px 0; }
.bn-steps li { margin: 6px 0; font-weight: 500; }
.bn-muted { color: var(--muted); }
.bn-small { font-size: 12px; color: var(--muted); margin-top: 14px; border-top: 1px solid var(--border); padding-top: 10px; }

.bn-followup { background: #FFF8EC; border: 1px solid #F0D9B0; border-radius: 12px; padding: 12px 14px; margin: 10px 0 14px; }
.bn-followup-title { font-weight: 700; color: #8A5A12; }
.bn-followup-hint { font-size: 13px; color: #8A6A2F; margin: 4px 0; }

.bn-prov { border: 1px solid var(--border); border-radius: 12px; background: var(--card); padding: 12px 14px; margin: 10px 0; }
.bn-prov-head { display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px 10px; }
.bn-cite { font-weight: 800; color: var(--green-dark); }
.bn-prov-title { color: var(--ink); font-weight: 500; }
.bn-verified { font-size: 11.5px; font-weight: 600; color: #1F6B3A; background: #E3F2E8; border-radius: 6px; padding: 1px 7px; }
.bn-tag { display: inline-block; font-size: 11px; font-weight: 700; border-radius: 6px; padding: 1px 7px; margin-right: 4px; }
.bn-tag-simple { background: #E8F0FB; color: #24508F; }
.bn-tag-law { background: #F4ECDD; color: #7A5A1F; }
.bn-why { margin-top: 8px; }
.bn-official { margin-top: 8px; }
.bn-official summary { cursor: pointer; font-size: 13.5px; color: var(--green); font-weight: 600; }
.bn-official-note { font-size: 12px; color: var(--muted); margin: 6px 0 2px; }
.bn-official blockquote { font-family: Georgia, "Noto Serif", serif; font-size: 14px; line-height: 1.6;
    margin: 4px 0 0; padding: 8px 12px; border-left: 3px solid #D9C9A6; background: #FBF6EA;
    white-space: pre-wrap; overflow-wrap: anywhere; max-height: 300px; overflow-y: auto; }
.bn-warn { background: #FDF0EE; border-radius: 10px; padding: 8px 12px; }
.bn-warn .bn-sec-title { color: #9A3B2B; }
.bn-related .bn-sec-title { color: var(--muted); }

.bn-agent-progress { display: flex; flex-direction: column; gap: 4px; margin: 4px 0 8px; }
.bn-progress-row { display: flex; gap: 8px; align-items: center; font-size: 13.5px; color: var(--muted); }
.bn-progress-row.active { color: var(--green); font-weight: 600; }
.bn-progress-row.completed { color: var(--ink); }
.bn-progress-dot { width: 18px; text-align: center; }
.bn-progress-detail { font-size: 11.5px; color: var(--muted); }
.bn-agent-step { border-left: 3px solid var(--border); padding: 4px 10px; margin: 8px 0; font-size: 13px; }

[data-testid="stChatInput"] textarea { font-size: 16px; }   /* 16px stops iOS zoom-on-focus */

@media (max-width: 640px) {
    .bn-answer { font-size: 15px; }
    .bn-summary { font-size: 15.5px; }
    .bn-prov { padding: 10px 11px; }
    .stButton > button { min-height: 44px; }                 /* touch-friendly targets */
}
"""


def inject_theme():
    st.markdown(
        f"<style>{THEME_CSS}</style>",
        unsafe_allow_html=True
    )
