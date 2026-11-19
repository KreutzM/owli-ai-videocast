import pytest
from owli_pipeline.alignment import group_captions, words_from_segments


@pytest.mark.parametrize(
    "text", ["Größe zählt.", "Light scatters.", "¡Más luz!", "L’énergie augmente."]
)
def test_corrected_text_survives_sentence_splitting(text):
    first, second = text.split()
    aligned = [
        {"words": [{"word": first, "start": 0.02, "end": 0.2}]},
        {"words": [{"word": second, "start": 0.25, "end": 0.5}]},
    ]
    words = words_from_segments([{"text": text}], aligned, 500)
    assert group_captions(words) == [{"startMs": 20, "endMs": 500, "text": text}]


@pytest.mark.parametrize(
    "entry",
    [
        {"word": "Test"},
        {"word": "Test", "start": -0.1, "end": 0.2},
        {"word": "Test", "start": 0.1, "end": 0.1},
        {"word": "Test", "start": 0, "end": 2},
        {"word": "Lost", "start": 0, "end": 0.1},
    ],
)
def test_unusable_alignment_is_rejected(entry):
    with pytest.raises(ValueError):
        words_from_segments([{"text": "Test"}], [{"words": [entry]}], 300)


def test_pause_splits_captions():
    words = [{"text": "A", "startMs": 0, "endMs": 100}, {"text": "B", "startMs": 800, "endMs": 900}]
    assert group_captions(words) == words
