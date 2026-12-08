import pytest

from dataprocessor.data_processor import (
    LogProcessor,
    NumericProcessor,
    TextProcessor,
)
from datastream.data_stream import DataStream


def make_stream() -> tuple[DataStream, NumericProcessor, TextProcessor, LogProcessor]:
    stream = DataStream()
    numeric, text, log = NumericProcessor(), TextProcessor(), LogProcessor()
    for proc in (numeric, text, log):
        stream.register_processor(proc)
    return stream, numeric, text, log


def test_register_processor() -> None:
    stream, numeric, text, log = make_stream()
    assert stream.processors == [numeric, text, log]


def test_process_stream_routes_each_element() -> None:
    stream, numeric, text, log = make_stream()
    stream.process_stream(
        [42, "hello", {"level": "INFO", "msg": "ok"}, [1, 2.5], ["a", "b"]]
    )

    assert numeric.data == [(0, "42"), (1, "1"), (2, "2.5")]
    assert text.data == [(0, "hello"), (1, "a"), (2, "b")]
    assert log.data == [(0, "INFO: ok")]


def test_process_stream_prints_error_for_unhandled(
    capsys: pytest.CaptureFixture[str],
) -> None:
    stream, numeric, text, log = make_stream()
    stream.process_stream([None, {"level": 1}, 7])

    out = capsys.readouterr().out
    assert "DataStream error - Can't process element in stream: None" in out
    assert "DataStream error - Can't process element in stream: {'level': 1}" in out
    assert numeric.data == [(0, "7")]
    assert text.data == [] and log.data == []


def test_process_stream_without_processor_prints_error(
    capsys: pytest.CaptureFixture[str],
) -> None:
    DataStream().process_stream([1])
    assert (
        "DataStream error - Can't process element in stream: 1"
        in capsys.readouterr().out
    )


def test_print_processors_stats_before_and_after_output(
    capsys: pytest.CaptureFixture[str],
) -> None:
    stream, numeric, text, _ = make_stream()
    stream.process_stream([1, 2, 3, "x"])
    stream.print_processors_stats()
    out = capsys.readouterr().out
    assert "Numeric Processor: total 3 items processed, remaining 3 on processor" in out
    assert "Text Processor: total 1 items processed, remaining 1 on processor" in out
    assert "Log Processor: total 0 items processed, remaining 0 on processor" in out

    assert numeric.output() == (0, "1")
    assert text.output() == (0, "x")
    stream.print_processors_stats()
    out = capsys.readouterr().out
    assert "Numeric Processor: total 3 items processed, remaining 2 on processor" in out
    assert "Text Processor: total 1 items processed, remaining 0 on processor" in out


def test_print_processors_stats_empty(capsys: pytest.CaptureFixture[str]) -> None:
    DataStream().print_processors_stats()
    assert "No processor found, no data" in capsys.readouterr().out
