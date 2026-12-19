
import pytest

from app.services.chunking import split_text_into_chunks


def test_split_text_into_chunks():
    text = "one two three four five six seven eight nine ten"

    chunks = split_text_into_chunks(
        text,
        chunk_size=4,
        chunk_overlap=1
    )

    assert len(chunks) == 3
    assert chunks[0]["text"] == "one two three four"
    assert chunks[1]["text"] == "four five six seven"
    assert chunks[2]["text"] == "seven eight nine ten"


def test_empty_text_raises_error():
    with pytest.raises(ValueError):
        split_text_into_chunks("   ")


def test_zero_chunk_size_raises_error():
    with pytest.raises(ValueError):
        split_text_into_chunks("hello world", chunk_size=0)


def test_negative_overlap_raises_error():
    with pytest.raises(ValueError):
        split_text_into_chunks(
            "hello world",
            chunk_size=5,
            chunk_overlap=-1
        )


def test_overlap_equal_to_chunk_size_raises_error():
    with pytest.raises(ValueError):
        split_text_into_chunks(
            "hello world",
            chunk_size=5,
            chunk_overlap=5
        )
