"""Client for the image and speech AI API."""

from __future__ import annotations

import base64
from pathlib import Path
from typing import Any

from playwright.sync_api import APIRequestContext, APIResponse
from playwright.sync_api import Error as PlaywrightError

TIMEOUT_MS = 60_000


class ImageAiClient:
    def __init__(self, request: APIRequestContext) -> None:
        self._request = request

    def detect_labels(self, photo: Path, *, max_labels: int, min_confidence: float) -> APIResponse:
        return self._post(
            "/api/Image/detect-labels",
            data={
                "base64Image": _to_base64(photo),
                "maxLabels": max_labels,
                "minConfidence": min_confidence,
            },
        )

    def analyze_faces(self, photo: Path) -> APIResponse:
        return self._post("/api/Image/analyze-faces", data={"base64Image": _to_base64(photo)})

    def compare_faces(self, source: Path, target: Path, *, min_similarity: float) -> APIResponse:
        return self._post(
            "/api/Image/compare-faces",
            data={
                "sourceBase64Image": _to_base64(source),
                "targetBase64Image": _to_base64(target),
                "similarityThreshold": min_similarity,
            },
        )

    def text_to_speech(self, text: str, *, voice: str) -> APIResponse:
        return self._post(
            "/api/Speech/convert-text-to-speech", params={"voice": voice}, data={"text": text}
        )

    def speech_to_text(self, audio: bytes) -> APIResponse:
        return self._post(
            "/api/Speech/convert-speech-to-text",
            multipart={
                "audioFile": {"name": "speech.mp3", "mimeType": "audio/mpeg", "buffer": audio}
            },
        )

    def _post(self, path: str, **options: Any) -> APIResponse:
        try:
            return self._request.post(path, timeout=TIMEOUT_MS, **options)
        except PlaywrightError as error:
            # The full error lists request headers, which would put the API key in reports.
            reason = error.message.splitlines()[0]
        raise ConnectionError(f"POST {path} failed: {reason}")


def _to_base64(photo: Path) -> str:
    return base64.b64encode(photo.read_bytes()).decode("ascii")
