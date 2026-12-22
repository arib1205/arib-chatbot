import os
from pathlib import Path

import nltk
from dotenv import load_dotenv

from src.app_ui import run_app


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
