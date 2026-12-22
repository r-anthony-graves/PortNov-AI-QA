from pathlib import Path
from typing import Any, Callable, Generator

import pytest
from image_ai_client import ImageAiClient
from playwright.sync_api import APIResponse, Playwright

from ai_qa.config import config

pytestmark = pytest.mark.image_ai

ROOT = Path(__file__).parents[3]
ENDPOINTS = [
    "detect-labels",
    "analyze-faces",
    "compare-faces",
    "convert-text-to-speech",
    "convert-speech-to-text",
]


@pytest.fixture(scope="session")
def data(load_test_data: Callable[[str], dict[str, Any]]) -> dict[str, Any]:
    return load_test_data("image_ai")


@pytest.fixture()
def client_with_key(playwright: Playwright) -> Generator[Callable[[str | None], ImageAiClient], None, None]:
    contexts = []

    def _create(api_key: str | None) -> ImageAiClient:
        headers = {"X-API-Key": api_key} if api_key else {}
        context = playwright.request.new_context(
            base_url=config.image_ai.base_url, extra_http_headers=headers
        )
        contexts.append(context)
        return ImageAiClient(context)

    yield _create
    for context in contexts:
        context.dispose()


@pytest.fixture()
def client(client_with_key: Callable[[str | None], ImageAiClient]) -> ImageAiClient:
    if not config.image_ai.api_key:
        pytest.skip("IMAGE_AI_API_KEY is not set in .env")
    return client_with_key(config.image_ai.api_key)


@pytest.fixture()
def face_photo(data: dict[str, Any]) -> Callable[[str], Path]:
    def _find(name: str) -> Path:
        photo = ROOT / data["faces"]["folder"] / data["faces"][name]
        if not photo.exists():
            pytest.skip(f"Add a face photo at {photo.relative_to(ROOT)}")
        return photo

    return _find


def _call(client: ImageAiClient, endpoint: str, photo: Path) -> APIResponse:
    calls: dict[str, Callable[[], APIResponse]] = {
        "detect-labels": lambda: client.detect_labels(photo, max_labels=5, min_confidence=70),
        "analyze-faces": lambda: client.analyze_faces(photo),
        "compare-faces": lambda: client.compare_faces(photo, photo, min_similarity=90),
        "convert-text-to-speech": lambda: client.text_to_speech("Hello", voice="Joanna"),
        "convert-speech-to-text": lambda: client.speech_to_text(b"not real audio"),
    }
    return calls[endpoint]()


@pytest.mark.parametrize("endpoint", ENDPOINTS)
def test_request_without_key_is_rejected(
    client_with_key: Callable[[str | None], ImageAiClient], data: dict[str, Any], endpoint: str
) -> None:
    response = _call(client_with_key(None), endpoint, ROOT / data["photo_without_faces"])

    assert response.status == 401
    assert data["missing_key_message"] in response.text()


@pytest.mark.parametrize("endpoint", ENDPOINTS)
def test_request_with_invalid_key_is_rejected(
    client_with_key: Callable[[str | None], ImageAiClient], data: dict[str, Any], endpoint: str
) -> None:
    response = _call(client_with_key(data["invalid_key"]), endpoint, ROOT / data["photo_without_faces"])

    assert response.status == 401
    assert data["invalid_key_message"] in response.text()


def test_detect_labels_recognizes_license_plate(client: ImageAiClient, data: dict[str, Any]) -> None:
    expected = data["labels"]

    response = client.detect_labels(
        ROOT / expected["photo"],
        max_labels=expected["max_labels"],
        min_confidence=expected["min_confidence"],
    )

    assert response.status == 200, response.text()
    labels = response.json()
    assert expected["expected_label"] in [label["name"] for label in labels]
    assert len(labels) <= expected["max_labels"]
    assert all(label["confidence"] >= expected["min_confidence"] for label in labels)


def test_analyze_faces_finds_no_face_on_license_plate(client: ImageAiClient, data: dict[str, Any]) -> None:
    response = client.analyze_faces(ROOT / data["photo_without_faces"])

    assert response.status == 200, response.text()
    assert response.json() == []


def test_analyze_faces_finds_one_face(client: ImageAiClient, face_photo: Callable[[str], Path]) -> None:
    response = client.analyze_faces(face_photo("person"))

    assert response.status == 200, response.text()
    assert len(response.json()) == 1


def test_compare_faces_matches_same_person(
    client: ImageAiClient, face_photo: Callable[[str], Path], data: dict[str, Any]
) -> None:
    min_similarity = data["faces"]["min_similarity"]
    photo = face_photo("person")

    response = client.compare_faces(photo, photo, min_similarity=min_similarity)

    assert response.status == 200, response.text()
    matches = response.json()
    assert len(matches) == 1
    assert matches[0]["similarity"] >= min_similarity


def test_compare_faces_does_not_match_different_people(
    client: ImageAiClient, face_photo: Callable[[str], Path], data: dict[str, Any]
) -> None:
    response = client.compare_faces(
        face_photo("person"), face_photo("other_person"), min_similarity=data["faces"]["min_similarity"]
    )

    assert response.status == 200, response.text()
    assert response.json() == []


def test_text_to_speech_returns_audio(client: ImageAiClient, data: dict[str, Any]) -> None:
    response = client.text_to_speech(data["speech"]["text"], voice=data["speech"]["voice"])

    assert response.status == 200, response.text()
    assert response.headers["content-type"].startswith("audio/")
    assert len(response.body()) > 0


def test_speech_to_text_reads_back_spoken_sentence(client: ImageAiClient, data: dict[str, Any]) -> None:
    speech = client.text_to_speech(data["speech"]["text"], voice=data["speech"]["voice"])
    assert speech.status == 200, speech.text()

    response = client.speech_to_text(speech.body())

    assert response.status == 200, response.text()
    transcript = response.text().lower()
    missing = [word for word in data["speech"]["expected_words"] if word not in transcript]
    assert not missing, f"Missing words {missing} in: {transcript}"
