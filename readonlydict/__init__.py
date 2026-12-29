"""Drop-in read-only dictionary with 100% typing and runtime compatibility."""

__all__ = ["HashableMapping", "Item", "Items", "ReadonlyDict"]
__version__ = "2.2.0"

# standard library
from collections.abc import Hashable, Iterable, Iterator, Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, overload

# type variables
K = TypeVar("K", bound=Hashable)
V_co = TypeVar("V_co", covariant=True)
K2 = TypeVar("K2", bound=Hashable)
V2 = TypeVar("V2")


# public features
Item = tuple[K, V_co]
"""Type alias for a key-value pair of a mapping."""


Items = Iterable[Item[K, V_co]]
"""Type alias for an iterable of key-value pairs of a mapping."""


class HashableMapping(Hashable, Mapping[K, V_co]):
    """Abstract base class for mappings that are also hashable."""


class ReadonlyDict(HashableMapping[K, V_co]):
    """Drop-in read-only dictionary with 100% typing and runtime compatibility.

    - ``ReadonlyDict()`` -> New empty read-only dictionary.
    - ``ReadonlyDict(mapping)`` -> New read-only dictionary
      initialized from a mapping object's ``(key, value)`` pairs.
    - ``ReadonlyDict(iterable)`` -> New read-only dictionary
      initialized as if via: ``d = {}; for k, v in iterable: d[k] = v``.
    - ``ReadonlyDict(**kwargs)`` -> New read-only dictionary
      initialized with the ``name=value`` pairs in the keyword argument list.
      For example: ``ReadonlyDict(one=1, two=2)``.

    Note:
        While this dictionary is immutable, calling ``hash()`` on it requires
        that all of its values are also hashable. If the dictionary contains
        unhashable values (e.g., lists or standard dicts), a ``TypeError``
        will be raised when the hash is computed.
    """

    _data: dict[K, V_co]
    """Built-in dictionary that stores the key-value pairs."""

    _hash: int | None
    """Cached hash value. It is ``None`` until the hash is computed."""

    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    # methods for initialization
    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    if TYPE_CHECKING:
        # fmt: off
        @overload
        def __new__(cls, iterable: Items[K, V_co], /) -> Self: ...  # pyright: ignore
        @overload
        def __new__(cls, iterable: Items[K, V_co], /, **kwargs: V2) -> "ReadonlyDict[K | str, V_co | V2]": ...
        @overload
        def __new__(cls, mapping: Mapping[K, V_co], /) -> Self: ...  # pyright: ignore
        @overload
        def __new__(cls, mapping: Mapping[K, V_co], /, **kwargs: V2) -> "ReadonlyDict[K | str, V_co | V2]": ...
        @overload
        def __new__(cls, **kwargs: V2) -> "ReadonlyDict[str, V2]": ...
        # fmt: on
        def __new__(cls, *args: Any, **kwargs: Any) -> Any: ...  # type: ignore[misc]

    else:

        def __init__(self, *args: Any, **kwargs: Any) -> None:
            """Initialize ``self``. See ``help(type(self))`` for accurate signature."""
            self._data = dict(*args, **kwargs)
            self._hash = None

    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    # methods for immutability
    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    def __copy__(self) -> Self:
        """Return ``self`` for a shallow copy."""
        return self

    def __hash__(self) -> int:
        """Return ``hash(self)``."""
        if self._hash is None:
            self._hash = hash(frozenset(self._data.items()))

        return self._hash

    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    # methods for instantiation
    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    def __getitem__(self, key: K, /) -> V_co:
        """Return ``self[key]``."""
        return self._data[key]

    def __iter__(self) -> Iterator[K]:
        """Return ``iter(self)``."""
        return iter(self._data)

    def __len__(self) -> int:
        """Return ``len(self)``."""
        return len(self._data)

    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    # methods to be compatible with built-in dictionary
    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    def copy(self) -> Self:
        """Return a shallow copy of ``self``.

        Returns:
            The dictionary itself, because it is immutable.
        """
        return self

    # fmt: off
    @overload
    @classmethod
    def fromkeys(cls, iterable: Iterable[K2], /) -> "ReadonlyDict[K2, None]": ...
    @overload
    @classmethod
    def fromkeys(cls, iterable: Iterable[K2], value: V2, /) -> "ReadonlyDict[K2, V2]": ...
    # fmt: on
    @classmethod
    def fromkeys(cls, iterable: Iterable[Any], value: Any = None, /) -> Any:
        """Create a new read-only dictionary with given keys and a single value.

        Args:
            iterable: Iterable of keys.
            value: Value shared by all the keys.

        Returns:
            New read-only dictionary.
        """
        return cls(dict.fromkeys(iterable, value))

    def _repr_pretty_(self, printer: Any, cycle: bool, /) -> None:
        """Define pretty printing rules of IPython for ``self``.

        Args:
            printer: Pretty printer of IPython.
            cycle: Whether a reference cycle is detected.
        """
        name = self.__class__.__name__

        if cycle:
            printer.text(f"{name}({{...}})")
        else:
            with printer.group(len(name) + 1, f"{name}(", ")"):
                printer.pretty(self._data)

    def __or__(self, value: Mapping[K2, V2], /) -> "ReadonlyDict[K | K2, V_co | V2]":
        """Return ``self|value``."""
        if not isinstance(value, Mapping):  # pyright: ignore
            return NotImplemented

        return self.__class__(self._data | dict(value))  # pyright: ignore # ty: ignore

    def __ror__(self, value: Mapping[K2, V2], /) -> dict[K | K2, V_co | V2]:
        """Return ``value|self``."""
        if not isinstance(value, Mapping):  # pyright: ignore
            return NotImplemented

        return dict(value) | self._data

    def __repr__(self) -> str:
        """Return ``repr(self)``."""
        return f"{self.__class__.__name__}({self._data!r})"

    def __reversed__(self) -> Iterator[K]:
        """Return ``reversed(self)``."""
        return reversed(self._data)
