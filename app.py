import os
from pathlib import Path

import nltk
import streamlit as st
from dotenv import load_dotenv

from src.app_ui import run_app


st.markdown(
    """
    <style>
        html, body,
        [data-testid="stAppViewContainer"] {
            background: #090b14;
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
    """Download NLTK data to a writable, deployment-local directory."""
    nltk_data_dir = Path("/tmp/nltk_data")
    nltk_data_dir.mkdir(parents=True, exist_ok=True)
    os.environ["NLTK_DATA"] = str(nltk_data_dir)
    nltk.download("stopwords", download_dir=str(nltk_data_dir), quiet=True)
    nltk.download("punkt", download_dir=str(nltk_data_dir), quiet=True)
    nltk.download("punkt_tab", download_dir=str(nltk_data_dir), quiet=True)


load_dotenv()
download_nltk_data()
run_app()
