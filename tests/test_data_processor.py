from typing import Any

import pytest

from dataprocessor.data_processor import (
    DataProcessor,
    LogProcessor,
    NumericProcessor,
    TextProcessor,
)


def test_data_processor_is_abstract() -> None:
    with pytest.raises(TypeError):
        DataProcessor()  # type: ignore[abstract]


@pytest.mark.parametrize(
    "data",
    [0, 42, -7, 2.5, -0.1, 1e10, [1, 2, 3], [1.5, 2.5], [1, 2.5, -3], []],
)
def test_numeric_validate_accepts_numbers(data: Any) -> None:
    assert NumericProcessor().validate(data) is True


@pytest.mark.parametrize(
    "data",
    ["hello", "42", None, True, False, {"a": 1}, [1, "2"], [1, True], [[1, 2]]],
)
def test_numeric_validate_rejects_non_numbers(data: Any) -> None:
    assert NumericProcessor().validate(data) is False


@pytest.mark.parametrize("data", ["hello", None, True, [1, "2"], [[1]]])
def test_numeric_ingest_raises_on_invalid_data(data: Any) -> None:
    processor = NumericProcessor()
    with pytest.raises(TypeError) as exc_info:
        processor.ingest(data)
    assert str(exc_info.value) == f"Invalid numeric data: {data!r}"
    assert processor.output() == (0, "")


def test_output_returns_oldest_first() -> None:
    processor = NumericProcessor()
    processor.ingest(2.5)
    processor.ingest(3)
    processor.ingest(7)

    assert processor.output() == (0, "2.5")
    assert processor.output() == (1, "3")
    assert processor.output() == (2, "7")


def test_ingest_list_stores_each_item_separately() -> None:
    processor = NumericProcessor()
    processor.ingest(10)
    processor.ingest([1, 2.5, -3])

    assert processor.output() == (0, "10")
    assert processor.output() == (1, "1")
    assert processor.output() == (2, "2.5")
    assert processor.output() == (3, "-3")
    assert processor.output() == (0, "")


def test_output_on_empty_processor() -> None:
    assert NumericProcessor().output() == (0, "")


def test_rank_keeps_increasing_after_output() -> None:
    processor = NumericProcessor()
    processor.ingest(10)
    assert processor.output() == (0, "10")

    processor.ingest(20)
    assert processor.output() == (1, "20")


@pytest.mark.parametrize(
    "data",
    ["hello", "", "42", "Hello World", ["a", "b"], ["hello", ""], []],
)
def test_text_validate_accepts_strings(data: Any) -> None:
    assert TextProcessor().validate(data) is True


@pytest.mark.parametrize(
    "data",
    [42, 2.5, None, True, {"a": "b"}, ["a", 1], ["a", None], [["a"]]],
)
def test_text_validate_rejects_non_strings(data: Any) -> None:
    assert TextProcessor().validate(data) is False


@pytest.mark.parametrize("data", [42, None, True, ["a", 1], [["a"]]])
def test_text_ingest_raises_on_invalid_data(data: Any) -> None:
    processor = TextProcessor()
    with pytest.raises(TypeError) as exc_info:
        processor.ingest(data)
    assert str(exc_info.value) == f"Invalid text data: {data!r}"
    assert processor.output() == (0, "")


def test_text_output_returns_oldest_first() -> None:
    processor = TextProcessor()
    processor.ingest("Hello")
    processor.ingest("World")

    assert processor.output() == (0, "Hello")
    assert processor.output() == (1, "World")
    assert processor.output() == (0, "")


def test_text_ingest_list_stores_each_item_separately() -> None:
    processor = TextProcessor()
    processor.ingest("first")
    processor.ingest(["a", "b", "c"])

    assert processor.output() == (0, "first")
    assert processor.output() == (1, "a")
    assert processor.output() == (2, "b")
    assert processor.output() == (3, "c")
    assert processor.output() == (0, "")


def test_text_rank_keeps_increasing_after_output() -> None:
    processor = TextProcessor()
    processor.ingest("one")
    assert processor.output() == (0, "one")

    processor.ingest("two")
    assert processor.output() == (1, "two")


def test_processors_are_independent() -> None:
    numeric = NumericProcessor()
    text = TextProcessor()
    numeric.ingest(1)
    text.ingest("a")

    assert numeric.output() == (0, "1")
    assert text.output() == (0, "a")


@pytest.mark.parametrize(
    "data",
    [
        {"level": "ERROR", "message": "Disk full"},
        {"user": "admin"},
        {},
        [{"level": "INFO"}, {"level": "WARNING", "message": "Low memory"}],
        [],
    ],
)
def test_log_validate_accepts_string_dicts(data: Any) -> None:
    assert LogProcessor().validate(data) is True


@pytest.mark.parametrize(
    "data",
    [
        "ERROR",
        42,
        None,
        {"level": 1},
        {1: "ERROR"},
        {"level": None},
        [{"level": "INFO"}, "ERROR"],
        [{"level": "INFO"}, {"code": 500}],
        [[{"level": "INFO"}]],
    ],
)
def test_log_validate_rejects_invalid_data(data: Any) -> None:
    assert LogProcessor().validate(data) is False


@pytest.mark.parametrize(
    "data", ["ERROR", None, {"level": 1}, [{"level": "INFO"}, "ERROR"]]
)
def test_log_ingest_raises_on_invalid_data(data: Any) -> None:
    processor = LogProcessor()
    with pytest.raises(TypeError) as exc_info:
        processor.ingest(data)
    assert str(exc_info.value) == f"Invalid log data: {data!r}"
    assert processor.output() == (0, "")


def test_log_ingest_converts_dict_to_string() -> None:
    processor = LogProcessor()
    processor.ingest({"log_level": "ERROR", "log_message": "Disk full"})

    assert processor.output() == (0, "ERROR: Disk full")
    assert processor.output() == (0, "")


def test_log_ingest_list_stores_each_dict_separately() -> None:
    processor = LogProcessor()
    processor.ingest(
        [
            {"log_level": "NOTICE", "log_message": "Connection to server"},
            {"log_level": "ERROR", "log_message": "Unauthorized access!!"},
        ]
    )

    assert processor.output() == (0, "NOTICE: Connection to server")
    assert processor.output() == (1, "ERROR: Unauthorized access!!")
    assert processor.output() == (0, "")


def test_log_rank_keeps_increasing_after_output() -> None:
    processor = LogProcessor()
    processor.ingest({"log_level": "INFO", "log_message": "Started"})
    assert processor.output() == (0, "INFO: Started")

    processor.ingest({"log_level": "ERROR", "log_message": "Crashed"})
    assert processor.output() == (1, "ERROR: Crashed")
