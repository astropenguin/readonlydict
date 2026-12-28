# pyright: reportUnnecessaryTypeIgnoreComment=error

# standard library
from copy import copy
from typing import TYPE_CHECKING, assert_type

# dependencies
from readonlydict import ReadonlyDict

# static-type tests
# (type checkers differ in whether they widen literals, so use non-literal values)
INT = int("0")
STR = str(0)

assert_type(ReadonlyDict(a=INT), ReadonlyDict[str, int])
assert_type(ReadonlyDict({"a": INT}), ReadonlyDict[str, int])
assert_type(ReadonlyDict({"a": INT}, b=STR), ReadonlyDict[str, int | str])
assert_type(ReadonlyDict({"a": INT}.items()), ReadonlyDict[str, int])
assert_type(ReadonlyDict({"a": INT}.items(), b=STR), ReadonlyDict[str, int | str])
assert_type(ReadonlyDict.fromkeys(["a", "b"]), ReadonlyDict[str, None])
assert_type(ReadonlyDict.fromkeys(["a", "b"], INT), ReadonlyDict[str, int])
assert_type(ReadonlyDict({"a": STR}) | {"b": INT}, ReadonlyDict[str, int | str])
assert_type({"a": STR} | ReadonlyDict(b=INT), dict[str, int | str])

if TYPE_CHECKING:
    rd = ReadonlyDict(a=INT)

    # wrong arguments
    ReadonlyDict(0)  # type: ignore
    ReadonlyDict([0])  # type: ignore
    ReadonlyDict({"a": INT}, {"b": INT})  # type: ignore
    ReadonlyDict.fromkeys(0)  # type: ignore
    ReadonlyDict.fromkeys(["a"], value=INT)  # type: ignore

    # unhashable keys
    ReadonlyDict([([], INT)])  # type: ignore
    ReadonlyDict.fromkeys([[]])  # type: ignore

    # in-place changes
    rd["a"] = INT  # type: ignore
    del rd["a"]  # type: ignore
    rd.clear()  # type: ignore
    rd.pop("a")  # type: ignore
    rd.popitem()  # type: ignore
    rd.setdefault("a", INT)  # type: ignore
    rd.update({"a": INT})  # type: ignore

    # wrong operands and keys
    rd | 0  # type: ignore
    0 | rd  # type: ignore
    rd[0]  # type: ignore

    # incompatible types
    r0: ReadonlyDict[int, int] = ReadonlyDict(a=INT)  # type: ignore
    r1: ReadonlyDict[str, str] = ReadonlyDict(a=INT)  # type: ignore
    r2: ReadonlyDict[str, int] = ReadonlyDict({"a": INT}, b=STR)  # type: ignore
    r3: ReadonlyDict[str, int] = ReadonlyDict.fromkeys(["a"])  # type: ignore
    r4: ReadonlyDict[str, int] = rd | {"b": STR}  # type: ignore
    r5: ReadonlyDict[str, int] = {"a": INT}  # type: ignore
    r6: dict[str, int] = rd  # type: ignore


# runtime tests
def test_copy() -> None:
    ret = ReadonlyDict(a=0, b=1).copy()
    assert ret.copy() is ret
    assert copy(ret) is ret


def test_fromkeys() -> None:
    ret_0 = ReadonlyDict.fromkeys(["a", "b"])
    assert ret_0 == dict.fromkeys(["a", "b"])
    assert isinstance(ret_0, ReadonlyDict)

    ret_1 = ReadonlyDict.fromkeys(["a", "b"], 0)
    assert ret_1 == dict.fromkeys(["a", "b"], 0)
    assert isinstance(ret_1, ReadonlyDict)


def test_hash() -> None:
    assert (
        (ret := hash(ReadonlyDict(a=0, b=1)))
        == hash(ReadonlyDict({"a": 0}, b=1))
        == hash(ReadonlyDict({"a": 0, "b": 1}))
        == hash(ReadonlyDict([("a", 0), ("b", 1)]))
        == hash(ReadonlyDict([("a", 0)], b=1))
    )
    assert isinstance(ret, int)


def test_getitem() -> None:
    ret = ReadonlyDict(a=(a := 0), b=(b := 1))
    assert ret["a"] is a
    assert ret["b"] is b


def test_init() -> None:
    assert (
        (ret := ReadonlyDict(a=0, b=1))
        == ReadonlyDict({"a": 0}, b=1)
        == ReadonlyDict({"a": 0, "b": 1})
        == ReadonlyDict([("a", 0), ("b", 1)])
        == ReadonlyDict([("a", 0)], b=1)
    )
    assert isinstance(ret, ReadonlyDict)


def test_iter() -> None:
    assert list(iter(ReadonlyDict(a=0, b=1))) == ["a", "b"]


def test_len() -> None:
    ret = len(ReadonlyDict(a=0, b=1))
    assert ret == 2
    assert isinstance(ret, int)


def test_or() -> None:
    ret_0 = ReadonlyDict(a=0) | {"b": 1}
    assert ret_0 == ReadonlyDict(a=0, b=1)
    assert isinstance(ret_0, ReadonlyDict)

    ret_1 = {"a": 0} | ReadonlyDict(b=1)
    assert ret_1 == {"a": 0, "b": 1}
    assert isinstance(ret_1, dict)


def test_repr() -> None:
    ret = repr(ReadonlyDict(a=0, b=1))
    assert ret == "ReadonlyDict({'a': 0, 'b': 1})"
    assert isinstance(ret, str)


def test_reversed() -> None:
    assert list(reversed(ReadonlyDict(a=0, b=1))) == ["b", "a"]
