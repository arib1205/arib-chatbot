import json

from src.content_manifest import (
    content_manifest,
    load_manifest,
    markdown_files,
    save_manifest,
)


def test_markdown_files_finds_nested_markdown(tmp_path):
    nested = tmp_path / "nested"
    nested.mkdir()
    (nested / "profile.MD").write_text("# Profile", encoding="utf-8")
    (tmp_path / "ignored.txt").write_text("ignore", encoding="utf-8")

    files = markdown_files(tmp_path)

    assert [path.name for path in files] == ["profile.MD"]


def test_content_manifest_contains_relative_hashes(tmp_path):
    (tmp_path / "profile.md").write_text("# Profile", encoding="utf-8")

    manifest = content_manifest(tmp_path)

    assert set(manifest) == {"profile.md"}
    assert len(manifest["profile.md"]) == 64


def test_manifest_round_trip(tmp_path):
    manifest_path = tmp_path / "storage" / "manifest.json"
    expected = {"profile.md": "abc123"}

    save_manifest(manifest_path, expected)

    assert json.loads(manifest_path.read_text(encoding="utf-8")) == expected
    assert load_manifest(manifest_path) == expected


def test_load_manifest_returns_empty_mapping_for_invalid_json(tmp_path):
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text("{invalid", encoding="utf-8")

    assert load_manifest(manifest_path) == {}
