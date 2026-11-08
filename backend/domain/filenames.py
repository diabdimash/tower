# backend/domain/filenames.py
"""Names for files the app writes, from a scan's or batch's name."""


def safe_filename(stem: str, fallback: str) -> str:
    """A name any file system takes: letters, digits and ` -_.()` kept, anything else `_`."""
    return ''.join(ch if ch.isalnum() or ch in ' -_.()' else '_' for ch in stem).strip() or fallback
