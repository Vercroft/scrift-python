# SDK Architecture

## Overview

The Scrift Python SDK targets **Python 3.14.10 or newer**. It is a thin, typed HTTP client over the Scrift REST API.
It follows the same resource-oriented pattern used by Anthropic, Stripe, and
OpenAI's Python SDKs - the gold standard for Python API clients in 2026.

## Layer structure

```
scrift/
├── _client.py          # Entry point - ScriftClient instantiation
├── _http.py            # HTTP transport - auth, retries, error mapping
├── _responses.py       # Reads an answer into its model, with the rate limit
├── _api_key.py         # Checks the shape of the API key
├── _slug.py            # Checks a slug and encodes it for a path
├── models.py           # Pydantic v2 response models (camelCase → snake_case)
├── exceptions.py       # Exception hierarchy
└── resources/
    ├── catalog.py      # CatalogResource - get, list, batch, search
    ├── svg.py          # SvgResource - get (returns raw bytes)
    ├── raster.py       # RasterResource - get_png, get_webp (return raw bytes)
    └── brand.py        # BrandResource - get by domain
```

## Dependency direction

```
_client.py
├── _api_key.py
└── resources/      (resources know about _http, _responses, _slug and models)
    ├── _http.py        (knows about exceptions only)
    ├── _responses.py   (knows about exceptions and models)
    └── _slug.py        (knows nothing of the package)
```

Dependencies point inward only. Resources never import each other.
`_http.py` never imports resources. `models.py` has zero imports from
this package - pure Pydantic.

## Adding a new endpoint

1. Backend ships the new route first
2. Add response model to `models.py`
3. Add a function to `_responses.py` that reads the answer into it
4. Add method to the relevant resource file in `resources/`; a slug goes into a path only through `quote_slug`
5. Add tests in `tests/`
6. Never touch `_client.py` or `_http.py` for new features

New top-level resource (e.g. webhooks):

1. Create `resources/webhooks.py`
2. Add `self.webhooks = WebhooksResource(self._http)` in `_client.py`
3. Export from `__init__.py`

## HTTP layer

- httpx sync client (async client planned for v2)
- 30s default timeout, configurable
- X-API-Key injected on every request
- User-Agent: scrift-python/{version}
- Retry once on 429 with Retry-After respect
- No retry on other 4xx - fail fast
- No retry without an answer (no network, a timeout): `APIError` with `status_code` `None` and the httpx error as its
  cause
- A success whose body does not fit its model: `APIError` with the status of the answer
- Error answers give their `error` and `message` only when they are text in a JSON object

## Models

All API responses use camelCase. SDK models expose snake_case via Pydantic
field aliases. `model_config = ConfigDict(populate_by_name=True)` on every
model allows construction by either name.

## Versioning

Follows semantic versioning (SemVer):

- PATCH: bug fixes, no API changes
- MINOR: new methods, backward compatible
- MAJOR: breaking changes (rename, remove, signature change)

Never make breaking changes in a minor or patch release. Before 1.0.0 a minor release may drop a Python version, as
0.3.0 did.
