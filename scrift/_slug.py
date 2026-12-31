"""Slug checks, and the slug as one part of a URL path."""

from urllib.parse import quote


def is_blank(slug: object) -> bool:
    """Tell whether *slug* names nothing: no text, empty, or only whitespace."""
    return not isinstance(slug, str) or not slug.strip()


def quote_slug(slug: str) -> str:
    """Encode *slug* so that it stays one part of the path.

    Raise ValueError if it is blank, or "." or "..", which no encoding keeps in a path.
    """
    if is_blank(slug):
        msg = "slug must be a non-empty string"
        raise ValueError(msg)
    if slug in {".", ".."}:
        msg = f"slug must not be {slug!r}"
        raise ValueError(msg)
    return quote(slug, safe="")
