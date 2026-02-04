"""File integrity checker for corrupted or misidentified files."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

from langchain.tools import tool

from utils.logger import get_logger

logger = get_logger("file_integrity_checker")

try:  # pragma: no cover - environment dependent
    import magic
except ImportError:  # pragma: no cover - environment dependent
    magic = None

EXTENSION_MIME_MAP: Dict[str, str] = {
    ".pdf": "application/pdf",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".txt": "text/plain",
    ".csv": "text/plain",
    ".json": "application/json",
    ".zip": "application/zip",
    ".tar": "application/x-tar",
    ".gz": "application/gzip",
    ".mp3": "audio/mpeg",
    ".mp4": "video/mp4",
}


def _detect_mime(filepath: Path) -> str:
    if magic is None:
        return "unknown"
    try:
        mime = magic.Magic(mime=True)
        return mime.from_file(str(filepath))
    except Exception:  # pragma: no cover - defensive
        return "unknown"


def validate_file_header(filepath: str) -> Tuple[str, str]:
    """Return (detected_type, expected_type) tuple.

    Args:
        filepath: Path to file.

    Returns:
        Tuple with detected mime type and expected mime type.
    """
    path = Path(filepath)
    detected = _detect_mime(path)
    expected = EXTENSION_MIME_MAP.get(path.suffix.lower(), "unknown")
    return detected, expected


@tool
def check_file_integrity(path: str) -> dict:
    """Verify file integrity by checking headers against extensions.

    Args:
        path: File or directory path.

    Returns:
        Dictionary with integrity report.
    """
    target = Path(path).expanduser()
    report = {
        "scanned": 0,
        "issues": 0,
        "files": [],
    }

    files = [target] if target.is_file() else list(target.rglob("*"))
    for file_path in files:
        if not file_path.is_file():
            continue
        report["scanned"] += 1
        detected, expected = validate_file_header(str(file_path))
        mismatch = expected != "unknown" and detected != "unknown" and expected != detected
        corrupted = detected == "unknown"

        status = "ok"
        if mismatch or corrupted:
            status = "issue"
            report["issues"] += 1

        report["files"].append(
            {
                "path": str(file_path),
                "detected_type": detected,
                "expected_type": expected,
                "status": status,
                "reason": "type mismatch" if mismatch else ("unknown type" if corrupted else "ok"),
            }
        )

    logger.info("Integrity check completed: %s", report)
    return report
