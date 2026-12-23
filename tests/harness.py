import sys
import types
from dataclasses import dataclass
from typing import Any, Callable


class MockAddress:
    def __init__(self, val: str = "0x1111111111111111111111111111111111111111"):
        self.val = str(val).lower()

    @property
    def as_hex(self) -> str:
        return self.val

    def __str__(self) -> str:
        return self.val

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, MockAddress):
            return self.val == other.val
        if isinstance(other, str):
            return self.val == other.lower()
        return False

    def __hash__(self) -> int:
        return hash(self.val)


class MockTreeMap(dict):
    def get(self, k: Any, default: Any = None) -> Any:
        return super().get(k, default)


class MockDynArray(list):
    pass


class MockU16(int):
    pass


class MockU256(int):
    pass


class MockEvent:
    def __init__(self, *args, **kwargs):
        pass

    def emit(self):
        MockGL.emitted_events.append(self)


class MockMessage:
    def __init__(self):
        self.sender_address = MockAddress("0xaaaa111122223333444455556666777788889999")
        self.sender = self.sender_address
        self.value = 0


class MockPublic:
    @property
    def view(self) -> Callable:
        return lambda fn: fn

    @property
    def write(self) -> Callable:
        return lambda fn: fn


@dataclass
class MockWebResponse:
    status: int
    body: bytes


class MockWeb:
    def __init__(self):
        self.routes: dict[str, Any] = {}

    def get(self, url: str) -> MockWebResponse:
        if url not in self.routes:
            raise AssertionError(f"Unexpected web.get URL: {url}")
        entry = self.routes[url]
        if isinstance(entry, Exception):
            raise entry
        return entry


class MockNondet:
    def __init__(self):
        self.mock_response: Any = None
        self.web = MockWeb()

    def exec_prompt(self, prompt: str, response_format: str | None = None) -> Any:
        if callable(self.mock_response):
            return self.mock_response(prompt)
        if self.mock_response is not None:
            return self.mock_response
        return '{"mappings": []}'


class MockEqPrinciple:
    def strict_eq(self, fn: Callable) -> Any:
        return fn()

    def prompt_comparative(self, fn: Callable, principle: str) -> Any:
        return fn()


class MockBaseContract:
    def __new__(cls, *args, **kwargs):
        instance = super().__new__(cls)
        for attr, attr_type in getattr(cls, "__annotations__", {}).items():
            if "TreeMap" in str(attr_type):
                setattr(instance, attr, MockTreeMap())
            elif "DynArray" in str(attr_type):
                setattr(instance, attr, MockDynArray())
        return instance


class MockGL:
    Contract = MockBaseContract
    Event = MockEvent
    UserError = Exception
    vm = types.SimpleNamespace(UserError=Exception)
    message = MockMessage()
    public = MockPublic()
    nondet = MockNondet()
    eq_principle = MockEqPrinciple()
    emitted_events: list[Any] = []


def install_harness():
    mock_mod = types.ModuleType("genlayer")
    mock_mod.gl = MockGL
    mock_mod.Address = MockAddress
    mock_mod.u16 = MockU16
    mock_mod.u256 = MockU256
    mock_mod.TreeMap = MockTreeMap
    mock_mod.DynArray = MockDynArray
    mock_mod.Contract = MockBaseContract
    mock_mod.UserError = Exception
    mock_mod.allow_storage = lambda cls: cls
    sys.modules["genlayer"] = mock_mod
    return MockGL


gl_mock = install_harness()
