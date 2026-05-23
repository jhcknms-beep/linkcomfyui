import pytest
import pandas as pd
import tempfile
import os

from src.utils.parser import parse_file, parse_text_lines


@pytest.fixture
def sample_csv():
    content = "prompt,negative\ncat,blurry\ndog,noise\n"
    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
        f.write(content)
        path = f.name
    yield path
    os.unlink(path)


@pytest.fixture
def sample_xlsx():
    df = pd.DataFrame({"prompt": ["cat", "dog"], "negative": ["blurry", "noise"]})
    with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as f:
        df.to_excel(f.name, index=False)
        path = f.name
    yield path
    os.unlink(path)


def test_parse_csv(sample_csv):
    r = parse_file(sample_csv)
    assert len(r) == 2
    assert r[0]["prompt"] == "cat"


def test_parse_xlsx(sample_xlsx):
    r = parse_file(sample_xlsx)
    assert len(r) == 2
    assert r[0]["prompt"] == "cat"


def test_parse_text_simple():
    r = parse_text_lines("a cat\n\na dog\n")
    assert len(r) == 2
    assert r[0]["prompt"] == "a cat"


def test_parse_text_negative():
    r = parse_text_lines("cat | blurry\ndog | bad quality")
    assert r[0]["negative_prompt"] == "blurry"
    assert r[1]["negative_prompt"] == "bad quality"


def test_parse_text_empty():
    assert parse_text_lines("") == []


def test_parse_file_not_found():
    with pytest.raises(FileNotFoundError):
        parse_file("/nonexistent.csv")
