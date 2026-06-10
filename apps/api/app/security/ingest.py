"""Ingest safety guardrails (PRD §8; CLAUDE.md §4.4–§4.5).

Untrusted uploads and user-supplied URLs are hostile input. These pure helpers
are the first line of defence, used by the upload endpoint (validation), the
sandboxed worker (zip-slip-safe extraction, Sprint 3), and URL ingest (SSRF
guard, Sprint 9). Kept dependency-free and fully unit-tested.
"""

import ipaddress
import os
import socket
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse

# Core vector formats accepted in Sprint 3 (extended set arrives in Sprint 9).
ALLOWED_VECTOR_EXTENSIONS = {
    ".geojson",
    ".json",
    ".zip",  # zipped shapefile / file-gdb
    ".kml",
    ".kmz",
    ".csv",
    ".gpx",
    ".gpkg",
}

# PRD §5.2 targets uploads up to 5 GB.
MAX_UPLOAD_BYTES = 5 * 1024**3


class IngestValidationError(ValueError):
    """Raised when an upload/URL fails a safety or format check."""


def validate_upload(
    filename: str,
    size_bytes: int,
    *,
    allowed_extensions: set[str] = ALLOWED_VECTOR_EXTENSIONS,
    max_bytes: int = MAX_UPLOAD_BYTES,
) -> str:
    """Validate a file by extension and size before any parsing. Returns the
    lower-cased extension, or raises IngestValidationError."""
    ext = PurePosixPath(filename.lower()).suffix
    if ext not in allowed_extensions:
        raise IngestValidationError(f"Unsupported file type: {ext or '(none)'}")
    if size_bytes <= 0:
        raise IngestValidationError("File is empty")
    if size_bytes > max_bytes:
        raise IngestValidationError(
            f"File exceeds the {max_bytes // 1024**3} GB limit"
        )
    return ext


def safe_extract_path(base_dir: str | os.PathLike[str], member_name: str) -> Path:
    """Resolve an archive member to an absolute path under base_dir, guarding
    against zip-slip (``../`` traversal and absolute paths). Raises on escape."""
    base = Path(base_dir).resolve()
    target = (base / member_name).resolve()
    try:
        if os.path.commonpath([str(base), str(target)]) != str(base):
            raise IngestValidationError(f"Unsafe archive entry: {member_name!r}")
    except ValueError as exc:  # e.g. different drives / mixed absolute
        raise IngestValidationError(f"Unsafe archive entry: {member_name!r}") from exc
    return target


def _blocked_ip(ip: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    return (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_reserved
        or ip.is_multicast
        or ip.is_unspecified
    )


def is_safe_ingest_url(url: str, *, resolve: bool = True) -> bool:
    """SSRF guard for URL ingest (PRD §8): allow only http(s) to public hosts;
    deny internal/private/loopback/link-local ranges. When ``resolve`` is set,
    every resolved address must also be public."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return False
    host = parsed.hostname
    if not host:
        return False

    # Literal IP host.
    try:
        return not _blocked_ip(ipaddress.ip_address(host))
    except ValueError:
        pass

    if host.lower() == "localhost" or host.lower().endswith(".localhost"):
        return False

    if resolve:
        try:
            infos = socket.getaddrinfo(host, None)
        except socket.gaierror:
            return False
        for info in infos:
            addr = str(info[4][0])
            try:
                if _blocked_ip(ipaddress.ip_address(addr.split("%")[0])):
                    return False
            except ValueError:
                return False
    return True
