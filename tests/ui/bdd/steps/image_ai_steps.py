"""Reusable steps for the image and speech AI API: photos, license plates and audio."""

from __future__ import annotations

import base64
from pathlib import Path
from typing import Any, Callable, Generator

import pytest
from playwright.sync_api import Playwright
from pytest_bdd import given, parsers, then, when

from bdd.steps.api_steps import ApiSession

ROOT = Path(__file__).parents[4]
PHOTO_FOLDERS = [ROOT / "tests/api/license-plate/data", ROOT / "tests/data/image_ai_faces"]
DETECT_TEXT = "/api/Image/detect-text"
# Words much smaller than the tallest one are emblems or slogans, not plate characters.
MIN_WORD_HEIGHT = 0.75

DRAW_PHOTO = """
async ({photo, width, height, rotate, scale, filter, cover, type}) => {
  const canvas = document.createElement('canvas');
  const draw = canvas.getContext('2d');
  const image = new Image();
  if (photo) { image.src = 'data:image/png;base64,' + photo; await image.decode(); }
  const w = (width || image.width) * scale, h = (height || image.height) * scale;
  const angle = rotate * Math.PI / 180;
  const sin = Math.abs(Math.sin(angle)), cos = Math.abs(Math.cos(angle));
  canvas.width = Math.round(w * cos + h * sin);
  canvas.height = Math.round(w * sin + h * cos);
  draw.fillStyle = 'white';
  draw.fillRect(0, 0, canvas.width, canvas.height);
  if (photo) {
    draw.translate(canvas.width / 2, canvas.height / 2);
    draw.rotate(angle);
    draw.filter = filter;
    draw.drawImage(image, -w / 2, -h / 2, w, h);
    draw.filter = 'none';
    draw.fillStyle = 'black';
    draw.fillRect(-w / 2, -h / 2, w * cover, h);
  }
  return canvas.toDataURL(type, 0.9).split(',')[1];
}
"""
PHOTO_CHANGES: dict[str, dict[str, Any]] = {
    "rotated 10 degrees": {"rotate": 10},
    "rotated 90 degrees": {"rotate": 90},
    "scaled to 50 percent": {"scale": 0.5},
    "scaled to 25 percent": {"scale": 0.25},
    "blurred": {"filter": "blur(2px)"},
    "darkened": {"filter": "brightness(0.4)"},
    "with the left third covered": {"cover": 1 / 3},
    "saved as JPEG": {"type": "image/jpeg"},
}


def _find_photo(name: str) -> Path:
    for folder in PHOTO_FOLDERS:
        if (folder / name).exists():
            return folder / name
    pytest.skip(f"Add the photo {name} to {PHOTO_FOLDERS[-1].relative_to(ROOT)}")


def _encode(photo: bytes) -> str:
    return base64.b64encode(photo).decode("ascii")


@pytest.fixture(scope="session")
def draw_photo(playwright: Playwright) -> Generator[Callable[..., bytes], None, None]:
    """Draw changed copies of a photo in a hidden browser, so no image library is needed."""
    browser = playwright.chromium.launch(headless=True)
    page = browser.new_page()

    def _draw(photo: Path | None = None, **changes: Any) -> bytes:
        options = {
            "photo": _encode(photo.read_bytes()) if photo else None,
            "width": 0,
            "height": 0,
            "rotate": 0,
            "scale": 1,
            "filter": "none",
            "cover": 0,
            "type": "image/png",
            **changes,
        }
        return base64.b64decode(page.evaluate(DRAW_PHOTO, options))

    yield _draw
    browser.close()


@pytest.fixture()
def photos(api_session: ApiSession) -> dict[str, bytes]:
    """Photos made by the scenario. {{photo:name}} finds these first, then the saved files."""
    made: dict[str, bytes] = {}

    def _photo(name: str) -> str:
        return _encode(made[name] if name in made else _find_photo(name).read_bytes())

    def _half_photo(name: str) -> str:
        text = _photo(name)
        return text[: len(text) // 8 * 4]

    api_session.resolvers.update({"photo": _photo, "half photo": _half_photo})
    return made


# Prepare photos


@given(parsers.parse('I have the photo "{name}"'))
def have_photo(photos: dict[str, bytes], name: str):
    _find_photo(name)


@given(parsers.parse('I have a copy of "{name}" {change}, called "{copy}"'))
def have_changed_photo(
    photos: dict[str, bytes], draw_photo: Callable[..., bytes], name: str, change: str, copy: str
):
    photos[copy] = draw_photo(_find_photo(name), **PHOTO_CHANGES[change])


@given(parsers.parse('I have a blank photo of {width:d} by {height:d} pixels, called "{name}"'))
def have_blank_photo(
    photos: dict[str, bytes], draw_photo: Callable[..., bytes], width: int, height: int, name: str
):
    photos[name] = draw_photo(width=width, height=height)


@given(parsers.parse('I have a {megabytes:g} MB JPEG copy of "{name}", called "{copy}"'))
def have_large_photo(
    photos: dict[str, bytes],
    draw_photo: Callable[..., bytes],
    megabytes: float,
    name: str,
    copy: str,
):
    jpeg = draw_photo(_find_photo(name), type="image/jpeg")
    # Bytes after the end of a JPEG are ignored by readers, so only the file size changes.
    photos[copy] = jpeg.ljust(int(megabytes * 1024 * 1024), b"\0")


# Read license plates


@when(parsers.parse('I ask the API to read the text on "{name}"'))
def read_text_on_photo(api_session: ApiSession, photos: dict[str, bytes], name: str):
    query = "{{query}}" if "query" in api_session.saved else ""
    api_session.send(
        "POST", DETECT_TEXT + query, body='{"base64Image": "{{photo:%s}}"}' % name
    )


def _height(detection: dict[str, Any]) -> float:
    return detection["geometry"]["boundingBox"]["height"]


def _of_type(detections: list[dict[str, Any]], kind: str) -> list[dict[str, Any]]:
    return [item for item in detections if item["type"]["value"] == kind]


def _clean(text: str) -> str:
    """Ignore only spaces, dashes and dots: I/1 and O/0 must still match."""
    return "".join(letter for letter in text.upper() if letter not in " -.·•")


def _plate_line(detections: list[dict[str, Any]]) -> dict[str, Any] | None:
    return max(_of_type(detections, "LINE"), key=_height, default=None)


def _read_plate(detections: list[dict[str, Any]]) -> tuple[str, float]:
    """Return the plate number and its lowest confidence, without knowing the right answer."""
    line = _plate_line(detections)
    if line is None:
        return "", 0.0
    words = [word for word in _of_type(detections, "WORD") if word["parentId"] == line["id"]]
    tallest = max(map(_height, words), default=0.0)
    words = [word for word in words if _height(word) >= MIN_WORD_HEIGHT * tallest]
    number = _clean("".join(word["detectedText"] for word in words))
    return number, min((word["confidence"] for word in words), default=0.0)


def _plates(api_session: ApiSession) -> list[tuple[str, float]]:
    return [_read_plate(response.json()) for response in api_session.responses]


@then(parsers.parse('the plate number is "{expected}"'))
def plate_number_is(api_session: ApiSession, expected: str):
    number, confidence = _plates(api_session)[-1]
    assert number == expected, f"Read {number or 'nothing'} with confidence {confidence:.2f}"


@then(parsers.parse('the plate number is not "{expected}"'))
def plate_number_is_not(api_session: ApiSession, expected: str):
    assert _plates(api_session)[-1][0] != expected


@then("no plate number is read")
def no_plate_number(api_session: ApiSession):
    assert _plates(api_session)[-1][0] == ""


@then(parsers.parse('every plate number is "{expected}"'))
def every_plate_number_is(api_session: ApiSession, expected: str):
    assert {number for number, _ in _plates(api_session)} == {expected}


@then(parsers.parse('character {position:d} of the plate is "{expected}"'))
def plate_character_is(api_session: ApiSession, position: int, expected: str):
    assert _plates(api_session)[-1][0][position - 1] == expected


@then(parsers.parse("the plate confidence is at least {minimum:g}"))
def plate_confidence_is_at_least(api_session: ApiSession, minimum: float):
    number, confidence = _plates(api_session)[-1]
    assert confidence >= minimum, f"{number}: {confidence:.2f}"


@then(parsers.parse("every plate confidence is at least {minimum:g}"))
def every_plate_confidence_is_at_least(api_session: ApiSession, minimum: float):
    assert min(confidence for _, confidence in _plates(api_session)) >= minimum


@then(parsers.parse("the plate confidences differ by at most {limit:g}"))
def plate_confidences_are_close(api_session: ApiSession, limit: float):
    values = [confidence for _, confidence in _plates(api_session)]
    assert max(values) - min(values) <= limit, values


@then("the last plate confidence is higher than the first")
def last_confidence_is_higher(api_session: ApiSession):
    plates = _plates(api_session)
    assert plates[-1][1] > plates[0][1], plates


@then(parsers.re(r"a minimum (?P<offset>[-+]?[\d.]+) from the plate confidence (?P<result>passes|fails)$"))
def confidence_boundary(api_session: ApiSession, offset: str, result: str):
    confidence = round(_plates(api_session)[-1][1], 2)
    minimum = round(confidence + float(offset), 2)
    assert (confidence >= minimum) == (result == "passes"), f"{confidence} against {minimum}"


@then(parsers.parse('the whole plate line is "{expected}"'))
def whole_plate_line_is(api_session: ApiSession, expected: str):
    line = _plate_line(api_session.last.json())
    assert line and line["detectedText"] == expected, f"Line is {line and line['detectedText']!r}"


@then(parsers.parse('the plate "{plate}" is on one line only'))
def plate_is_on_one_line(api_session: ApiSession, plate: str):
    lines = [_clean(line["detectedText"]) for line in _of_type(api_session.last.json(), "LINE")]
    # A line made only of plate characters, such as RI205, is a repeated part of the plate.
    parts = [line for line in lines if len(line) > 1 and (line in plate or plate in line)]
    assert len(parts) == 1, f"Plate text is on these lines: {parts}"


@then("every text detection has the documented structure")
def detections_have_structure(api_session: ApiSession):
    detections = api_session.last.json()
    line_ids = {line["id"] for line in _of_type(detections, "LINE")}
    assert detections
    for item in detections:
        assert isinstance(item["detectedText"], str)
        assert isinstance(item["id"], int)
        assert item["type"]["value"] in {"LINE", "WORD"}
        assert 0 <= item["confidence"] <= 100
        box = item["geometry"]["boundingBox"]
        assert all(0 <= box[side] <= 1 for side in ("width", "height", "left", "top")), box
        if item["type"]["value"] == "WORD":
            assert item["parentId"] in line_ids


# Speech


@when("I send the returned audio to be turned into text")
def send_returned_audio(api_session: ApiSession):
    _send_audio(api_session, api_session.last.body())


@when(parsers.parse('I send a sound file that only contains the text "{text}"'))
def send_fake_audio(api_session: ApiSession, text: str):
    _send_audio(api_session, text.encode())


@when("I send the speech form without a sound file")
def send_no_audio(api_session: ApiSession):
    api_session.send("POST", "/api/Speech/convert-speech-to-text", multipart={"other": "1"})


def _send_audio(api_session: ApiSession, audio: bytes) -> None:
    file = {"name": "speech.mp3", "mimeType": "audio/mpeg", "buffer": audio}
    api_session.send("POST", "/api/Speech/convert-speech-to-text", multipart={"audioFile": file})


@then("the response contains audio")
def response_contains_audio(api_session: ApiSession):
    assert api_session.last.headers["content-type"].startswith("audio/")
    assert api_session.last.body()
