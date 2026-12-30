"""Angle measurement methods. Each module defines measure(mask, **params) -> Measurement."""

from importlib import import_module
from typing import Callable

from lordosis.types import Measurement

Method = Callable[..., Measurement]


def get_method(name: str) -> Method:
    """measure() of lordosis/methods/<name>.py."""
    try:
        module = import_module(f"lordosis.methods.{name}")
    except ModuleNotFoundError as error:
        if error.name == f"lordosis.methods.{name}":
            raise ValueError(f"No method {name!r}: add src/lordosis/methods/{name}.py") from None
        raise
    return module.measure
