"""SVG resource - fetch raw SVG bytes for a brand."""

from scrift._http import HttpClient
from scrift._slug import quote_slug


class SvgResource:
    """Operations on /v1/svg."""

    def __init__(self, http: HttpClient) -> None:
        """Take the transport that every request goes through."""
        self._http = http

    def get(
        self,
        slug: str,
        *,
        variant: str | None = None,
    ) -> bytes:
        """Fetch raw SVG bytes for *slug*.

        Returns the response body as ``bytes``.
        """
        params: dict[str, object] = {}
        if variant is not None:
            params["variant"] = variant
        response = self._http.get(f"/v1/svg/{quote_slug(slug)}", params=params or None)
        return response.content
