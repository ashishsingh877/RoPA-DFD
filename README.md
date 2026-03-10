# 🔐 ROPA Intelligence Platform

AI-powered ROPA analyser — generates Use Case Documents, Level-1 DFDs and Risk Analysis from any filled ROPA Excel file.

**Powered by [Groq](https://console.groq.com) (free LLM API) · Deployable on [Streamlit Community Cloud](https://share.streamlit.io) (free)**

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io)

---

## ✨ Features

| Feature | Detail |
|---|---|
| **Dual ROPA format support** | Vertical (single-process sheet) AND horizontal (7-section template with 53 columns) |
| **AI Process Extraction** | Enriches and normalises every processing activity into clean JSON |
| **Use Case Document** | Full UC spec — actors, main/alt/exception flows, privacy risks per process |
| **Level-1 DFDs** | Mermaid flowcharts rendered interactively; copy-paste into Confluence / mermaid.live |
| **Risk & Gap Analysis** | DPDPA 2023 / GDPR risk register, legal basis review, retention gaps, DPIA triggers |
| **Export Bundle** | JSON + Markdown files or a single ZIP |
| **100% Free** | Groq API (free tier) + Streamlit Community Cloud (free hosting) |

---

## 🚀 Deploy in 5 Minutes (Streamlit Community Cloud)

1. **Fork this repository** to your GitHub account

2. Go to **[share.streamlit.io](https://share.streamlit.io)** → New app

3. Select:
   - Repository: `your-username/ropa-intelligence`
   - Branch: `main`
   - Main file: `app.py`

4. Click **Deploy** — dependencies install automatically from `requirements.txt`

5. On first use, enter your **Groq API key** in the sidebar  
   _(free key at [console.groq.com](https://console.groq.com) — never stored)_

---

## 💻 Run Locally

```bash
git clone https://github.com/YOUR_USERNAME/ropa-intelligence
cd ropa-intelligence
pip install -r requirements.txt
streamlit run app.py
```

---

## 📂 Project Structure

```
ropa-intelligence/
├── app.py            # Main Streamlit application
├── ropa_parser.py    # Excel parser (Format A + Format B)
├── ai_client.py      # Groq API wrapper (streaming + blocking)
├── prompts.py        # All AI system prompts
├── requirements.txt  # Python dependencies
├── .streamlit/
│   └── config.toml   # Dark theme config
└── README.md
```

---

## 📋 Supported ROPA Templates

### Format A — Vertical (e.g. `RoPA_Test.xlsx`)
- One worksheet per processing activity
- Field labels in column B, values in column C
- Detected automatically by "Data Fiduciary" header

### Format B — Horizontal (e.g. `RoPA_Template.xlsx`)
- Single "RoPA" sheet with 53 columns across 7 sections:
  - Section 1: Process Overview
  - Section 2: Collection
  - Section 3: Processing
  - Section 4: Access & Security
  - Section 5: Storage & Retention
  - Section 6: Transfer
  - Section 7: Disclosure
- Multiple rows = multiple processing activities

---

## 🤖 AI Models (all free on Groq)

| Model | Notes |
|---|---|
| `llama-3.3-70b-versatile` | **Recommended** — best quality |
| `llama3-70b-8192` | Fast, reliable |
| `mixtral-8x7b-32768` | Good for long contexts |
| `gemma2-9b-it` | Lightweight |

---

## ⬇️ Outputs

| File | Format | Contents |
|---|---|---|
| `ropa_processes_*.json` | JSON | Normalised process list |
| `use_case_document_*.md` | Markdown | Full UC spec with tables |
| `dfd_diagrams_*.md` | Markdown + Mermaid | DFD per process |
| `risk_analysis_*.md` | Markdown | Risk register + recommendations |
| `ropa_full_analysis_*.zip` | ZIP | All of the above |

---

## License

MIT
