"""PNG and WebP raster endpoints - raw image bytes."""

from typing import Any

from scrift._http import HttpClient
from scrift._slug import quote_slug

_VALID_RASTER_SIZES: frozenset[int] = frozenset({32, 64, 128, 256, 512})


def _validate_size(size: int | None) -> None:
    if size is not None and size not in _VALID_RASTER_SIZES:
        msg = f"size must be one of {sorted(_VALID_RASTER_SIZES)}, got {size}"
        raise ValueError(msg)


class RasterResource:
    """Operations on /v1/png and /v1/webp."""

    def __init__(self, http: HttpClient) -> None:
        """Take the transport that every request goes through."""
        self._http = http

    def get_png(
        self,
        slug: str,
        *,
        size: int | None = None,
        variant: str | None = None,
    ) -> bytes:
        """Fetch PNG bytes for *slug* (``GET /v1/png/{slug}``).

        Allowed ``size`` values: 32, 64, 128, 256, 512.
        """
        return self._get("png", slug, size, variant)

    def get_webp(
        self,
        slug: str,
        *,
        size: int | None = None,
        variant: str | None = None,
    ) -> bytes:
        """Fetch WebP bytes for *slug* (``GET /v1/webp/{slug}``)."""
        return self._get("webp", slug, size, variant)

    def _get(self, kind: str, slug: str, size: int | None, variant: str | None) -> bytes:
        path = f"/v1/{kind}/{quote_slug(slug)}"
        _validate_size(size)
        return self._http.get(path, params=_raster_params(size, variant)).content


def _raster_params(size: int | None, variant: str | None) -> dict[str, Any] | None:
    p: dict[str, Any] = {}
    if size is not None:
        p["size"] = size
    if variant is not None:
        p["variant"] = variant
    return p or None
