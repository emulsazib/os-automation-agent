from pathlib import Path

from tools.file_integrity_checker import check_file_integrity, validate_file_header


def test_validate_file_header(monkeypatch, tmp_path: Path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("hello")

    monkeypatch.setattr(
        "tools.file_integrity_checker._detect_mime", lambda _: "text/plain"
    )
    detected, expected = validate_file_header(str(file_path))
    assert detected == "text/plain"
    assert expected == "text/plain"


def test_check_file_integrity(monkeypatch, tmp_path: Path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("hello")
    monkeypatch.setattr(
        "tools.file_integrity_checker._detect_mime", lambda _: "text/plain"
    )
    report = check_file_integrity(str(tmp_path))
    assert report["scanned"] == 1
    assert report["issues"] == 0
