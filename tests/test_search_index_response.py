import pytest
from models.services.search_index_response import SearchAnswer, SearchCaption, Value, SearchIndexResponse


def test_search_answer_from_dict():
    data = {
        "key": "test_key",
        "text": "test_text",
        "highlights": "test_highlights",
        "score": 1.0
    }
    result = SearchAnswer.from_dict(data)
    assert result.key == "test_key"
    assert result.text == "test_text"
    assert result.highlights == "test_highlights"
    assert result.score == 1.0


def test_search_caption_from_dict():
    data = {
        "text": "test_text",
        "highlights": "test_highlights"
    }
    result = SearchCaption.from_dict(data)
    assert result.text == "test_text"
    assert result.highlights == "test_highlights"


def test_value_from_dict():
    data = {
        "@search.score": 1.0,
        "@search.rerankerScore": 2.0,
        "@search.captions": [
            {"text": "caption_text", "highlights": "caption_highlights"}
        ],
        "chunk_id": "chunk_id",
        "chunk_text": "chunk_text",
        "filename": "filename",
        "tags": ["tag1", "tag2"]
    }
    result = Value.from_dict(data)
    assert result.search_score == 1.0
    assert result.search_rerankerScore == 2.0
    assert len(result.search_captions) == 1
    assert result.search_captions[0].text == "caption_text"
    assert result.search_captions[0].highlights == "caption_highlights"
    assert result.chunk_id == "chunk_id"
    assert result.chunk_text == "chunk_text"
    assert result.filename == "filename"
    assert result.tags == ["tag1", "tag2"]


def test_search_index_response_from_dict():
    data = {
        "@odata.context": "context",
        "@odata.count": 10,
        "@search.answers": [
            {"key": "answer_key", "text": "answer_text",
                "highlights": "answer_highlights", "score": 1.0}
        ],
        "value": [
            {
                "@search.score": 1.0,
                "@search.rerankerScore": 2.0,
                "@search.captions": [
                    {"text": "caption_text", "highlights": "caption_highlights"}
                ],
                "chunk_id": "chunk_id",
                "chunk_text": "chunk_text",
                "filename": "filename",
                "tags": ["tag1", "tag2"]
            }
        ]
    }
    result = SearchIndexResponse.from_dict(data)
    assert result.data_context == "context"
    assert result.data_count == 10
    assert len(result.search_answers) == 1
    assert result.search_answers[0].key == "answer_key"
    assert result.search_answers[0].text == "answer_text"
    assert result.search_answers[0].highlights == "answer_highlights"
    assert result.search_answers[0].score == 1.0
    assert len(result.value) == 1
    assert result.value[0].search_score == 1.0
    assert result.value[0].search_rerankerScore == 2.0
    assert len(result.value[0].search_captions) == 1
    assert result.value[0].search_captions[0].text == "caption_text"
    assert result.value[0].search_captions[0].highlights == "caption_highlights"
    assert result.value[0].chunk_id == "chunk_id"
    assert result.value[0].chunk_text == "chunk_text"
    assert result.value[0].filename == "filename"
    assert result.value[0].tags == ["tag1", "tag2"]
