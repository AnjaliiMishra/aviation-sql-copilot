import html
import os
import re
import time

import pandas as pd
import plotly.express as px
import streamlit as st

# On Streamlit Cloud, the API key comes from the app's Secrets.
# Locally it comes from the .env file, so a missing secrets file is fine.
try:
    if "GOOGLE_API_KEY" in st.secrets:
        os.environ["GOOGLE_API_KEY"] = st.secrets["GOOGLE_API_KEY"]
except Exception:
    pass

from agent import agent  # noqa: E402

NAVY = "#0B2545"
TABLEAU_URL = "https://public.tableau.com/app/profile/anjali.mishra2889/viz/india_aviation/MarketOverview"
GITHUB_URL = "https://github.com/AnjaliiMishra/aviation-sql-copilot"

st.set_page_config(
    page_title="Aviation SQL Copilot",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ======================= STYLES =======================
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stMarkdown, input, button, textarea {font-family: 'Inter', sans-serif !important;}
[data-testid="stApp"] {
background-color: #F4F6FA;
background-image: radial-gradient(#D9E0EA 1px, transparent 1px);
background-size: 22px 22px;
}
[data-testid="stHeader"] {display: none;}
#MainMenu, footer {visibility: hidden;}
.block-container {max-width: 1140px; padding-top: 1.4rem; padding-bottom: 3rem;}
/* ---------- Navbar ---------- */
.navbar {display: flex; align-items: center; justify-content: space-between;
background: rgba(255,255,255,0.9); backdrop-filter: blur(8px);
border: 1px solid #E3E8EF; border-radius: 14px; padding: 10px 16px 10px 14px;
margin-bottom: 20px; box-shadow: 0 1px 3px rgba(16,24,40,0.06);}
.brand {display: flex; align-items: center; gap: 10px; font-weight: 700; color: #0B2545; font-size: 16px;}
.brand-mark {width: 34px; height: 34px; border-radius: 10px;
background: linear-gradient(135deg, #0B2545, #1D4E89);
display: flex; align-items: center; justify-content: center;
box-shadow: 0 4px 10px rgba(11,37,69,0.25);}
.brand small {display: block; font-size: 11px; font-weight: 500; color: #8A97A8; margin-top: 1px;}
.nav-links {display: flex; gap: 4px; align-items: center;}
.nav-links a {font-size: 14px; color: #5B6B7F !important; text-decoration: none !important;
padding: 8px 13px; border-radius: 9px; font-weight: 500;}
.nav-links a:hover {background: #F1F4F8; color: #0B2545 !important;}
.nav-links a.active {background: #E6ECF4; color: #0B2545 !important;}
.nav-links a.cta {background: #0B2545; color: #FFFFFF !important; margin-left: 6px;}
.nav-links a.cta:hover {background: #13315C;}
/* ---------- Hero ---------- */
.hero {position: relative; overflow: hidden;
background: linear-gradient(135deg, #0B2545 0%, #13315C 55%, #1D4E89 100%);
border-radius: 22px; padding: 42px 44px 36px; margin-bottom: 22px;
box-shadow: 0 14px 34px rgba(11,37,69,0.28);}
.hero::before {content: ""; position: absolute; right: -90px; top: -110px; width: 360px; height: 360px;
border-radius: 50%; background: radial-gradient(circle, rgba(74,222,128,0.28), transparent 70%);}
.hero::after {content: ""; position: absolute; left: 45%; bottom: -170px; width: 420px; height: 420px;
border-radius: 50%; background: radial-gradient(circle, rgba(184,196,214,0.20), transparent 70%);}
.hero-inner {position: relative; z-index: 1;}
.hero-tag {display: inline-flex; align-items: center; gap: 8px; font-size: 12px; font-weight: 600;
color: #E6ECF4; background: rgba(255,255,255,0.10); border: 1px solid rgba(255,255,255,0.18);
padding: 5px 12px; border-radius: 999px; margin-bottom: 16px;}
.live-dot {width: 7px; height: 7px; border-radius: 50%; background: #4ADE80;
box-shadow: 0 0 0 3px rgba(74,222,128,0.25);}
.hero-title {font-size: 40px; font-weight: 800; letter-spacing: -1.2px; color: #FFFFFF;
line-height: 1.12; margin-bottom: 12px;}
.hero-title span {color: #4ADE80;}
.hero-sub {font-size: 16px; color: #C9D4E3; max-width: 640px; line-height: 1.6;}
.hero-stats {display: flex; gap: 12px; margin-top: 28px; flex-wrap: wrap;}
.hero-stat {background: rgba(255,255,255,0.07); border: 1px solid rgba(255,255,255,0.14);
border-radius: 14px; padding: 12px 18px; min-width: 140px;}
.hero-stat b {display: block; font-size: 22px; color: #FFFFFF; font-weight: 700;}
.hero-stat span {font-size: 12px; color: #B8C4D6;}
/* ---------- Search card ---------- */
[data-testid="stForm"] {background: #FFFFFF; border: 1px solid #E3E8EF; border-radius: 16px;
padding: 16px 18px; box-shadow: 0 6px 20px rgba(16,24,40,0.06);}
[data-testid="stTextInput"] input {font-size: 15px; padding: 13px 14px; border-radius: 11px;
border: 1px solid #D5DCE6; background: #F9FAFC;}
[data-testid="stTextInput"] input:focus {border-color: #0B2545; background: #FFFFFF;
box-shadow: 0 0 0 4px rgba(11,37,69,0.10);}
[data-testid="stFormSubmitButton"] button {height: 48px; border-radius: 11px; font-weight: 600; font-size: 15px;
box-shadow: 0 4px 12px rgba(11,37,69,0.25);}
.section-label {font-size: 12px; font-weight: 700; color: #8A97A8; text-transform: uppercase;
letter-spacing: 0.7px; margin: 18px 0 8px 2px;}
[data-testid="stButtonGroup"] button {border-radius: 999px !important; font-size: 13px !important;
border: 1px solid #D5DCE6 !important; background: #FFFFFF !important; color: #33475B !important;}
[data-testid="stButtonGroup"] button:hover {border-color: #0B2545 !important; color: #0B2545 !important;}
/* ---------- Answer card ---------- */
.answer-card {background: #FFFFFF; border: 1px solid #E3E8EF; border-radius: 16px;
padding: 22px 24px; margin: 24px 0 16px; box-shadow: 0 6px 20px rgba(16,24,40,0.06);
position: relative; overflow: hidden;}
.answer-card::before {content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 5px;
background: linear-gradient(180deg, #4ADE80, #0B2545);}
.answer-head {display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px;}
.answer-label {font-size: 12px; font-weight: 700; color: #8A97A8; text-transform: uppercase; letter-spacing: 0.7px;}
.badge {font-size: 12px; font-weight: 600; color: #15803D; background: #DCFCE7;
padding: 3px 10px; border-radius: 999px;}
.badge.warn {color: #B45309; background: #FEF3C7;}
.answer-q {font-size: 13px; color: #8A97A8; margin-bottom: 6px;}
.answer-text {font-size: 18px; color: #1F2933; line-height: 1.6; font-weight: 500;}
.stats {display: flex; gap: 34px; margin-top: 18px; padding-top: 14px; border-top: 1px solid #EEF1F5;}
.stat-value {font-size: 16px; font-weight: 700; color: #0B2545;}
.stat-label {font-size: 12px; color: #8A97A8;}
/* ---------- Result cards ---------- */
[class*="st-key-card"] {background: #FFFFFF; border: 1px solid #E3E8EF !important; border-radius: 16px !important;
padding: 6px 8px; box-shadow: 0 6px 20px rgba(16,24,40,0.06);}
.card-title {font-size: 14px; font-weight: 600; color: #0B2545; margin: 6px 0 4px 6px;}
/* ---------- How it works ---------- */
.steps {display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 8px;}
.step {background: #FFFFFF; border: 1px solid #E3E8EF; border-radius: 16px; padding: 18px 20px;
box-shadow: 0 1px 3px rgba(16,24,40,0.05);}
.step-num {width: 30px; height: 30px; border-radius: 9px; background: #E6ECF4; color: #0B2545;
font-weight: 700; display: flex; align-items: center; justify-content: center; font-size: 13px; margin-bottom: 12px;}
.step-title {font-weight: 600; color: #0B2545; font-size: 15px; margin-bottom: 4px;}
.step-text {font-size: 13px; color: #5B6B7F; line-height: 1.55;}
/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {background: linear-gradient(180deg, #0B2545 0%, #13315C 100%);}
[data-testid="stSidebar"] * {color: #E6ECF4;}
.side-title {font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.7px;
color: #8FA3BF !important; margin: 8px 0 10px;}
[data-testid="stSidebar"] button {background: rgba(255,255,255,0.06) !important;
border: 1px solid rgba(255,255,255,0.12) !important; border-radius: 10px !important;
justify-content: flex-start !important; text-align: left !important;}
[data-testid="stSidebar"] button:hover {background: rgba(255,255,255,0.12) !important;
border-color: rgba(74,222,128,0.5) !important;}
[data-testid="stSidebar"] button p {font-size: 13px !important;}
.side-empty {font-size: 13px; color: #8FA3BF !important; line-height: 1.5;}
.side-foot {font-size: 12px; color: #8FA3BF !important; margin-top: 28px; line-height: 1.6;}
/* ---------- Footer ---------- */
.footer {text-align: center; color: #8A97A8; font-size: 13px; margin-top: 40px;}
.footer a {color: #0B2545 !important; text-decoration: none; font-weight: 600;}
</style>
""",
    unsafe_allow_html=True,
)

EXAMPLES = {
    "Top market share, Oct": "Which airline had the highest market share in October 2026?",
    "Worst on-time, Oct": "Which airline had the worst on-time performance in October 2026?",
    "IndiGo share by month": "How did IndiGo's market share change each month in 2026?",
    "Avg load factor by month": "What was the average load factor across all airlines each month?",
    "Complaints per 10k, Oct": "Which airline had the most complaints per 10,000 passengers in October 2026?",
}

if "history" not in st.session_state:
    st.session_state["history"] = []


def pick_example():
    label = st.session_state.get("example")
    if label:
        st.session_state["question"] = EXAMPLES[label]
        st.session_state["run"] = True


def ask_again(q):
    st.session_state["question"] = q
    st.session_state["run"] = True


def make_chart(df):
    """Line chart for monthly data, horizontal bar chart for comparisons."""
    if df is None or len(df) < 2:
        return None
    num_cols = df.select_dtypes("number").columns.tolist()
    time_cols = [c for c in df.columns if "month" in c.lower() or "date" in c.lower()]
    text_cols = [c for c in df.columns if c not in num_cols]

    if time_cols:
        x, kind = time_cols[0], "line"
    elif text_cols:
        x, kind = text_cols[0], "bar"
    else:
        return None

    skip_words = ("month", "year", "date", "_id")
    y_cols = [c for c in num_cols if c != x and not any(w in c.lower() for w in skip_words)]
    if not y_cols:
        return None
    y = y_cols[0]

    plot_df = df.copy()
    plot_df[x] = plot_df[x].astype(str)
    if kind == "line":
        fig = px.line(plot_df, x=x, y=y, markers=True, color_discrete_sequence=[NAVY])
        fig.update_traces(line=dict(width=3), marker=dict(size=8, color="#4ADE80",
                                                          line=dict(width=2, color=NAVY)))
    else:
        plot_df = plot_df.sort_values(y, ascending=True)
        fig = px.bar(plot_df, x=y, y=x, orientation="h", text=y, color_discrete_sequence=[NAVY])
        fig.update_traces(texttemplate="%{text:.1f}", textposition="outside",
                          cliponaxis=False, marker=dict(cornerradius=6))

    fig.update_layout(
        height=340,
        margin=dict(l=10, r=40, t=10, b=10),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(family="Inter, sans-serif", size=12, color="#33475B"),
        xaxis_title=None,
        yaxis_title=None,
    )
    fig.update_xaxes(showgrid=(kind == "bar"), gridcolor="#EEF1F5", zeroline=False)
    fig.update_yaxes(showgrid=(kind == "line"), gridcolor="#EEF1F5", zeroline=False)
    return fig


# ======================= NAVBAR =======================
PLANE_SVG = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 '
    '3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 '
    '3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/></svg>'
)
st.markdown(
    f"""
<div class="navbar">
<div class="brand"><div class="brand-mark">{PLANE_SVG}</div>
<div>Aviation SQL Copilot<small>Text-to-SQL agent · DGCA data</small></div></div>
<div class="nav-links">
<a class="active" href="#">Copilot</a>
<a href="{TABLEAU_URL}" target="_blank">Dashboards</a>
<a class="cta" href="{GITHUB_URL}" target="_blank">View on GitHub</a>
</div>
</div>
""",
    unsafe_allow_html=True,
)

# ======================= HERO =======================
st.markdown(
    """
<div class="hero"><div class="hero-inner">
<div class="hero-tag"><span class="live-dot"></span>Live · Gemini + LangGraph agent</div>
<div class="hero-title">Ask Indian aviation data<br><span>anything</span>, in plain English.</div>
<div class="hero-sub">The agent reads the database schema, writes the SQL, checks it is read-only,
fixes its own errors, and explains the answer with a chart.</div>
<div class="hero-stats">
<div class="hero-stat"><b>10</b><span>months of DGCA data</span></div>
<div class="hero-stat"><b>8</b><span>airlines covered</span></div>
<div class="hero-stat"><b>133.0 L</b><span>passengers in Oct 2026</span></div>
<div class="hero-stat"><b>29</b><span>data validation checks</span></div>
</div>
</div></div>
""",
    unsafe_allow_html=True,
)

# ======================= SEARCH =======================
with st.form("ask_form", border=False):
    col_input, col_button = st.columns([6, 1], vertical_alignment="bottom")
    with col_input:
        st.text_input(
            "Question",
            key="question",
            placeholder="Ask a question, e.g. Which airline had the best on-time performance in October 2026?",
            label_visibility="collapsed",
        )
    with col_button:
        submitted = st.form_submit_button("Ask", type="primary", width="stretch")

st.markdown('<div class="section-label">Try an example</div>', unsafe_allow_html=True)
st.pills(
    "Examples",
    list(EXAMPLES.keys()),
    selection_mode="single",
    key="example",
    on_change=pick_example,
    label_visibility="collapsed",
)

run = submitted or st.session_state.pop("run", False)
question = st.session_state.get("question", "").strip()

# ======================= RESULT =======================
if run and question:
    start = time.time()
    with st.spinner("Writing and checking SQL..."):
        result = agent.invoke({"question": question})
    seconds = time.time() - start

    if question not in st.session_state["history"]:
        st.session_state["history"].append(question)

    rows = result.get("rows") or []
    columns = result.get("columns") or []
    sql_text = result.get("sql", "") or ""

    # If the query never reads FROM a table, the answer came from the model, not the data
    from_data = re.search(r"\bfrom\b", sql_text.lower()) is not None
    general = bool(rows) and not from_data

    if general:
        badge = '<span class="badge" style="color:#475569;background:#E2E8F0;">General knowledge</span>'
        note = (
            '<div style="font-size:13px;color:#92400E;background:#FEF3C7;border-radius:8px;'
            'padding:8px 12px;margin-bottom:10px;">This answer is not from the DGCA dataset. '
            "It comes from the AI model's general knowledge, so please verify it.</div>"
        )
    elif rows:
        badge = '<span class="badge">Answered</span>'
        note = ""
    else:
        badge = '<span class="badge warn">Not in data</span>'
        note = ""

    st.markdown(
        f"""
<div class="answer-card">
<div class="answer-head"><div class="answer-label">Answer</div>{badge}</div>
<div class="answer-q">{html.escape(question)}</div>
{note}
<div class="answer-text">{html.escape(result["answer"])}</div>
<div class="stats">
<div><div class="stat-value">{0 if general else len(rows)}</div><div class="stat-label">rows from data</div></div>
<div><div class="stat-value">{result.get("attempts")}</div><div class="stat-label">SQL attempts</div></div>
<div><div class="stat-value">{seconds:.1f}s</div><div class="stat-label">response time</div></div>
</div>
</div>
""",
        unsafe_allow_html=True,
    )

    df = pd.DataFrame(rows, columns=columns) if (rows and not general) else None
    fig = make_chart(df)

    if df is not None:
        if fig is not None:
            col_chart, col_table = st.columns([3, 2], gap="medium")
            with col_chart:
                with st.container(border=True, key="card_chart"):
                    st.markdown('<div class="card-title">Chart</div>', unsafe_allow_html=True)
                    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
            with col_table:
                with st.container(border=True, key="card_table"):
                    st.markdown('<div class="card-title">Result table</div>', unsafe_allow_html=True)
                    st.dataframe(df, width="stretch", hide_index=True, height=340)
        else:
            with st.container(border=True, key="card_table_full"):
                st.markdown('<div class="card-title">Result table</div>', unsafe_allow_html=True)
                st.dataframe(df, width="stretch", hide_index=True)

    with st.container(border=True, key="card_sql"):
        with st.expander("SQL written by the agent"):
            st.code(sql_text, language="sql")
            if general:
                st.caption("This query does not read any table, so the answer is not from the data.")
            else:
                st.caption("Checked as read-only before running.")
# ======================= HOW IT WORKS =======================
st.markdown('<div class="section-label" style="margin-top:36px;">How it works</div>', unsafe_allow_html=True)
st.markdown(
    """
<div class="steps">
<div class="step"><div class="step-num">1</div><div class="step-title">Reads the schema</div>
<div class="step-text">Looks at the tables, columns and sample rows of the aviation star schema.</div></div>
<div class="step"><div class="step-num">2</div><div class="step-title">Writes and checks SQL</div>
<div class="step-text">Gemini writes one query. Only read-only SELECT queries are allowed to run.</div></div>
<div class="step"><div class="step-num">3</div><div class="step-title">Fixes its own errors</div>
<div class="step-text">If a query fails or returns nothing, the agent rewrites it, up to 2 retries.</div></div>
</div>
""",
    unsafe_allow_html=True,
)

# ======================= FOOTER =======================
st.markdown(
    f'<div class="footer">Built by Anjali Mishra · <a href="{GITHUB_URL}" target="_blank">Source on GitHub</a>'
    f' · <a href="{TABLEAU_URL}" target="_blank">Tableau dashboards</a></div>',
    unsafe_allow_html=True,
)


# ======================= SIDEBAR =======================
with st.sidebar:
    st.markdown('<div class="side-title">Recent questions</div>', unsafe_allow_html=True)
    if st.session_state["history"]:
        for i, past_q in enumerate(reversed(st.session_state["history"][-8:])):
            st.button(past_q, key=f"hist_{i}", width="stretch",
                      on_click=ask_again, args=(past_q,))
    else:
        st.markdown('<div class="side-empty">Your questions will appear here.</div>',
                    unsafe_allow_html=True)
    st.markdown(
        '<div class="side-foot">Data: DGCA monthly domestic traffic reports, '
        "January to October 2026.<br>Queries are read-only.</div>",
        unsafe_allow_html=True,
    )
