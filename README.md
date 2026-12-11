# INDUSTRIA AI — *Intelligence for Every Industry*

Multi-tenant industrial intelligence and operational management SaaS built with **Streamlit**, **Python**, **Supabase**, **Pandas**, **NumPy**, **Plotly**, **Scikit-learn**, and a **provider-agnostic AI service layer** (Google Gemini default).

> **Current Stage:** Phase 1 — Foundation, Design System, Reusable Components & Demo Shell.

---

## Project Structure

```text
industry AI2/
├── AGENTS.md                  # Permanent architecture, security, and delivery rules
├── app.py                     # Streamlit entrypoint (hidden default nav, custom shell)
├── config.py                  # Typed settings loader (isolates backend secrets from UI)
├── requirements.txt           # Pinned Python dependencies
├── .env.example               # Environment variable template
├── .gitignore
├── README.md
├── PROGRESS.md
├── assets/styles/
│   ├── tokens.css             # Brand color tokens & Dark/Light CSS custom properties
│   └── theme.css              # Widget restyling, selective glassmorphism, responsive rules
├── views/                     # Page views registered via st.navigation + st.Page
│   ├── overview.py
│   ├── component_preview.py
│   └── system_status.py
├── components/                # Reusable UI primitives (KPI, table, skeleton, dialog, etc.)
├── backend/                   # Service layer mediating views/ and database/ + ai/
├── ai/                        # Provider-agnostic AI interface, Gemini adapter & fallback
├── database/                  # Supabase client boundary (never imported by views/)
├── utils/                     # Validation, typed errors, theme state helpers
└── tests/                     # Architecture, unit, and Streamlit AppTest suite
```

---

## Local Setup & Run

1. **Create and activate a virtual environment** (Windows PowerShell):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. **Install pinned dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```
3. **Optional environment configuration**:
   ```powershell
   Copy-Item .env.example .env
   ```
   *(If Supabase or Gemini keys are omitted, the app runs automatically in **Demo Mode** with a clear banner and explicitly labelled Sample Data / Rule-Based Estimates.)*
4. **Launch the Streamlit app**:
   ```powershell
   python -m streamlit run app.py
   ```
   *(If Windows Application Control blocks `.venv\Scripts\streamlit.exe`, use `python -m streamlit run app.py` and `python -m pytest`.)*
5. **Run the automated test suite**:
   ```powershell
   python -m pytest
   ```

---

## Design System Tokens
- **Navy:** `#101827` (Dark mode primary background)
- **Blue:** `#2563EB` (Primary accent)
- **Cyan:** `#22D3EE` (Secondary accent)
- **Soft White:** `#F8FAFC` (Light mode primary background / Dark mode text)
- **Slate:** `#64748B` (Muted text & subtle borders)
- **Green:** `#16A34A` (Nominal / success state)
- **Amber:** `#F59E0B` (Warning / Demo Mode / attention state)
