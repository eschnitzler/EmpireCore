"""The shapes an effect value is sent in, apart from what reads them so that the packet models can name them."""

from typing import TYPE_CHECKING, TypeAlias, Union

from typing_extensions import TypeAliasType

EffectValueScalar: TypeAlias = float | str | None
"""One element of a value array: a JavaScript number, a text, or null."""

if TYPE_CHECKING:
    EffectValueItem: TypeAlias = Union[float, str, None, tuple["EffectValueItem", ...], dict[str, object]]
else:
    EffectValueItem = TypeAliasType(
        "EffectValueItem", "EffectValueScalar | tuple[EffectValueItem, ...] | dict[str, object]"
    )
"""An element of a value array: a scalar, an array of elements, or an object."""

EffectValueArray: TypeAlias = tuple[EffectValueItem, ...]
"""A bonus's value array as the server sends it: numbers, texts, objects, or arrays of them."""
