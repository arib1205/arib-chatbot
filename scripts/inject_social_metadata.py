from pathlib import Path
import os

import streamlit


APP_URL = os.getenv("APP_URL", "https://askarib.com").rstrip("/")
APP_TITLE = "Ask Arib"
APP_DESCRIPTION = "Chat with Arib's AI portfolio assistant about his experience, skills, projects, and career goals."
SOCIAL_IMAGE_URL = f"{APP_URL}/app/static/social-preview.png"


def inject_social_metadata(index_path: Path) -> None:
    html = index_path.read_text(encoding="utf-8")

    title_tag = "<title>Streamlit</title>"
    metadata_tags = (
        f'<title>{APP_TITLE}</title>'
        f'<meta property="og:type" content="website">'
        f'<meta property="og:title" content="{APP_TITLE}">'
        f'<meta property="og:description" content="{APP_DESCRIPTION}">'
        f'<meta property="og:url" content="{APP_URL}/">'
        f'<meta property="og:image" content="{SOCIAL_IMAGE_URL}">'
        f'<meta property="og:image:width" content="1200">'
        f'<meta property="og:image:height" content="630">'
        f'<meta property="og:image:type" content="image/png">'
        f'<meta name="twitter:card" content="summary_large_image">'
        f'<meta name="twitter:title" content="{APP_TITLE}">'
        f'<meta name="twitter:description" content="{APP_DESCRIPTION}">'
        f'<meta name="twitter:image" content="{SOCIAL_IMAGE_URL}">'
    )

    if "<title>Ask Arib</title>" in html:
        return

    if title_tag not in html:
        raise RuntimeError(
            f"Could not find the Streamlit title placeholder in {index_path}"
        )

    index_path.write_text(
        html.replace(title_tag, metadata_tags, 1),
        encoding="utf-8",
    )


if __name__ == "__main__":
    streamlit_root = Path(streamlit.__file__).resolve().parent
    streamlit_index = streamlit_root / "static" / "index.html"
    inject_social_metadata(streamlit_index)
    print(f"Injected social metadata into {streamlit_index}")
