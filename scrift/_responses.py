"""Attach JSON models to HTTP responses (body + X-RateLimit-* headers)."""

import httpx
from pydantic import BaseModel

from scrift.exceptions import APIError
from scrift.models import (
    BatchResponse,
    BrandResponse,
    CatalogListResponse,
    RateLimitInfo,
    SearchResponse,
    ServiceResponse,
)


def _rate_limit_from_headers(headers: httpx.Headers) -> RateLimitInfo | None:
    limit = _header_int(headers, "x-ratelimit-limit")
    remaining = _header_int(headers, "x-ratelimit-remaining")
    reset_at = _header_int(headers, "x-ratelimit-reset")
    if limit is None and remaining is None and reset_at is None:
        return None
    return RateLimitInfo(limit=limit, remaining=remaining, reset_at=reset_at)


def _header_int(headers: httpx.Headers, name: str) -> int | None:
    try:
        return int(headers.get(name, ""))
    except ValueError:
        return None


def _read[Model: BaseModel](model: type[Model], response: httpx.Response) -> Model:
    """Read the body as *model*, and attach the rate limit of the headers."""
    try:
        obj = model.model_validate(response.json())
    except (ValueError, RecursionError) as exc:  # pydantic's ValidationError is a ValueError
        msg = f"The answer is not the JSON of a {model.__name__}"
        raise APIError(msg, status_code=response.status_code) from exc
    return obj.model_copy(update={"rate_limit": _rate_limit_from_headers(response.headers)})


def service_response_from_http(response: httpx.Response) -> ServiceResponse:
    return _read(ServiceResponse, response)


def brand_response_from_http(response: httpx.Response) -> BrandResponse:
    return _read(BrandResponse, response)


def batch_response_from_http(response: httpx.Response) -> BatchResponse:
    obj = _read(BatchResponse, response)
    results = {
        slug: (svc.model_copy(update={"rate_limit": obj.rate_limit}) if svc is not None else None)
        for slug, svc in obj.results.items()
    }
    return obj.model_copy(update={"results": results})


def catalog_list_response_from_http(response: httpx.Response) -> CatalogListResponse:
    obj = _read(CatalogListResponse, response)
    items = [item.model_copy(update={"rate_limit": obj.rate_limit}) for item in obj.items]
    return obj.model_copy(update={"items": items})


def search_response_from_http(response: httpx.Response) -> SearchResponse:
    obj = _read(SearchResponse, response)
    matches = [m.model_copy(update={"rate_limit": obj.rate_limit}) for m in obj.matches]
    return obj.model_copy(update={"matches": matches})
