"""Rendering helpers. Every dynamic value is HTML-escaped before display."""

import html
import re

import streamlit as st

from src.reasoning import HEADINGS, LegalAnalysis
from src.language import lang_code


def esc(value):
    return html.escape(str(value if value is not None else ""))


def _html(markup: str):
    if hasattr(st, "html"):
        st.html(markup)
    else:
        st.markdown(markup, unsafe_allow_html=True)


def _tidy_legal(text: str) -> str:
    """Display-only cleanup of PDF artefacts ("officer ’s" -> "officer’s")."""
    return re.sub(r"\s+([’'])s\b", r"\1s", text or "")


# ---------------------------------------------------------------------------
def render_header(strings):
    st.markdown(
        f"""
        <div class="bn-header">
            <div class="bn-mark" aria-hidden="true">ब</div>
            <div>
                <div class="bn-brand">BoloNyay <span class="bn-brand-hi">बोलो न्याय</span></div>
                <div class="bn-tagline">{esc(strings["tagline_hi"])}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_welcome(strings):
    st.markdown(
        f"""
        <div class="bn-welcome">
            <h2>{esc(strings["welcome_title"])}</h2>
            <p>{esc(strings["welcome_text"])}</p>
            <div class="bn-coverage">{esc(strings["coverage_note"])}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_disclaimer(strings):
    st.markdown(f'<div class="bn-disclaimer">{esc(strings["disclaimer"])}</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
def _list(items, numbered=False, css=""):
    if not items:
        return ""
    tag = "ol" if numbered else "ul"
    return f'<{tag} class="{css}">' + "".join(f"<li>{esc(i)}</li>" for i in items) + f"</{tag}>"


def _section(title, body, css=""):
    if not body:
        return ""
    return f'<div class="bn-sec {css}"><div class="bn-sec-title">{esc(title)}</div>{body}</div>'


def render_analysis(analysis: LegalAnalysis, strings):
    """The structured answer: explanation and official statutory text clearly separated."""
    h = HEADINGS[lang_code(analysis.language)]
    hindi = lang_code(analysis.language) == "hi"
    parts = [f'<div class="bn-answer" lang="{"hi" if hindi else "en"}">']
    if not analysis.generated:
        parts.append(f'<div class="bn-notice">{esc(strings["evidence_only"])}</div>')
    if analysis.summary:
        parts.append(f'<div class="bn-summary">{esc(analysis.summary)}</div>')

    if analysis.missing_facts:
        parts.append(
            f'<div class="bn-followup"><div class="bn-followup-title">❓ {esc(h["missing_facts"])}</div>'
            f'<div class="bn-followup-hint">{esc(strings["followup_prompt"])}</div>'
            f'{_list(analysis.missing_facts, numbered=True)}'
            f'<div class="bn-followup-hint">{esc(strings["answer_followup"])}</div></div>'
        )

    parts.append(_section(h["facts"], _list(analysis.facts), "bn-facts"))
    parts.append(_section(h["assumptions"], _list(analysis.assumptions), "bn-assume"))
    parts.append(_section(h["issues"], _list(analysis.issues)))

    cards = []
    for a in analysis.applicable:
        why = (f'<div class="bn-why"><span class="bn-tag bn-tag-simple">{esc(h["explanation"])}</span>'
               f'<p>{esc(a.why)}</p></div>') if a.why else ""
        official = esc(_tidy_legal(a.official_text))
        cards.append(
            f'<div class="bn-prov">'
            f'<div class="bn-prov-head"><span class="bn-cite">{esc(a.citation)}</span>'
            f'<span class="bn-prov-title">{esc(_tidy_legal(a.heading))}</span>'
            f'<span class="bn-verified">{esc(strings["verified_badge"])}</span></div>'
            f'{why}'
            f'<details class="bn-official"><summary><span class="bn-tag bn-tag-law">{esc(h["official_text"])}</span> '
            f'{esc(strings["show_official"])}</summary>'
            f'<div class="bn-official-note">{esc(strings["official_note"])}</div>'
            f'<blockquote lang="en">{official}</blockquote></details>'
            f'</div>'
        )
    if cards:
        parts.append(_section(h["applicable"], "".join(cards)))
    elif analysis.structured and analysis.generated:
        parts.append(_section(h["applicable"], f'<p class="bn-muted">{esc(strings["applied_none"])}</p>'))

    parts.append(_section(h["next_steps"], _list(analysis.next_steps, numbered=True, css="bn-steps"), "bn-next"))
    parts.append(_section(h["possible_outcomes"], _list(analysis.possible_outcomes), "bn-outcomes"))
    if analysis.related:
        items = [f"{r['citation']} — {_tidy_legal(r['heading'])}" if r["verified"] else f"{r['label']} ({h['unverified']})"
                 for r in analysis.related]
        parts.append(_section(h["related"], _list(items), "bn-related"))
    if analysis.not_covered:
        parts.append(_section(h["not_covered"], _list(analysis.not_covered), "bn-warn"))
    if analysis.unverified_citations:
        parts.append(_section(h["unverified"], f'<p>{esc(strings["unverified_note"])}</p>'
                                               + _list(analysis.unverified_citations), "bn-warn"))
    if not analysis.structured and not cards:
        pass  # summary already holds the model's unstructured text
    parts.append(f'<div class="bn-small">{esc(h["disclaimer"])}</div></div>')
    _html("".join(p for p in parts if p))


# ---------------------------------------------------------------------------
def render_sources(sources, strings):
    if not sources:
        return
    with st.expander(strings["sources"]):
        for index, source in enumerate(sources, start=1):
            url = source.get("official_url", "")
            meta = [f'{esc(strings["pdf_page"])} {esc(source.get("page", "?"))}']
            if source.get("edition"):
                meta.append(esc(source["edition"]))
            if source.get("via"):
                meta.append(f'{esc(strings["matched_by"])}: {esc(source["via"])}')
            link = (f' · <a href="{esc(url)}" target="_blank" rel="noopener">{esc(strings["official_source"])}</a>'
                    if url.startswith("https://") else "")
            badge = (f'<span class="bn-badge-omitted">{esc(strings["omitted"])}</span>'
                     if source.get("status") == "omitted" else "")
            heading = _tidy_legal(source.get("heading", ""))
            st.markdown(
                f"""
                <div class="bn-source">
                    <div class="bn-source-title">[S{esc(source.get("id", index))}] {esc(source.get("citation") or source.get("source", ""))}{" — " + esc(heading) if heading else ""} {badge}</div>
                    <div class="bn-source-meta">{" · ".join(meta)}{link}</div>
                    <div class="bn-source-label">{esc(HEADINGS["en"]["official_text"])}</div>
                    <div class="bn-source-content" lang="en">{esc(_tidy_legal(source.get("content", "")))}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_agent_trace(response_data, strings):
    trace = response_data.get("trace", [])
    if not trace:
        return
    with st.expander(strings["agent_trace"]):
        st.markdown(f"**{strings['intent']}:** {esc(response_data.get('intent', ''))}")
        st.markdown(f"**{strings['verification']}:** {esc(response_data.get('verification', ''))}")
        for item in trace:
            st.markdown(
                f"""
                <div class="bn-agent-step">
                    <strong>{esc(item.get("agent", ""))}</strong>
                    <div><b>Action:</b> {esc(item.get("action", ""))}</div>
                    <div><b>Observation:</b> {esc(item.get("observation", ""))}</div>
                    <div><b>Decision:</b> {esc(item.get("decision", ""))}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        timings = response_data.get("timings", {})
        if timings:
            st.caption(" · ".join(f"{esc(k)}: {esc(v)}s" for k, v in timings.items()))


def render_agent_progress_stepper(steps, strings):
    if not steps:
        return
    icons = {"pending": "○", "active": "●", "completed": "✓", "error": "×"}
    labels = strings.get("steps", {})
    rows = []
    for step in steps:
        status = step.get("status", "pending")
        status = status if status in icons else "pending"
        label = labels.get(step.get("id"), step.get("label", ""))
        duration = step.get("duration")
        detail = f'<div class="bn-progress-detail">{esc(duration)}s</div>' if duration is not None else ""
        rows.append(
            f'<div class="bn-progress-row {status}"><div class="bn-progress-dot">{icons[status]}</div>'
            f'<div><div class="bn-progress-label">{esc(label)}</div>{detail}</div></div>'
        )
    _html(f'<div class="bn-agent-progress">{"".join(rows)}</div>')
