# AGENTS.md — Permanent Engineering Rules for INDUSTRIA AI

> **Product:** INDUSTRIA AI (*"Intelligence for Every Industry"*) — Multi-tenant industrial intelligence and management SaaS.
> **Scope:** Permanent architectural, security, UI, and delivery rules governing every phase of development.

---

## 1. Technology Stack
- **Frontend:** Streamlit (sole frontend framework). **No React**, Next.js, or separate SPA frontend.
- **Language:** Python (strict type hints across all modules).
- **Backend / Data / Auth / Storage:** Supabase (Postgres, Auth, Storage, Row-Level Security).
- **Analytics & ML:** Pandas, NumPy, Plotly, Scikit-learn.
- **AI Layer:** Google Gemini accessed exclusively through a provider-agnostic service abstraction in `ai/`.

---

## 2. Strict Layered Architecture
Enforce unidirectional dependencies:

```text
app.py / views/ / components/  ──▶  backend/  ──▶  database/ & ai/
```

- **`views/` (UI Layer):** Renders pages, collects validated user input, calls `backend/` services, and renders `components/`.
  - **NEVER** import `database` or `supabase` inside `views/`, `components/`, or `app.py`.
  - **NEVER** execute SQL, Postgres RPCs, or Storage calls directly from the UI layer.
- **`components/` (Reusable UI Primitives):** Pure UI building blocks (`kpi_card`, `section_header`, `data_table`, `empty_state`, `skeleton`, `toast`, `confirm_dialog`, `charts`, `layout`). No business logic or database access.
- **`backend/` (Service Layer):** Orchestrates business rules, authorization context, data validation, analytics, and calls to `database/` and `ai/`.
- **`database/` (Persistence Boundary):** Supabase client factories, schema/RLS/seed SQL, and typed data repositories.
- **`ai/` (Provider-Agnostic AI Layer):** Defines an abstract `AIProvider` interface with a Gemini adapter and explicit rule-based/demo fallbacks.
- **`utils/` (Cross-Cutting Helpers):** Validation, domain errors, formatting, theme state helpers.

---

## 3. Navigation Rule (No `pages/` Directory)
- **NEVER** create a directory named `pages/` anywhere in the repository.
- All pages live in `views/` and are registered explicitly in `app.py` via `st.navigation(..., position="hidden")` and `st.Page(...)`.
- Navigation is rendered exclusively through the custom sidebar and top bar so the default Streamlit sidebar page list never appears.

---

## 4. Secrets & Security Boundaries
- Store secrets **only** in `.env` (gitignored) or `.streamlit/secrets.toml` (`st.secrets`). Never commit real keys or credentials.
- **Service Role Isolation:** `SUPABASE_SERVICE_ROLE_KEY` must **never** reach `app.py`, `views/`, `components/`, `st.session_state`, logs, or client-rendered HTML. Only backend/admin/test modules in `database/`, `backend/`, or `tests/` may access it when explicitly required.
- Multi-tenant isolation, RBAC, and RLS rules must be enforced server-side in Postgres/Supabase—never rely solely on UI hiding.

---

## 5. UX Honesty & Operational Integrity
- **No dead buttons:** Every interactive button, link, or CTA must execute a real action, navigate, toggle state, or open a functional dialog.
- **No fake loaders:** Never use `time.sleep(...)` or artificial delays to simulate processing. Show skeletons only during genuine async/I/O work or clearly labelled static preview specimens.
- **No false success messages:** Never display a success toast/banner for a failed, skipped, or no-op operation. Surface clear, actionable error states instead.
- **Demo Mode:** If Supabase or AI credentials are absent, the application must still run cleanly in Demo Mode and display a clear, persistent banner explaining which integrations are inactive.

---

## 6. Transparency for Sample Data & Rule-Based Outputs
- Any synthetic, seeded, or demo dataset must be **explicitly labelled** as `Sample Data` in the UI, schema/metadata, and service responses.
- Any heuristic, threshold, or rule-based "prediction", score, or recommendation must be **explicitly labelled** as `Rule-Based Estimate (Non-ML)` or `Sample / Illustrative`—never presented as live ML inference or live AI output.

---

## 7. Code Quality Standards
- **Type Hints:** Annotate all function parameters, return types, dataclasses, and typed dicts.
- **Input Validation:** Validate and sanitize user inputs in `utils/validation.py` and `backend/` before processing or persistence.
- **Error Handling:** Raise typed domain exceptions (`utils/errors.py`), log safely without leaking secrets, and render user-safe error messages in the UI.
- **Reusability & Styling:** Use centralized CSS tokens (`assets/styles/tokens.css`, `theme.css`) supporting Dark & Light themes, Plotly theme synchronization, and responsive layouts (`375px`, `768px`, `1440px`). Keep components modular and free of duplicated logic.

---

## 8. Content & Design Originality
- SAP's industries page serves as **structural inspiration only** (breadth of industry coverage, clear enterprise hierarchy).
- **Copy ZERO branding, copywriting, layouts, CSS, or images** from SAP or any third party. All visual assets, SVG illustrations, copy, and component designs must be original to INDUSTRIA AI.
- Never invent customer names, testimonials, partner logos, or fabricated benchmark statistics.

---

## 9. End-of-Phase Delivery Gate
At the end of **every** phase, before stopping:
1. **Run the app** (`streamlit run app.py`) and verify startup, navigation, and core flows have zero runtime errors.
2. **Run automated tests** (`pytest`) and verify all checks pass.
3. **Update `README.md` and `PROGRESS.md`** with accurate setup instructions, implemented capabilities, and known gaps.
4. **Report honestly** what works and what does not (citing only observed files and tool outputs), then **stop and wait** for user approval before starting the next phase.
