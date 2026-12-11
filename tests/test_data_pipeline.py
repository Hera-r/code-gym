import pytest

from datapipeline.data_pipeline import CSVPlugin, ExportPlugin, JSONPlugin
from dataprocessor.data_processor import (
    LogProcessor,
    NumericProcessor,
    TextProcessor,
)
from datastream.data_stream import DataStream


class RecordingPlugin:
    """Duck-typed plugin: no inheritance, only the process_output method."""

    def __init__(self) -> None:
        self.calls: list[list[tuple[int, str]]] = []

    def process_output(self, data: list[tuple[int, str]]) -> None:
        self.calls.append(data)


def make_stream() -> tuple[DataStream, NumericProcessor, TextProcessor, LogProcessor]:
    stream = DataStream()
    numeric, text, log = NumericProcessor(), TextProcessor(), LogProcessor()
    for proc in (numeric, text, log):
        stream.register_processor(proc)
    return stream, numeric, text, log


def test_plugins_are_export_compatible() -> None:
    plugins: list[ExportPlugin] = [CSVPlugin(), JSONPlugin(), RecordingPlugin()]
    assert all(callable(p.process_output) for p in plugins)


def test_csv_plugin_output(capsys: pytest.CaptureFixture[str]) -> None:
    CSVPlugin().process_output([(0, "3.14"), (1, "-1"), (2, "2.71")])
    assert capsys.readouterr().out == "CSV Output:\n3.14,-1,2.71\n"


def test_csv_plugin_escapes_special_chars(capsys: pytest.CaptureFixture[str]) -> None:
    values = ["a,b", 'say "hi"', "multi\nline", "plain"]
    CSVPlugin().process_output(list(enumerate(values)))
    assert capsys.readouterr().out == (
        'CSV Output:\n"a,b","say ""hi""","multi\nline",plain\n'
    )


def test_json_plugin_output(capsys: pytest.CaptureFixture[str]) -> None:
    JSONPlugin().process_output([(2, "ERROR: 500 server crash"), (3, "ok")])
    assert capsys.readouterr().out == (
        'JSON Output:\n{"item_2": "ERROR: 500 server crash", "item_3": "ok"}\n'
    )


def test_json_plugin_escapes_special_chars(
    capsys: pytest.CaptureFixture[str],
) -> None:
    values = ['quote " here', "back\\slash", "new\nline\ttab", "ctrl\x01"]
    JSONPlugin().process_output(list(enumerate(values)))
    assert capsys.readouterr().out == (
        "JSON Output:\n"
        '{"item_0": "quote \\" here", '
        '"item_1": "back\\\\slash", '
        '"item_2": "new\\nline\\ttab", '
        '"item_3": "ctrl\\u0001"}\n'
    )


def test_output_pipeline_consumes_nb_per_processor() -> None:
    stream, numeric, text, log = make_stream()
    stream.process_stream([[1, 2, 3, 4], ["a", "b"], {"level": "INFO", "msg": "ok"}])
    plugin = RecordingPlugin()

    stream.output_pipeline(3, plugin)

    assert plugin.calls == [
        [(0, "1"), (1, "2"), (2, "3")],
        [(0, "a"), (1, "b")],
        [(0, "INFO: ok")],
    ]
    assert numeric.data == [(3, "4")]
    assert text.data == [] and log.data == []
    assert (numeric.counter, text.counter, log.counter) == (4, 2, 1)


def test_output_pipeline_skips_empty_processors() -> None:
    stream, *_ = make_stream()
    stream.process_stream([42])
    plugin = RecordingPlugin()

    stream.output_pipeline(5, plugin)
    assert plugin.calls == [[(0, "42")]]

    stream.output_pipeline(5, plugin)
    assert plugin.calls == [[(0, "42")]]


def test_output_pipeline_zero_or_no_processor() -> None:
    plugin = RecordingPlugin()
    DataStream().output_pipeline(3, plugin)
    stream, numeric, *_ = make_stream()
    stream.process_stream([1])
    stream.output_pipeline(0, plugin)
    assert plugin.calls == []
    assert numeric.data == [(0, "1")]


EXPECTED_SUBJECT_OUTPUT = """\
== DataStream statistics ==
No processor found, no data
== DataStream statistics ==
Numeric Processor: total 4 items processed, remaining 4 on processor
Text Processor: total 3 items processed, remaining 3 on processor
Log Processor: total 2 items processed, remaining 2 on processor
CSV Output:
3.14,-1,2.71
CSV Output:
Hello world,Hi,five
CSV Output:
WARNING: Telnet access! Use ssh instead,INFO: User wil is connected
== DataStream statistics ==
Numeric Processor: total 4 items processed, remaining 1 on processor
Text Processor: total 3 items processed, remaining 0 on processor
Log Processor: total 2 items processed, remaining 0 on processor
== DataStream statistics ==
Numeric Processor: total 11 items processed, remaining 8 on processor
Text Processor: total 7 items processed, remaining 4 on processor
Log Processor: total 4 items processed, remaining 2 on processor
JSON Output:
{"item_3": "42", "item_4": "21", "item_5": "32", "item_6": "42", "item_7": "64"}
JSON Output:
{"item_3": "I love AI", "item_4": "LLMs are wonderful", "item_5": "Stay healthy", \
"item_6": "World hello"}
JSON Output:
{"item_2": "ERROR: 500 server crash", \
"item_3": "NOTICE: Certificate expires in 10 days"}
== DataStream statistics ==
Numeric Processor: total 11 items processed, remaining 3 on processor
Text Processor: total 7 items processed, remaining 0 on processor
Log Processor: total 4 items processed, remaining 0 on processor
"""


def test_subject_scenario(capsys: pytest.CaptureFixture[str]) -> None:
    stream = DataStream()
    stream.print_processors_stats()

    stream.register_processor(NumericProcessor())
    stream.register_processor(TextProcessor())
    stream.register_processor(LogProcessor())

    stream.process_stream(
        [
            "Hello world",
            [3.14, -1, 2.71],
            [
                {
                    "log_level": "WARNING",
                    "log_message": "Telnet access! Use ssh instead",
                },
                {"log_level": "INFO", "log_message": "User wil is connected"},
            ],
            42,
            ["Hi", "five"],
        ]
    )
    stream.print_processors_stats()

    stream.output_pipeline(3, CSVPlugin())
    stream.print_processors_stats()

    stream.process_stream(
        [
            21,
            ["I love AI", "LLMs are wonderful", "Stay healthy"],
            [
                {"log_level": "ERROR", "log_message": "500 server crash"},
                {
                    "log_level": "NOTICE",
                    "log_message": "Certificate expires in 10 days",
                },
            ],
            [32, 42, 64, 84, 128, 168],
            "World hello",
        ]
    )
    stream.print_processors_stats()

    stream.output_pipeline(5, JSONPlugin())
    stream.print_processors_stats()

    assert capsys.readouterr().out == EXPECTED_SUBJECT_OUTPUT
