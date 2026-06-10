import pytest

from app.security.ingest import (
    IngestValidationError,
    is_safe_ingest_url,
    safe_extract_path,
    validate_upload,
)


class TestValidateUpload:
    def test_accepts_known_vector_formats(self) -> None:
        assert validate_upload("districts.geojson", 1000) == ".geojson"
        assert validate_upload("ROADS.ZIP", 1000) == ".zip"
        assert validate_upload("track.GPX", 50) == ".gpx"

    def test_rejects_unknown_extension(self) -> None:
        with pytest.raises(IngestValidationError):
            validate_upload("malware.exe", 1000)

    def test_rejects_empty_and_oversize(self) -> None:
        with pytest.raises(IngestValidationError):
            validate_upload("a.geojson", 0)
        with pytest.raises(IngestValidationError):
            validate_upload("a.geojson", 10 * 1024**3)


class TestSafeExtractPath:
    def test_allows_nested_members(self, tmp_path) -> None:
        target = safe_extract_path(tmp_path, "shp/roads.shp")
        assert str(target).startswith(str(tmp_path.resolve()))

    def test_blocks_traversal(self, tmp_path) -> None:
        with pytest.raises(IngestValidationError):
            safe_extract_path(tmp_path, "../../etc/passwd")

    def test_blocks_absolute_paths(self, tmp_path) -> None:
        with pytest.raises(IngestValidationError):
            safe_extract_path(tmp_path, "/etc/passwd")


class TestSsrfGuard:
    def test_allows_public_https(self) -> None:
        assert is_safe_ingest_url("https://example.com/data.geojson", resolve=False)

    def test_rejects_non_http_schemes(self) -> None:
        assert not is_safe_ingest_url("file:///etc/passwd")
        assert not is_safe_ingest_url("ftp://example.com/x")
        assert not is_safe_ingest_url("gopher://example.com")

    def test_rejects_localhost_and_private_literals(self) -> None:
        assert not is_safe_ingest_url("http://localhost/x")
        assert not is_safe_ingest_url("http://127.0.0.1/x")
        assert not is_safe_ingest_url("http://10.0.0.5/x")
        assert not is_safe_ingest_url("http://192.168.1.1/x")
        assert not is_safe_ingest_url("http://169.254.169.254/latest/meta-data")  # cloud metadata
        assert not is_safe_ingest_url("http://[::1]/x")

    def test_rejects_unresolvable_host(self) -> None:
        assert not is_safe_ingest_url("https://nonexistent.invalid/x", resolve=True)
