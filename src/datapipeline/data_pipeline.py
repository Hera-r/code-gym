from typing import Protocol


class ExportPlugin(Protocol):
    def process_output(self, data: list[tuple[int, str]]) -> None: ...


def _csv_field(value: str) -> str:
    if any(char in value for char in ',"\r\n'):
        return '"' + value.replace('"', '""') + '"'
    return value


def _json_string(value: str) -> str:
    escapes = {
        '"': '\\"',
        "\\": "\\\\",
        "\b": "\\b",
        "\f": "\\f",
        "\n": "\\n",
        "\r": "\\r",
        "\t": "\\t",
    }
    result = ""
    for char in value:
        if char in escapes:
            result += escapes[char]
        elif ord(char) < 0x20:
            result += f"\\u{ord(char):04x}"
        else:
            result += char
    return f'"{result}"'


class CSVPlugin:
    def process_output(self, data: list[tuple[int, str]]) -> None:
        line = ",".join(_csv_field(value) for _, value in data)
        print(f"CSV Output:\n{line}")


class JSONPlugin:
    def process_output(self, data: list[tuple[int, str]]) -> None:
        items = [
            f"{_json_string(f'item_{index}')}: {_json_string(value)}"
            for index, value in data
        ]
        print("JSON Output:\n{" + ", ".join(items) + "}")
