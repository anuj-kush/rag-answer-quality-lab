
from app.services.chunking import split_text_into_chunks


def test_chunking():
    text = "one two three four five six seven eight nine ten"

    chunks = split_text_into_chunks(
        text,
        chunk_size=5,
        chunk_overlap=2
    )

    assert len(chunks) == 3
    assert chunks[0]["text"] == "one two three four five"
    assert chunks[1]["text"] == "four five six seven eight"
    assert chunks[2]["text"] == "seven eight nine ten"


def test_empty_text():
    try:
        split_text_into_chunks("")
        assert False, "Expected ValueError"
    except ValueError:
        assert True
