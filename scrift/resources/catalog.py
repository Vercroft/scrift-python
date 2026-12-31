"""Catalog resource - list, get, batch, search."""

import builtins
from typing import Final

from scrift._http import HttpClient
from scrift._responses import (
    batch_response_from_http,
    catalog_list_response_from_http,
    search_response_from_http,
    service_response_from_http,
)
from scrift.models import BatchResponse, CatalogListResponse, SearchResponse, ServiceResponse

_MAX_LIST_LIMIT: Final = 200
_MAX_BATCH_SLUGS: Final = 50


class CatalogResource:
    """Operations on /v1/catalog and /v1/search."""

    def __init__(self, http: HttpClient) -> None:
        """Take the transport that every request goes through."""
        self._http = http

    def get(self, slug: str) -> ServiceResponse:
        """Get a single brand by slug."""
        response = self._http.get(f"/v1/catalog/{slug}")
        return service_response_from_http(response)

    def list(
        self,
        *,
        limit: int = 50,
        offset: int = 0,
    ) -> CatalogListResponse:
        """List catalog entries with pagination."""
        if limit < 1:
            msg = "limit must be >= 1"
            raise ValueError(msg)
        if limit > _MAX_LIST_LIMIT:
            msg = f"limit must be <= {_MAX_LIST_LIMIT}"
            raise ValueError(msg)
        if offset < 0:
            msg = "offset must be >= 0"
            raise ValueError(msg)
        params: dict[str, object] = {"limit": limit, "offset": offset}
        response = self._http.get("/v1/catalog", params=params)
        return catalog_list_response_from_http(response)

    def batch(self, slugs: builtins.list[str]) -> BatchResponse:
        """Look up multiple brands by slug (max 50)."""
        if not slugs:
            msg = "slugs must be a non-empty list"
            raise ValueError(msg)
        if len(slugs) > _MAX_BATCH_SLUGS:
            msg = f"batch() accepts at most {_MAX_BATCH_SLUGS} slugs, got {len(slugs)}"
            raise ValueError(msg)
        if any(
            not isinstance(s, str)  # type: ignore[redundant-expr]  # callers without a type checker
            or not s.strip()
            for s in slugs
        ):
            msg = "every slug must be a non-empty string"
            raise ValueError(msg)
        response = self._http.post("/v1/catalog/batch", json={"slugs": slugs})
        return batch_response_from_http(response)

    def search(
        self,
        query: str,
        *,
        limit: int | None = None,
    ) -> SearchResponse:
        """Search the catalog by name."""
        params: dict[str, object] = {"q": query}
        if limit is not None:
            params["limit"] = limit
        response = self._http.get("/v1/search", params=params)
        return search_response_from_http(response)
