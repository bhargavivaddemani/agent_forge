"""Shared test setup."""
from pathlib import Path

import pytest

APP = str(Path(__file__).resolve().parent.parent / "webapp" / "app.py")


@pytest.fixture(scope="session", autouse=True)
def warm_up():
    """Load the heavy libraries once, with a generous time limit.

    The first run of the app imports LangGraph and Streamlit, which can take a long time on a slow
    disk (for example a project inside a OneDrive folder). Doing it here means the first real test
    is not charged for that cold start.
    """
    try:
        from streamlit.testing.v1 import AppTest
    except ImportError:
        return
    AppTest.from_file(APP, default_timeout=900).run()
