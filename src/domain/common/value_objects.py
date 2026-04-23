from abc import ABC, abstractmethod
from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ValueObject(ABC):

    @abstractmethod
    def _components(self) -> Iterable[object]:
        raise NotImplementedError

    def _validate(self) -> None:
        pass

    def __post_init__(self) -> None:
        self._validate()

    def __eq__(self, other: object) -> bool:
        if type(self) is not type(other):
            return NotImplemented
        return self._components() == other._components()  # noqa

    def __hash__(self) -> int:
        return hash(self._components())
