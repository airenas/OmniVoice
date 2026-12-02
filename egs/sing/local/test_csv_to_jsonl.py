import pytest

from egs.sing.local.csv_to_jsonl import drop_sil


@pytest.mark.parametrize(
    "input, expected",
    [
        ("sil sp a b c sil", "a b c"),
        ("sil a sp b sp c", "a b c"),
        ("a b c", "a b c"),
        ("sil sp", ""),
        ("sil mama, sp olia, sil", "mama, olia,"),
    ],
)

def test_drop_sil(input, expected):
    assert drop_sil(input) == expected
