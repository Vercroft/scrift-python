"""Every public method's signature can be read while the program runs.

Tools that build a form, a command or a schema from a function call ``inspect.signature``. It
evaluates the annotations, so a type that the package imports only for the type checker would
raise ``NameError`` there.
"""

import inspect

import pytest

import scrift

METHODS = [
    pytest.param(function, id=f"{name}.{attribute}")
    for name in scrift.__all__
    for attribute, function in vars(getattr(scrift, name)).items()
    if inspect.isfunction(function) and not attribute.startswith("_")
]


def test_the_public_methods_were_found() -> None:
    assert scrift.CatalogResource.get in [parameter.values[0] for parameter in METHODS]


@pytest.mark.parametrize("method", METHODS)
def test_the_signature_can_be_read(method: object) -> None:
    assert callable(method)
    signature = inspect.signature(method)
    assert signature.return_annotation is not inspect.Signature.empty
