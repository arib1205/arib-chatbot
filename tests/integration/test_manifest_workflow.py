from src.content_manifest import (
    content_manifest,
    load_manifest,
    save_manifest,
)


def test_manifest_detects_profile_content_change(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    profile = data_dir / "profile.md"
    profile.write_text("# First", encoding="utf-8")

    manifest_path = tmp_path / "storage" / "manifest.json"
    first_manifest = content_manifest(data_dir)
    save_manifest(manifest_path, first_manifest)

    profile.write_text("# Updated", encoding="utf-8")
    second_manifest = content_manifest(data_dir)

    assert load_manifest(manifest_path) == first_manifest
    assert second_manifest != first_manifest
