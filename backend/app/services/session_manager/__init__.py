"""Session management service."""

from app.services.session_manager.db_session_manager import DatabaseSessionManager

session_manager = DatabaseSessionManager()
