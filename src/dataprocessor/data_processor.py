from abc import ABC, abstractmethod
from typing import Any


class DataProcessor(ABC):
    def __init__(self) -> None:
        self.counter: int = 0
        self.data: list[tuple[int, str]] = []

    @abstractmethod
    def validate(self, data: Any) -> bool:
        pass

    @abstractmethod
    def ingest(self, data: Any) -> None:
        pass

    def output(self) -> tuple[int, str]:
        if self.data:
            return self.data.pop(0)
        return (0, "")


class NumericProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        items = data if isinstance(data, list) else [data]
        return all(
            isinstance(item, (int, float)) and not isinstance(item, bool)
            for item in items
        )

    def ingest(self, data: Any) -> None:
        if not self.validate(data):
            raise TypeError(f"Invalid numeric data: {data!r}")
        items = data if isinstance(data, list) else [data]
        for item in items:
            self.data.append((self.counter, str(item)))
            self.counter += 1


class TextProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        items = data if isinstance(data, list) else [data]
        return all(isinstance(item, str) for item in items)

    def ingest(self, data: Any) -> None:
        if not self.validate(data):
            raise TypeError(f"Invalid text data: {data!r}")
        items = data if isinstance(data, list) else [data]
        for item in items:
            self.data.append((self.counter, item))
            self.counter += 1


class LogProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        items = data if isinstance(data, list) else [data]
        return all(
            isinstance(item, dict)
            and all(
                isinstance(key, str) and isinstance(value, str)
                for key, value in item.items()
            )
            for item in items
        )

    def ingest(self, data: Any) -> None:
        if not self.validate(data):
            raise TypeError(f"Invalid log data: {data!r}")
        items = data if isinstance(data, list) else [data]
        for item in items:
            self.data.append((self.counter, ": ".join(item.values())))
            self.counter += 1
