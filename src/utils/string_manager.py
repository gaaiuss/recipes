from typing import Any


def is_positive_number(value: Any) -> bool:  # noqa: ANN401
    try:
        number_string = float(value)
    except ValueError:
        return False

    return number_string > 0


if __name__ == "__main__":
    is_positive_number("Caio")
