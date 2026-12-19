import hashlib
import json
from pathlib import Path


def markdown_files(data_dir: Path) -> list[Path]:
    """Return all Markdown files below a data directory, sorted by path.

    Args:
        data_dir: Directory to search recursively for Markdown files.

    Returns:
        A sorted list of paths to files with a `.md` extension.
    """
    if not data_dir.exists():
        return []
    return sorted(
        path
        for path in data_dir.rglob("*")
        if path.is_file() and path.suffix.lower() == ".md"
    )


def content_manifest(data_dir: Path) -> dict[str, str]:
    """Build a relative-path-to-SHA-256 mapping for Markdown content.

    Args:
        data_dir: Directory whose Markdown files should be hashed.

    Returns:
        A dictionary mapping each relative file path to its SHA-256 hash.
    """
    manifest = {}
    for path in markdown_files(data_dir):
        relative_path = path.relative_to(data_dir).as_posix()
        manifest[relative_path] = hashlib.sha256(path.read_bytes()).hexdigest()
    return manifest


def load_manifest(manifest_path: Path) -> dict[str, str]:
    """Load a saved manifest, returning an empty mapping for missing or invalid files.

    Args:
        manifest_path: Path to the JSON manifest file.

    Returns:
        The parsed relative-path-to-hash mapping. An empty dictionary is
        returned when the file is missing or cannot be decoded.
    """
    if not manifest_path.exists():
        return {}
    try:
        return json.loads(manifest_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def save_manifest(manifest_path: Path, manifest: dict[str, str]) -> None:
    """Write a JSON manifest to disk, creating its parent directory if needed.

    Args:
        manifest_path: Destination path for the JSON manifest.
        manifest: Relative-path-to-SHA-256 mapping to persist.

    Returns:
        None.
    """
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True),
        encoding="utf-8",
    )
