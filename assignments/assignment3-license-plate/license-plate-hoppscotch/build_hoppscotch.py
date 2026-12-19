"""Builds the Hoppscotch version of the license plate tests.

Run build_collection.py in ..\\license-plate-tests first, then:
    python build_hoppscotch.py

Output (Postman v2.1 format, which Hoppscotch imports):
    license-plate.hoppscotch_collection.json   - 6 requests, one per photo
    license-plate.hoppscotch_environment.json  - apiKey, baseUrl, minConfidence and each photo's base64

Differences from the Postman version, because Hoppscotch does not support them:
    - no require('crypto-js'): base64 of the plate text is done in plain JavaScript
    - no collection variables: the base64 photos and minConfidence live in the environment
    - no pre-request scripts: each request's test script carries its own photo name and expected plate
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
SOURCE = HERE.parent / "license-plate-tests"

collection = json.loads((SOURCE / "license-plate.postman_collection.json").read_text(encoding="utf-8"))
local_env = json.loads((SOURCE / "local.postman_environment.json").read_text(encoding="utf-8-sig"))
api_key = next((v.get("value", "") for v in local_env["values"] if v["key"] == "apiKey"), "")
variables = {v["key"]: v["value"] for v in collection["variable"]}

TEST_SCRIPT = r"""
const minConfidence = Number(pm.environment.get('minConfidence') || 90);

pm.test(`${photo}: status is 200`, () => pm.response.to.have.status(200));

// Accept PascalCase or camelCase property names.
const pick = (obj, name) => {
    const key = Object.keys(obj || {}).find(k => k.toLowerCase() === name.toLowerCase());
    return key ? obj[key] : undefined;
};
let detections = [];
if (pm.response.code === 200) {
    const body = pm.response.json();
    detections = Array.isArray(body) ? body : (pick(body, 'textDetections') || []);
}
const typeOf = d => {
    const t = pick(d, 'type');
    return String(t && typeof t === 'object' ? pick(t, 'value') : t).toUpperCase();
};
// Only spaces, dashes and dots are ignored. Characters such as I/1 or O/0 must match.
const clean = s => String(s).toUpperCase().replace(/[\s\-.·•]/g, '');

const lines = detections.filter(d => typeOf(d) === 'LINE');
const words = detections.filter(d => typeOf(d) === 'WORD');
const seen = lines.map(d => `${pick(d, 'detectedText')} (${Number(pick(d, 'confidence')).toFixed(2)})`).join(' | ');

// Read the plate number without using the expected value: the plate characters are the tallest text.
// Take the tallest line, then drop any word in it that is much smaller than its tallest word.
const height = d => Number(pick(pick(pick(d, 'geometry'), 'boundingBox'), 'height')) || 0;
const plateLine = [...lines].sort((a, b) => height(b) - height(a))[0];
const inLine = plateLine ? words.filter(w => pick(w, 'parentId') === pick(plateLine, 'id')) : [];
const tallest = Math.max(0, ...inLine.map(height));
const plateWords = inLine.filter(w => height(w) >= 0.75 * tallest);
const plateNumber = clean(plateWords.map(w => pick(w, 'detectedText')).join(''));
const confidence = plateWords.length ? Math.min(...plateWords.map(w => Number(pick(w, 'confidence')))) : 0;

console.log(`${photo} | PLATE NUMBER READ: ${plateNumber || 'nothing'} | expected ${expected} | confidence ${confidence.toFixed(2)} | lines: ${seen}`);

// Save the number read and its confidence level in environment variables (photo -> value).
const readJson = name => { try { return JSON.parse(pm.environment.get(name) || '{}'); } catch (e) { return {}; } };
const plates = photoIndex === 0 ? {} : readJson('plates');
plates[photo] = plateNumber;
pm.environment.set('plates', JSON.stringify(plates));
const confidences = photoIndex === 0 ? {} : readJson('confidences');
confidences[photo] = Number(confidence.toFixed(2));
pm.environment.set('confidences', JSON.stringify(confidences));
pm.environment.set('lastConfidence', confidence.toFixed(2));

// Both numbers are converted to base64 before they are compared (plain JavaScript, no library).
const toBase64 = text => {
    const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
    let out = '';
    for (let i = 0; i < text.length; i += 3) {
        const a = text.charCodeAt(i);
        const hasB = i + 1 < text.length;
        const hasC = i + 2 < text.length;
        const b = hasB ? text.charCodeAt(i + 1) : 0;
        const c = hasC ? text.charCodeAt(i + 2) : 0;
        const n = (a << 16) | (b << 8) | c;
        out += chars[(n >> 18) & 63] + chars[(n >> 12) & 63] + (hasB ? chars[(n >> 6) & 63] : '=') + (hasC ? chars[n & 63] : '=');
    }
    return out;
};
const actualBase64 = toBase64(plateNumber);
const expectedBase64 = toBase64(expected);
console.log(`${photo} | base64 read ${actualBase64 || '(empty)'} | expected ${expectedBase64}`);

pm.test(`${photo}: read plate number ${plateNumber || 'nothing'}, expected ${expected}`, () => {
    pm.expect(actualBase64).to.equal(expectedBase64);
});

pm.test(`${photo}: confidence level ${confidence.toFixed(2)} is at least ${minConfidence}`, () => {
    pm.expect(plateNumber).to.equal(expected);
    pm.expect(confidence).to.be.at.least(minConfidence);
});
"""

items = []
env_values = [
    {"key": "apiKey", "value": api_key, "type": "secret", "enabled": True},
    {"key": "baseUrl", "value": variables["baseUrl"], "type": "default", "enabled": True},
    {"key": "minConfidence", "value": str(variables.get("minConfidence", "90")), "type": "default", "enabled": True},
    {"key": "plates", "value": "", "type": "default", "enabled": True},
    {"key": "confidences", "value": "", "type": "default", "enabled": True},
    {"key": "lastConfidence", "value": "", "type": "default", "enabled": True},
]
for index, item in enumerate(collection["item"]):
    photo, plate = item["name"].split(" - expects ")
    var = re.search(r"\{\{(\w+)\}\}", item["request"]["body"]["raw"]).group(1)
    env_values.append({"key": var, "value": variables[var], "type": "default", "enabled": True})
    head = [
        f"// Photo: {photo}. Its base64 is saved in the environment variable {var}.",
        f"const photo = {json.dumps(photo)};",
        f"const expected = {json.dumps(plate)};",
        f"const photoIndex = {index};",
    ]
    items.append(
        {
            "name": item["name"],
            "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": head + TEST_SCRIPT.strip("\n").split("\n")}}],
            "request": {
                "method": "POST",
                "header": [
                    {"key": "Content-Type", "value": "application/json"},
                    {"key": "X-API-Key", "value": "{{apiKey}}"},
                ],
                "body": {"mode": "raw", "raw": '{"base64Image": "{{' + var + '}}"}', "options": {"raw": {"language": "json"}}},
                "url": {
                    "raw": "{{baseUrl}}/api/Image/detect-text",
                    "host": ["{{baseUrl}}"],
                    "path": ["api", "Image", "detect-text"],
                },
            },
        }
    )

out_collection = {
    "info": {
        "name": "License Plate - detect-text (Hoppscotch)",
        "description": "One request per photo. Select the 'image-ai hoppscotch' environment, which holds apiKey, "
        "minConfidence and each photo's base64.",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
    },
    "item": items,
}
out_env = {"name": "image-ai hoppscotch", "values": env_values, "_postman_variable_scope": "environment"}

(HERE / "license-plate.hoppscotch_collection.json").write_text(json.dumps(out_collection, indent=2), encoding="utf-8")
(HERE / "license-plate.hoppscotch_environment.json").write_text(json.dumps(out_env, indent=2), encoding="utf-8")
print(f"Built Hoppscotch collection with {len(items)} requests; API key {'copied' if api_key else 'EMPTY'} into the environment")
