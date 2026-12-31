"""Every fault of a request reaches the caller as an APIError that keeps its cause."""

from typing import TYPE_CHECKING
from unittest.mock import patch

import httpx
import pytest

from scrift import APIError, Scrift
from tests.conftest import ERROR_RATE_LIMIT

if TYPE_CHECKING:
    from collections.abc import Callable

    import respx

JSON_METHODS = [
    pytest.param(lambda client: client.catalog.get("stripe"), id="catalog.get"),
    pytest.param(lambda client: client.catalog.list(), id="catalog.list"),
    pytest.param(lambda client: client.catalog.batch(["stripe"]), id="catalog.batch"),
    pytest.param(lambda client: client.catalog.search("stripe"), id="catalog.search"),
    pytest.param(lambda client: client.brand.get("stripe.com"), id="brand.get"),
]
BYTES_METHODS = [
    pytest.param(lambda client: client.svg.get("stripe"), id="svg.get"),
    pytest.param(lambda client: client.raster.get_png("stripe"), id="raster.get_png"),
    pytest.param(lambda client: client.raster.get_webp("stripe"), id="raster.get_webp"),
]


@pytest.mark.parametrize("call", JSON_METHODS + BYTES_METHODS)
@pytest.mark.parametrize(
    "fault",
    [
        httpx.ConnectError("no route"),
        httpx.ReadTimeout("timed out"),
        httpx.RemoteProtocolError(""),
        httpx.DecodingError("incorrect header check"),
    ],
    ids=lambda fault: type(fault).__name__,
)
def test_no_answer(
    respx_mock: respx.MockRouter,
    client: Scrift,
    call: Callable[[Scrift], object],
    fault: httpx.RequestError,
) -> None:
    route = respx_mock.route().mock(side_effect=fault)
    with pytest.raises(APIError, match=type(fault).__name__) as exc_info:
        call(client)
    assert exc_info.value.status_code is None
    assert exc_info.value.__cause__ is fault
    assert route.call_count == 1, "a network fault is not tried again"


def test_no_answer_to_the_retry(respx_mock: respx.MockRouter, client: Scrift) -> None:
    fault = httpx.ConnectError("no route")
    respx_mock.route().mock(side_effect=[httpx.Response(429, json=ERROR_RATE_LIMIT), fault])
    with patch("scrift._http.time.sleep"), pytest.raises(APIError) as exc_info:
        client.catalog.get("stripe")
    assert exc_info.value.status_code is None
    assert exc_info.value.__cause__ is fault


def test_a_text_too_long_for_a_url(client: Scrift) -> None:
    with pytest.raises(APIError) as exc_info:
        client.catalog.search("a" * 70_000)
    assert isinstance(exc_info.value.__cause__, httpx.InvalidURL)


@pytest.mark.parametrize("call", JSON_METHODS)
@pytest.mark.parametrize(
    "body",
    [
        pytest.param(b"<html>Sign in</html>", id="no-json"),
        pytest.param(b"[]", id="another-shape"),
        pytest.param(b"\xff\xfe\x00", id="no-text"),
        pytest.param(b"[" * 200_000, id="nested-too-deep"),
    ],
)
def test_a_good_status_with_a_body_that_does_not_fit(
    respx_mock: respx.MockRouter, client: Scrift, call: Callable[[Scrift], object], body: bytes
) -> None:
    respx_mock.route().mock(return_value=httpx.Response(200, content=body))
    with pytest.raises(APIError) as exc_info:
        call(client)
    assert exc_info.value.status_code == 200
    assert exc_info.value.__cause__ is not None
