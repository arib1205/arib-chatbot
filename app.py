import os
from pathlib import Path

NLTK_DATA_DIR = Path.home() / ".cache" / "nltk_data"
NLTK_DATA_DIR.mkdir(parents=True, exist_ok=True)
NLTK_DATA_DIR.chmod(0o700)
os.environ["NLTK_DATA"] = str(NLTK_DATA_DIR)

import nltk
import streamlit as st
from dotenv import load_dotenv

from src.app_ui import run_app


st.markdown(
    """
    <meta name="theme-color" content="#090b14">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <style>
        html, body,
        .stApp,
        [data-testid="stAppViewContainer"] {
            background: #090b14 !important;
        }
        [data-testid="stHeader"],
        [data-testid="stBottom"],
        [data-testid="stBottomBlockContainer"],
        [data-testid="stBottomBlockContainer"] > div,
        .st-emotion-cache-1tfdfrn {
            background: #090b14 !important;
        }
        [data-testid="stAppViewContainer"] {
            opacity: 0;
        }
        [data-testid="stButton"],
        [data-testid="stChatInput"],
        [data-testid="stSidebar"] {
            visibility: hidden;
        }
        [data-testid="stButton"] {
            display: none;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def download_nltk_data() -> None:
    """Download NLTK data to a private, per-user cache directory."""
    nltk.data.path.insert(0, str(NLTK_DATA_DIR))

    try:
        import fcntl
    except ImportError:
        fcntl = None

    lock_file = NLTK_DATA_DIR / ".download.lock"
    lock_handle = lock_file.open("a")
    if fcntl is not None:
        fcntl.flock(lock_handle.fileno(), fcntl.LOCK_EX)

    try:
        packages = (
            ("stopwords", "corpora/stopwords"),
            ("punkt", "tokenizers/punkt"),
            ("punkt_tab", "tokenizers/punkt_tab"),
        )
        for package_name, resource_path in packages:
            try:
                nltk.data.find(resource_path)
            except LookupError:
                if not nltk.download(
                    package_name,
                    download_dir=str(NLTK_DATA_DIR),
                    quiet=True,
                ):
                    raise RuntimeError(
                        f"Could not download the required NLTK package '{package_name}'."
                    )

                nltk.data.find(resource_path)
    finally:
        if fcntl is not None:
            fcntl.flock(lock_handle.fileno(), fcntl.LOCK_UN)
        lock_handle.close()


load_dotenv()
download_nltk_data()
run_app()
