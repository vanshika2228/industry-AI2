"""Architectural guardrail and project structure tests for INDUSTRIA AI."""

from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _python_files_in(folder: str) -> list[Path]:
    target = ROOT / folder
    if not target.exists():
        return []
    return sorted(p for p in target.rglob("*.py") if p.is_file())


def test_agents_md_exists_and_under_char_limit() -> None:
    agents_path = ROOT / "AGENTS.md"
    assert agents_path.exists(), "AGENTS.md must exist in project root."
    content = agents_path.read_text(encoding="utf-8")
    assert len(content) < 12000, f"AGENTS.md length {len(content)} exceeds 12,000 chars."


def test_no_pages_directory_anywhere() -> None:
    pages_dirs = [p for p in ROOT.rglob("pages") if p.is_dir() and ".venv" not in p.parts]
    assert not pages_dirs, f"Forbidden pages/ directory found: {pages_dirs}"


def test_required_project_structure_exists() -> None:
    required_paths = [
        "app.py",
        "config.py",
        "requirements.txt",
        ".env.example",
        ".gitignore",
        "README.md",
        "PROGRESS.md",
        "views",
        "components",
        "backend",
        "ai",
        "database",
        "assets/styles/tokens.css",
        "assets/styles/theme.css",
        "utils",
        "tests",
    ]
    for rel in required_paths:
        assert (ROOT / rel).exists(), f"Required Phase 1 path missing: {rel}"


def test_design_tokens_present_in_css() -> None:
    tokens_css = (ROOT / "assets/styles/tokens.css").read_text(encoding="utf-8").upper()
    expected_hex = [
        "#101827",  # Navy
        "#2563EB",  # Blue
        "#22D3EE",  # Cyan
        "#F8FAFC",  # Soft White
        "#64748B",  # Slate
        "#16A34A",  # Green
        "#F59E0B",  # Amber
    ]
    for color in expected_hex:
        assert color in tokens_css, f"Design token {color} missing from tokens.css"


def test_ui_layer_never_imports_database_or_secrets() -> None:
    ui_files = [ROOT / "app.py", *_python_files_in("views"), *_python_files_in("components")]
    forbidden_modules = {"database", "supabase"}
    forbidden_names = {
        "SUPABASE_SERVICE_ROLE_KEY",
        "get_database_secrets",
        "get_ai_secrets",
    }

    for file_path in ui_files:
        source = file_path.read_text(encoding="utf-8")
        for secret_symbol in forbidden_names:
            assert secret_symbol not in source, (
                f"Forbidden secret symbol '{secret_symbol}' referenced in UI file {file_path}"
            )

        tree = ast.parse(source, filename=str(file_path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root_mod = alias.name.split(".")[0]
                    assert root_mod not in forbidden_modules, (
                        f"UI file {file_path} imports forbidden module '{alias.name}'"
                    )
            elif isinstance(node, ast.ImportFrom) and node.module:
                root_mod = node.module.split(".")[0]
                assert root_mod not in forbidden_modules, (
                    f"UI file {file_path} imports from forbidden module '{node.module}'"
                )
