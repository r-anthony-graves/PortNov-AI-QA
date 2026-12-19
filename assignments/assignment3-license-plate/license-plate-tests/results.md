# License plate recognition test results

- **API:** `POST https://image-ai.portnov.com/api/Image/detect-text`
- **Run date:** 2026-12-07
- **How the number is read:** the test takes the tallest line of text on the photo and drops words less than 75% as tall as its tallest word. It does not use the expected value to choose.
- **Pass rule:** the number read equals the full plate value (spaces, dashes and dots ignored) with confidence of at least 90
- **Comparison:** the photo is sent as base64, and the number read and the expected number are converted to base64 before they are compared. This does not change which cases pass.
- **Number read per original photo:** Kansas (all three) `038ADQ2`, New York `234CPA`, California `RI205`, Pennsylvania `ABC`
- **Result:** 6 of 8 test cases passed; 20 of 24 assertions passed
- **Original photos only:** 4 of 6 passed. The other two cases are altered copies with a blank border.

## Results by photo

| Photo | Condition | Expected | Returned for the plate characters (confidence) | Result |
|---|---|---|---|---|
| `kansas.png` | clean | `038ADQ2` | `038ADQ2` (93.15) | Pass |
| `kansas copy.png` | light scribble | `038ADQ2` | `038ADQ2` (93.11) | Pass |
| `kansas copy 2.png` | heavy scribble | `038ADQ2` | `038ADQ2` (93.57) | Pass |
| `california.jpg` | clean | `9JRI205` | `9JR` (82.31) and `RI205` (75.18) | Fail |
| `newyork.png` | clean, CPA emblem | `234CPA` | word `234CPA` (91.33), inside line `234CPA 2` (91.96) | Pass, with defect 3 |
| `pennsylvania.png` | clean, artwork behind characters | `ABC1234` | `ABC` (79.97) | Fail |
| `california-border.png` | altered copy, blank border (canvas 3x) | `9JRI205` | `9JRI205` (100.00) | Pass |
| `pennsylvania-border.png` | altered copy, blank border (canvas 3x) | `ABC1234` | `ABC1234` (98.94) | Pass |

## Defects

### 1. Pennsylvania: digits 1234 are missing
- **Expected:** `ABC1234`
- **Actual:** only `ABC` (79.97). `1234` appears in no line or word. The response also holds low-confidence text from the artwork: `THE` (11.30) and `J` (32.90).

### 2. California: plate is split into two overlapping values
- **Expected:** `9JRI205`
- **Actual:** two lines, `9JR` (82.31) and `RI205` (75.18). Their bounding boxes overlap and `R` is reported twice. The letter `I` was read correctly, not as `1`.

### 3. New York: extra character in the plate line
- **Expected:** `234CPA`
- **Actual:** line `234CPA 2` (91.96). The words inside it are `234CPA` (91.33) and a stray `2` (92.60) located over the first digit.
- The test passes this photo because it drops the smaller stray `2`. A consumer that reads whole lines would still get it.

## Why California and Pennsylvania fail

Likely cause: both photos are cropped tightly, so the characters are very large compared with the picture. Adding a blank border, with the plate pixels unchanged, lets the service read both numbers in full.

| Change to the photo | California | Pennsylvania |
|---|---|---|
| None | `9JR` (82.3) + `RI205` (75.2) | `ABC` (80.0) |
| Border, canvas 1.5x | `9JRI205` (95.2) | `ABC A` (84.9) + `1234` (95.2) |
| Border, canvas 2x | `9JRI205` (85.4) | `ABC1234` (95.4) |
| Border, canvas 3x | `9JRI205` (100.0) | `ABC1234` (98.9) |
| Bell artwork removed | not applicable | `ABC` (77.8) + `2` (44.8) + `4` (89.1) |

- The bell is not the cause: removing it alone does not fix Pennsylvania.
- The service's internals are not visible, so the cause is inferred from these results.
- The 3x copies are included as test cases next to the originals. A passing copy does not close defect 1 or 2.
- **Border conversion:** `build_collection.py` makes both copies from the original photos on every build (needs Pillow).
- Each run saves the number read from every photo in the environment variable `plates`.

## Confidence observations
- Scribbles over the Kansas plate did not lower confidence (93.15 clean, 93.11 light, 93.57 heavy). This covers one plate design only.
- The stray `2` on the New York plate scored 92.60, so a high confidence does not by itself mean the text is correct.
- No original photo scored above 94 for its plate value, so a threshold of 95 would fail all of them. The bordered copies scored 98.94 and 100.

## How to run
```powershell
& "D:\AI -QA\assignments\assignment3-license-plate\license-plate-tests\set-key-and-run.ps1"
```
The script asks for the API key and saves it as plain text in `local.postman_environment.json`. Clear that value before sharing the folder.
