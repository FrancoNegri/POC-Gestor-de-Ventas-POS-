"""
Backend detection and session factory.

- When `gcp_service_account` is present in st.secrets → Google Sheets backend
- Otherwise → SQLite / SQLAlchemy (local dev)
"""


def is_sheets_mode() -> bool:
    try:
        import streamlit as st
        return "gcp_service_account" in st.secrets
    except Exception:
        return False


def get_session_context():
    """Return an open session context manager for the active backend."""
    if is_sheets_mode():
        from src.sheets.store import get_sheets_store
        from src.sheets.session import SheetsSession
        return SheetsSession(get_sheets_store())
    else:
        from src.models import Session
        return Session()


def init_backend():
    """Initialize storage (creates tables or ensures Sheets exist)."""
    if not is_sheets_mode():
        from src.models import init_db
        init_db()
    # Sheets: worksheets are created lazily by SheetsStore on first load.
