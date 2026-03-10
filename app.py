"""
app.py  –  ROPA Intelligence Platform
Powered by Groq (free LLM API) + Streamlit
"""

import io
import json
import zipfile
from datetime import datetime

import streamlit as st
import streamlit.components.v1 as components

from ropa_parser import parse_ropa_excel, processes_to_text
from ai_client  import chat, stream_chat, parse_json_from_response
from prompts    import EXTRACT_SYSTEM, USE_CASE_SYSTEM, DFD_SYSTEM, RISK_SYSTEM

# ─────────────────────────────────────────────────────────────
#  Page setup
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title = "ROPA Intelligence Platform",
    page_icon  = "🔐",
    layout     = "wide",
    initial_sidebar_state = "expanded",
)

# ─────────────────────────────────────────────────────────────
#  Global CSS
# ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Plus+Jakarta+Sans:wght@300;400;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; }
.stApp { background: #07090f; color: #dde3f0; }
section[data-testid="stSidebar"] { background: #0d111c; border-right: 1px solid #1a2035; }

/* Hero */
.hero {
  background: linear-gradient(135deg,#0a0e1f 0%,#0f1d40 40%,#091530 100%);
  border: 1px solid #1a3060;
  border-radius: 16px; padding: 2.5rem 2rem; margin-bottom: 1.5rem; text-align:center;
}
.hero-title {
  font-family:'JetBrains Mono',monospace; font-size:1.9rem;
  background: linear-gradient(90deg,#5b8cff,#a78bfa,#38bdf8);
  -webkit-background-clip:text; -webkit-text-fill-color:transparent;
  margin:0; letter-spacing:-1px;
}
.hero-sub { color:#7a8db0; font-size:.95rem; margin-top:.5rem; }

/* Metric strip */
.metric-strip { display:flex; gap:1rem; margin:1rem 0; flex-wrap:wrap; }
.metric-box {
  flex:1; min-width:110px;
  background:#0d111c; border:1px solid #1a2035; border-radius:10px;
  padding:.9rem 1rem; text-align:center;
}
.metric-num  { font-family:'JetBrains Mono',monospace; font-size:2rem; color:#5b8cff; font-weight:700; }
.metric-lbl  { font-size:.7rem; color:#4a5568; text-transform:uppercase; letter-spacing:1.5px; margin-top:.2rem; }

/* Stage bar */
.stage-bar { display:flex; gap:.5rem; margin:1rem 0; flex-wrap:wrap; }
.stage {
  flex:1; min-width:140px;
  background:#0d111c; border:1px solid #1a2035; border-radius:8px;
  padding:.6rem .8rem; font-size:.78rem; color:#4a5568;
  font-family:'JetBrains Mono',monospace;
}
.stage.active { border-color:#5b8cff; color:#5b8cff; background:#0a1228; }
.stage.done   { border-color:#22c55e; color:#22c55e; background:#0a1a12; }

/* Cards */
.card { background:#0d111c; border:1px solid #1a2035; border-radius:10px; padding:1.25rem; margin-bottom:.8rem; }
.card-l { border-left:3px solid #5b8cff; }

/* Badges */
.badge { display:inline-block; padding:.18rem .65rem; border-radius:999px;
         font-size:.72rem; font-weight:600; font-family:'JetBrains Mono',monospace; letter-spacing:.4px; }
.badge-blue  { background:#0a1a3a; color:#5b8cff; border:1px solid #1a3a8f; }
.badge-green { background:#0a1e12; color:#22c55e; border:1px solid #166534; }
.badge-amber { background:#1c1005; color:#f59e0b; border:1px solid #78350f; }
.badge-red   { background:#1c0a0a; color:#f87171; border:1px solid #7f1d1d; }

/* Mermaid container */
.mermaid-wrap { background:#020510; border:1px solid #1a2035; border-radius:8px;
                padding:1rem; overflow-x:auto; }

/* Process expander header */
.proc-id { font-family:'JetBrains Mono',monospace; font-size:.75rem;
            background:#0a1228; color:#5b8cff; padding:.1rem .5rem; border-radius:4px; margin-right:.5rem; }

/* Info banner */
.info-banner { background:#090e1e; border:1px solid #1a3060; border-radius:8px;
               padding:.75rem 1rem; color:#7a8db0; font-size:.83rem; }

/* Streamlit tweaks */
.stButton>button { background:linear-gradient(135deg,#1a3060,#2d4a9f); color:#fff; border:none;
                   border-radius:8px; font-family:'JetBrains Mono',monospace; font-weight:600;
                   padding:.55rem 1.3rem; transition:all .2s; }
.stButton>button:hover { transform:translateY(-1px); box-shadow:0 4px 16px #3b5bdb44; }
.stTabs [data-baseweb="tab-list"] { background:#0d111c; border-radius:8px; gap:3px; }
.stTabs [data-baseweb="tab"]     { color:#4a5568; border-radius:6px; font-size:.85rem; }
.stTabs [aria-selected="true"]   { background:#1a2035 !important; color:#a5b4fc !important; }
div[data-testid="stExpander"]    { background:#0d111c; border:1px solid #1a2035; border-radius:8px; }
hr { border-color:#1a2035; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
#  Sidebar
# ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        '<p style="font-family:JetBrains Mono,monospace;font-size:1rem;color:#5b8cff;">🔐 ROPA Intelligence</p>',
        unsafe_allow_html=True,
    )
    st.markdown("---")

    groq_key = st.text_input(
        "Groq API Key",
        type        = "password",
        placeholder = "gsk_…",
        help        = "Free key at console.groq.com — never stored.",
    )

    st.markdown("---")

    model_choice = st.selectbox(
        "AI Model",
        options = [
            "llama-3.3-70b-versatile",
            "llama3-70b-8192",
            "mixtral-8x7b-32768",
            "gemma2-9b-it",
        ],
        index = 0,
        help  = "All free on Groq. llama-3.3-70b gives best results.",
    )

    st.markdown("---")
    st.markdown("""
**What this app does**

1. 📂 Reads your ROPA Excel file  
2. 🤖 AI extracts all processing activities  
3. 📄 Generates a Use Case Document  
4. 🔷 Builds Level-1 DFDs per process  
5. ⚠️ Produces a Risk & Gap Analysis  
6. ⬇️ Export everything as a ZIP  
""")

    st.markdown("---")
    st.markdown(
        '<span class="badge badge-green">Powered by Groq (Free)</span> '
        '<span class="badge badge-blue">DPDPA 2023 / GDPR</span>',
        unsafe_allow_html=True,
    )
    st.markdown("**Supported formats:** ROPA_Test · ROPA_Template (both Excel layouts)")


# ─────────────────────────────────────────────────────────────
#  Hero
# ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-title">🔐 ROPA Intelligence Platform</div>
  <div class="hero-sub">
    Upload your filled ROPA Excel → AI generates Use Case Documents,
    Level-1 Data Flow Diagrams &amp; Risk Analysis in seconds
  </div>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
#  File upload
# ─────────────────────────────────────────────────────────────
st.markdown("### 📂 Upload ROPA File")
col_up, col_hint = st.columns([2, 3])
with col_up:
    uploaded = st.file_uploader(
        "Drop Excel file here",
        type             = ["xlsx", "xls"],
        label_visibility = "collapsed",
    )
with col_hint:
    st.markdown(
        '<div class="info-banner">'
        'Accepts both ROPA layouts:<br>'
        '• <b>Vertical</b> (one sheet per process — "Data Fiduciary" format)<br>'
        '• <b>Horizontal</b> (RoPA_Template with 7-section column headers)'
        '</div>',
        unsafe_allow_html=True,
    )

if uploaded:
    st.markdown(
        f'<span class="badge badge-green">✓ {uploaded.name}</span> '
        f'<span class="badge badge-blue">{uploaded.size:,} bytes</span>',
        unsafe_allow_html=True,
    )

st.markdown("---")


# ─────────────────────────────────────────────────────────────
#  Helpers
# ─────────────────────────────────────────────────────────────

def stream_to_placeholder(api_key, system, user, max_tokens=6000, model=None):
    """Stream Groq response into a live Streamlit placeholder. Returns full text."""
    _model = model or model_choice
    full   = ""
    ph     = st.empty()
    try:
        for chunk in stream_chat(api_key, system, user, max_tokens, _model):
            full += chunk
            ph.markdown(
                f'<div style="background:#020510;border:1px solid #1a2035;border-radius:6px;'
                f'padding:.75rem;font-family:JetBrains Mono,monospace;font-size:.78rem;'
                f'color:#7dd3fc;max-height:220px;overflow:auto;">{full[-1200:]}</div>',
                unsafe_allow_html=True,
            )
    except Exception as e:
        ph.error(f"Streaming error: {e}")
        # Fallback to blocking call
        try:
            full = chat(api_key, system, user, max_tokens, _model)
        except Exception as e2:
            st.error(f"API error: {e2}")
            return ""
    ph.empty()
    return full


def render_mermaid(mermaid_code: str, height: int = 420):
    html = f"""<!DOCTYPE html><html><head>
    <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
    <style>
      body  {{ margin:0; padding:.75rem; background:#020510; }}
      .mermaid {{ font-size:12px; }}
      svg   {{ max-width:100%; height:auto; }}
    </style></head><body>
    <div class="mermaid">{mermaid_code}</div>
    <script>mermaid.initialize({{startOnLoad:true,theme:'dark',
      flowchart:{{useMaxWidth:true,htmlLabels:true}}}});</script>
    </body></html>"""
    components.html(html, height=height, scrolling=True)


def badge(text, style="blue"):
    return f'<span class="badge badge-{style}">{text}</span>'


def field_row(label, value, col1, col2):
    with col1:
        st.markdown(f"**{label}**")
    with col2:
        st.markdown(value or "—")


# ─────────────────────────────────────────────────────────────
#  Main analysis trigger
# ─────────────────────────────────────────────────────────────

if uploaded and groq_key:
    col_btn, col_info = st.columns([1, 4])
    with col_btn:
        run_btn = st.button("🚀  Run Full Analysis", use_container_width=True)
    with col_info:
        st.markdown(
            '<div class="info-banner">4 AI stages: Extract → Use Cases → DFDs → Risk Analysis. '
            'Streams live. ~60–120 s depending on number of processes.</div>',
            unsafe_allow_html=True,
        )

    if run_btn:
        # ── Read & parse Excel ───────────────────────────────────────────────
        file_bytes = uploaded.read()
        with st.spinner("Parsing Excel file…"):
            processes = parse_ropa_excel(file_bytes, uploaded.name)

        if not processes:
            st.error("No processing activities could be detected. "
                     "Please check the file matches one of the supported templates.")
            st.stop()

        st.session_state["raw_processes"]  = processes
        st.session_state["file_name"]      = uploaded.name

        n    = len(processes)
        depts = len({p.get("function_name","") for p in processes if p.get("function_name")})

        st.markdown("---")

        # Stage progress bar
        stages_html = (
            '<div class="stage-bar">'
            '<div class="stage active">① Extract</div>'
            '<div class="stage">② Use Cases</div>'
            '<div class="stage">③ DFDs</div>'
            '<div class="stage">④ Risk</div>'
            '</div>'
        )
        stage_ph = st.empty()
        stage_ph.markdown(stages_html, unsafe_allow_html=True)

        # ── Stage 1 – AI extraction ──────────────────────────────────────────
        st.markdown("#### ① Extracting & enriching processing activities…")
        ropa_text = processes_to_text(processes)

        raw_extract = stream_to_placeholder(
            groq_key,
            EXTRACT_SYSTEM,
            f"ROPA DATA:\n\n{ropa_text[:18000]}",
            max_tokens = 4096,
        )

        try:
            enriched = parse_json_from_response(raw_extract)
        except Exception:
            enriched = processes  # fall back to parsed data

        st.session_state["enriched"] = enriched
        st.success(f"✓ {len(enriched)} processing activities extracted")

        # ── Metrics ──────────────────────────────────────────────────────────
        sensitive_count = sum(
            1 for p in enriched
            if str(p.get("sensitive_data","")).strip().lower() not in ("","none","no","n/a","not applicable")
        )
        transfer_count = sum(
            1 for p in enriched
            if str(p.get("transfer_jurisdictions","")).strip().lower() not in ("","none","no","n/a","not applicable")
        )

        st.markdown(
            f'<div class="metric-strip">'
            f'<div class="metric-box"><div class="metric-num">{len(enriched)}</div>'
            f'<div class="metric-lbl">Processes</div></div>'
            f'<div class="metric-box"><div class="metric-num">{depts}</div>'
            f'<div class="metric-lbl">Departments</div></div>'
            f'<div class="metric-box"><div class="metric-num">{sensitive_count}</div>'
            f'<div class="metric-lbl">Sensitive Data</div></div>'
            f'<div class="metric-box"><div class="metric-num">{transfer_count}</div>'
            f'<div class="metric-lbl">Cross-border</div></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        # Update stage bar
        stages_html = (
            '<div class="stage-bar">'
            '<div class="stage done">✓ Extract</div>'
            '<div class="stage active">② Use Cases</div>'
            '<div class="stage">③ DFDs</div>'
            '<div class="stage">④ Risk</div>'
            '</div>'
        )
        stage_ph.markdown(stages_html, unsafe_allow_html=True)

        # ── Stage 2 – Use Case Document ──────────────────────────────────────
        st.markdown("#### ② Generating Use Case Document…")
        use_case_md = stream_to_placeholder(
            groq_key,
            USE_CASE_SYSTEM,
            f"PROCESSING ACTIVITIES:\n\n{json.dumps(enriched, indent=2)[:18000]}",
            max_tokens = 7000,
        )
        st.session_state["use_case_md"] = use_case_md
        st.success("✓ Use Case Document generated")

        stages_html = (
            '<div class="stage-bar">'
            '<div class="stage done">✓ Extract</div>'
            '<div class="stage done">✓ Use Cases</div>'
            '<div class="stage active">③ DFDs</div>'
            '<div class="stage">④ Risk</div>'
            '</div>'
        )
        stage_ph.markdown(stages_html, unsafe_allow_html=True)

        # ── Stage 3 – DFDs ───────────────────────────────────────────────────
        st.markdown("#### ③ Generating Level-1 Data Flow Diagrams…")
        raw_dfds = stream_to_placeholder(
            groq_key,
            DFD_SYSTEM,
            f"PROCESSING ACTIVITIES:\n\n{json.dumps(enriched, indent=2)[:16000]}",
            max_tokens = 6000,
        )
        try:
            dfds = parse_json_from_response(raw_dfds)
        except Exception:
            dfds     = []
            st.warning("Could not parse DFD JSON — raw output saved.")
            st.session_state["dfds_raw"] = raw_dfds

        st.session_state["dfds"] = dfds
        st.success(f"✓ {len(dfds)} DFDs generated")

        stages_html = (
            '<div class="stage-bar">'
            '<div class="stage done">✓ Extract</div>'
            '<div class="stage done">✓ Use Cases</div>'
            '<div class="stage done">✓ DFDs</div>'
            '<div class="stage active">④ Risk</div>'
            '</div>'
        )
        stage_ph.markdown(stages_html, unsafe_allow_html=True)

        # ── Stage 4 – Risk Analysis ──────────────────────────────────────────
        st.markdown("#### ④ Running Risk & Gap Analysis…")
        risk_md = stream_to_placeholder(
            groq_key,
            RISK_SYSTEM,
            f"PROCESSING ACTIVITIES:\n\n{json.dumps(enriched, indent=2)[:16000]}",
            max_tokens = 5000,
        )
        st.session_state["risk_md"] = risk_md
        st.success("✓ Risk & Gap Analysis complete")

        stages_html = (
            '<div class="stage-bar">'
            '<div class="stage done">✓ Extract</div>'
            '<div class="stage done">✓ Use Cases</div>'
            '<div class="stage done">✓ DFDs</div>'
            '<div class="stage done">✓ Risk</div>'
            '</div>'
        )
        stage_ph.markdown(stages_html, unsafe_allow_html=True)
        st.balloons()


elif not uploaded:
    st.markdown(
        '<div class="card" style="text-align:center;color:#2d3a50;padding:3rem 1rem;">'
        '⬆️  Upload a ROPA Excel file above to begin'
        '</div>',
        unsafe_allow_html=True,
    )
elif not groq_key:
    st.markdown(
        '<div class="card" style="text-align:center;color:#2d3a50;padding:2rem 1rem;">'
        '🔑  Enter your Groq API key in the sidebar (free at console.groq.com)'
        '</div>',
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────────────────────
#  Results tabs
# ─────────────────────────────────────────────────────────────

if "enriched" in st.session_state:
    enriched  = st.session_state["enriched"]
    use_case  = st.session_state.get("use_case_md", "")
    dfds      = st.session_state.get("dfds", [])
    risk_md   = st.session_state.get("risk_md", "")

    st.markdown("---")
    st.markdown("## 📊 Analysis Results")

    tab_proc, tab_uc, tab_dfd, tab_risk, tab_export = st.tabs([
        "🗂 Processes",
        "📄 Use Case Doc",
        "🔷 DFDs",
        "⚠️ Risk Analysis",
        "⬇️ Export",
    ])

    # ── Processes tab ──────────────────────────────────────────────────────
    with tab_proc:
        st.markdown(f"**{len(enriched)} processing activities detected**")
        for i, proc in enumerate(enriched):
            pid   = proc.get("id", f"P{i+1:03d}")
            pname = proc.get("process_name") or proc.get("function_name") or "(unnamed)"
            dept  = proc.get("function_name", "")

            # Risk indicator
            sens = proc.get("sensitive_data","")
            risk_badge = badge("Sensitive", "red") if (sens and sens.lower() not in ("","none","no","n/a","not applicable")) else ""

            with st.expander(f"**{pid}** — {pname}  [{dept}]", expanded=(i == 0)):
                st.markdown(risk_badge, unsafe_allow_html=True)
                c1, c2 = st.columns(2)

                fields_left = [
                    ("Purpose",              "purpose"),
                    ("Legal Basis",          "lawful_basis"),
                    ("Data Subjects",        "data_subjects"),
                    ("Personal Data",        "personal_data_categories"),
                    ("Sensitive Data",       "sensitive_data"),
                    ("Data Sources",         "data_sources"),
                ]
                fields_right = [
                    ("Internal Recipients",  "internal_recipients"),
                    ("External Recipients",  "external_recipients"),
                    ("Third-Party Vendors",  "third_party_vendors"),
                    ("Transfer Jurisdiction","transfer_jurisdictions"),
                    ("Safeguards",           "transfer_safeguards"),
                    ("Retention Period",     "retention_period"),
                    ("Security Measures",    "security_measures"),
                    ("Consent Mechanism",    "consent_mechanism"),
                    ("DPIA Required",        "dpia_required"),
                ]

                with c1:
                    for label, key in fields_left:
                        v = proc.get(key, "")
                        if v and v.lower() not in ("none",""):
                            st.markdown(f"**{label}:** {v}")

                with c2:
                    for label, key in fields_right:
                        v = proc.get(key, "")
                        if v and v.lower() not in ("none",""):
                            st.markdown(f"**{label}:** {v}")

                if proc.get("notes"):
                    st.markdown(f"**Notes:** {proc['notes']}")

    # ── Use Case tab ───────────────────────────────────────────────────────
    with tab_uc:
        if use_case:
            st.markdown(use_case)
        else:
            st.info("Run the analysis to generate the Use Case Document.")

    # ── DFDs tab ───────────────────────────────────────────────────────────
    with tab_dfd:
        if not dfds:
            if "dfds_raw" in st.session_state:
                st.warning("JSON parse failed — showing raw Mermaid output:")
                st.code(st.session_state["dfds_raw"])
            else:
                st.info("Run the analysis to generate DFDs.")
        else:
            st.markdown(
                '<div class="info-banner">💡 Mermaid diagrams render interactively below. '
                'Copy the source and paste into <a href="https://mermaid.live" target="_blank" '
                'style="color:#5b8cff">mermaid.live</a> for editing.</div>',
                unsafe_allow_html=True,
            )
            for dfd in dfds:
                pname = dfd.get("process_name", dfd.get("id",""))
                with st.expander(f"**DFD** — {pname}"):
                    mmd = dfd.get("mermaid","")
                    if mmd:
                        render_mermaid(mmd, height=440)
                    else:
                        st.warning("No Mermaid code for this process.")

                    narrative = dfd.get("narrative","")
                    if narrative:
                        st.markdown(
                            f'<div class="card card-l" style="margin-top:.75rem;">'
                            f'<b>Narrative:</b><br><span style="color:#94a3b8">{narrative}</span>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )

                    actors = dfd.get("actors", [])
                    flows  = dfd.get("data_flows", [])
                    stores = dfd.get("data_stores", [])
                    if actors:
                        st.markdown(
                            "**Actors:** " + " · ".join(badge(a, "blue") for a in actors),
                            unsafe_allow_html=True,
                        )
                    if stores:
                        st.markdown(
                            "**Data Stores:** " + " · ".join(badge(s, "amber") for s in stores),
                            unsafe_allow_html=True,
                        )
                    if flows:
                        st.markdown(
                            "**Data Flows:** " + " · ".join(f"`{f}`" for f in flows),
                        )

                    with st.expander("📋 Mermaid source (copy)"):
                        st.code(mmd, language="text")

    # ── Risk tab ───────────────────────────────────────────────────────────
    with tab_risk:
        if risk_md:
            st.markdown(risk_md)
        else:
            st.info("Run the analysis to generate the Risk Report.")

    # ── Export tab ─────────────────────────────────────────────────────────
    with tab_export:
        st.markdown("### ⬇️ Download Outputs")
        ts = datetime.now().strftime("%Y%m%d_%H%M")

        # Build DFD markdown
        dfd_md_parts = []
        for d in dfds:
            dfd_md_parts.append(
                f"## {d.get('process_name','')}\n\n"
                f"```mermaid\n{d.get('mermaid','')}\n```\n\n"
                f"**Narrative:** {d.get('narrative','')}\n"
            )
        dfd_md = "\n---\n".join(dfd_md_parts) if dfd_md_parts else "No DFDs generated."

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.download_button(
                "📊 Processes JSON",
                data      = json.dumps(enriched, indent=2, ensure_ascii=False),
                file_name = f"ropa_processes_{ts}.json",
                mime      = "application/json",
                use_container_width=True,
            )
        with col2:
            st.download_button(
                "📄 Use Case Doc",
                data      = use_case or "Not generated.",
                file_name = f"use_case_document_{ts}.md",
                mime      = "text/markdown",
                use_container_width=True,
            )
        with col3:
            st.download_button(
                "🔷 DFD Diagrams",
                data      = dfd_md,
                file_name = f"dfd_diagrams_{ts}.md",
                mime      = "text/markdown",
                use_container_width=True,
            )
        with col4:
            st.download_button(
                "⚠️ Risk Analysis",
                data      = risk_md or "Not generated.",
                file_name = f"risk_analysis_{ts}.md",
                mime      = "text/markdown",
                use_container_width=True,
            )

        st.markdown("---")

        # ZIP bundle
        zio = io.BytesIO()
        with zipfile.ZipFile(zio, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr(f"ropa_processes_{ts}.json",  json.dumps(enriched, indent=2, ensure_ascii=False))
            zf.writestr(f"use_case_document_{ts}.md", use_case or "Not generated.")
            zf.writestr(f"dfd_diagrams_{ts}.md",      dfd_md)
            zf.writestr(f"risk_analysis_{ts}.md",     risk_md or "Not generated.")
        zio.seek(0)

        st.download_button(
            "📦  Download Full Bundle (ZIP)",
            data      = zio.getvalue(),
            file_name = f"ropa_full_analysis_{ts}.zip",
            mime      = "application/zip",
        )

        st.markdown(
            '<div class="info-banner" style="margin-top:1rem;">'
            '💡 The <code>.md</code> files render in Notion, Confluence, GitHub, and VS Code. '
            'Mermaid DFDs paste directly into '
            '<a href="https://mermaid.live" target="_blank" style="color:#5b8cff">mermaid.live</a>, '
            'Confluence (Mermaid macro), or Notion.'
            '</div>',
            unsafe_allow_html=True,
        )
