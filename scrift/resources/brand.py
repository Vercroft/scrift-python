"""Brand resource - look up a brand by domain."""

from scrift._http import HttpClient
from scrift._responses import brand_response_from_http
from scrift.models import BrandResponse


class BrandResource:
    """Operations on /v1/brand."""

    def __init__(self, http: HttpClient) -> None:
        """Take the transport that every request goes through."""
        self._http = http

    def get(self, domain: str) -> BrandResponse:
        """Look up a brand by its website domain."""
        response = self._http.get("/v1/brand", params={"domain": domain})
        return brand_response_from_http(response)
