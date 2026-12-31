"""A slug is always one part of the path, and one that cannot be is refused."""

from typing import TYPE_CHECKING

import httpx
import pytest

from scrift import NotFoundError, Scrift

if TYPE_CHECKING:
    from collections.abc import Callable

    import respx

type Call = Callable[[Scrift, str], object]

CATALOG = pytest.param("catalog", lambda client, slug: client.catalog.get(slug), id="catalog.get")
SVG = pytest.param("svg", lambda client, slug: client.svg.get(slug), id="svg.get")
PNG = pytest.param("png", lambda client, slug: client.raster.get_png(slug), id="raster.get_png")
WEBP = pytest.param(
    "webp", lambda client, slug: client.raster.get_webp(slug), id="raster.get_webp"
)


@pytest.mark.parametrize(("kind", "call"), [CATALOG, SVG, PNG, WEBP])
@pytest.mark.parametrize(
    ("slug", "sent"),
    [
        ("../brand?domain=x", "..%2Fbrand%3Fdomain%3Dx"),
        ("a/b", "a%2Fb"),
        ("a?b=1", "a%3Fb%3D1"),
        ("a#b", "a%23b"),
        ("%2e%2e", "%252e%252e"),
        ("caf\u00e9/a", "caf%C3%A9%2Fa"),
    ],
)
def test_the_slug_stays_one_part_of_the_path(
    respx_mock: respx.MockRouter, client: Scrift, kind: str, call: Call, slug: str, sent: str
) -> None:
    route = respx_mock.route().mock(return_value=httpx.Response(404))
    with pytest.raises(NotFoundError):
        call(client, slug)
    assert route.calls.last.request.url.raw_path == f"/v1/{kind}/{sent}".encode()


@pytest.mark.parametrize(("kind", "call"), [CATALOG, SVG, PNG, WEBP])
@pytest.mark.parametrize("slug", [".", ".."])
def test_a_dot_segment_is_refused(
    respx_mock: respx.MockRouter, client: Scrift, kind: str, call: Call, slug: str
) -> None:
    route = respx_mock.route().mock(return_value=httpx.Response(404))
    with pytest.raises(ValueError, match=r"slug must not be"):
        call(client, slug)
    assert not route.called, f"a request went to /v1/{kind}"


# The raster methods refuse these too: tests/test_raster_validation.py.
@pytest.mark.parametrize(("kind", "call"), [CATALOG, SVG])
@pytest.mark.parametrize("slug", ["", "   ", None])
def test_an_empty_slug_is_refused(
    respx_mock: respx.MockRouter, client: Scrift, kind: str, call: Call, slug: str
) -> None:
    route = respx_mock.route().mock(return_value=httpx.Response(404))
    with pytest.raises(ValueError, match="slug must be a non-empty string"):
        call(client, slug)
    assert not route.called, f"a request went to /v1/{kind}"
