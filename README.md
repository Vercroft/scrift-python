# scrift

Python SDK for the [Scrift](https://scrift.app) brand asset API. Fetch brand colours, SVG logos, raster exports, and metadata for thousands of companies - one API call at a time.

[![CI](https://github.com/Vercroft/scrift-python/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Vercroft/scrift-python/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/Vercroft/scrift-python/badge)](https://scorecard.dev/viewer/?uri=github.com/Vercroft/scrift-python)

## Installation

```bash
pip install scrift
```

It needs Python 3.14.10 or newer. On Python 3.13, or on 3.14 before 3.14.10, pip installs
0.2.3.

## Quick start

```python
from scrift import Scrift

with Scrift(api_key="scrf_...") as client:
    # Look up a single brand
    brand = client.catalog.get("stripe")
    print(brand.name, brand.brand_color)  # Stripe 635BFF
    print(brand.rate_limit)  # RateLimitInfo from X-RateLimit-* headers (or None)

    # List the catalog
    page = client.catalog.list(limit=10)
    for item in page.items:
        print(item.slug)

    # Batch lookup (up to 50 slugs)
    batch = client.catalog.batch(["stripe", "github", "vercel"])
    print(batch.found, batch.not_found)

    # Search by name
    results = client.catalog.search("stripe")
    for match in results.matches:
        print(match.slug, match.name)

    # Fetch an SVG logo
    svg_bytes = client.svg.get("stripe", variant="dark")

    # PNG / WebP (size is an API-defined enum, e.g. 32 … 512)
    png_bytes = client.raster.get_png("stripe", size=128, variant="mono")
    webp_bytes = client.raster.get_webp("stripe", size=256)

    # Look up a brand by domain
    info = client.brand.get("stripe.com")
    print(info.variants)  # ['color', 'mono', 'wordmark']
```

## Method reference

| Method | Description |
|---|---|
| `client.catalog.get(slug)` | Single brand by slug |
| `client.catalog.list(limit=, offset=)` | Paginated catalog list |
| `client.catalog.batch(slugs)` | Batch lookup (max 50) |
| `client.catalog.search(query, limit=)` | Search by name (min 2 chars) |
| `client.svg.get(slug, variant=)` | Raw SVG bytes |
| `client.raster.get_png(slug, size=, variant=)` | Raw PNG bytes |
| `client.raster.get_webp(slug, size=, variant=)` | Raw WebP bytes |
| `client.brand.get(domain)` | Brand lookup by domain |

### SVG variants

`mono`, `color`, `dark`, `light`, `wordmark`, `icon`

### Error handling

```python
from scrift import Scrift, NotFoundError, RateLimitError

with Scrift(api_key="scrf_...") as client:
    try:
        brand = client.catalog.get("nonexistent")
    except NotFoundError as e:
        print(e.error_code)  # service_not_found
    except RateLimitError as e:
        print(f"Retry after {e.retry_after}s")
```

Every fault of a request raises a `ScriftError`, which carries `status_code`, `error_code`, and `message`. An argument
that cannot be right, such as an empty slug, raises `ValueError` before anything is sent.

| Exception | HTTP status |
|---|---|
| `AuthenticationError` | 401 |
| `NotFoundError` | 404 |
| `ValidationError` | 422 |
| `RateLimitError` (`ScriftRateLimitError`) | 429 (auto-retries once, capped at 30s) |
| `APIError` | every other status |
| `APIError` | no answer, such as a timeout or no network: `status_code` is `None`, and `__cause__` is the error behind it |
| `APIError` | a success whose body cannot be read: `status_code` is that of the answer |

## Links

- [Scrift](https://scrift.app)
- [API Documentation](https://docs.scrift.app)
- [Changelog](https://github.com/Vercroft/scrift-python/blob/main/docs/CHANGELOG.md)
- [Contributing](https://github.com/Vercroft/scrift-python/blob/main/docs/CONTRIBUTING.md) and [architecture](https://github.com/Vercroft/scrift-python/blob/main/docs/ARCHITECTURE.md)
- [Issues](https://github.com/Vercroft/scrift-python/issues), or write to [support@scrift.app](mailto:support@scrift.app)
- Security issues: report them privately through the repository's [Security tab](https://github.com/Vercroft/scrift-python/security)
  ("Report a vulnerability"), never in a public issue
- [TypeScript SDK](https://github.com/Vercroft/scrift-js)

## License

MIT, see [LICENSE](https://github.com/Vercroft/scrift-python/blob/main/LICENSE).
