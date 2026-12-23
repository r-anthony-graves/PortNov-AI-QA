# License plate API tests (Playwright)

Sends each photo to `POST /api/Image/detect-text` and checks the plate number and its confidence.
The photo is converted to base64 before it is sent. The number read and the expected number are
also converted to base64 before they are compared.

## Setup
```powershell
npm install
```

## Environment variables
Set them in `.env` (start from `.env.example`). A variable already set in the shell wins over `.env`.

| Variable | Meaning | Default |
|---|---|---|
| `PLATE_API_KEY` | API key, sent as `X-API-Key` | none, required |
| `PLATE_BASE_URL` | service address | `https://image-ai.portnov.com` |
| `PLATE_MIN_CONFIDENCE` | lowest passing confidence | `90` |
| `PLATE_PHOTO_DIR` | folder with the photos | `../data` |

Each run also writes `PLATES` to `plates.env`: the number read from every photo, as JSON.
It holds only the photos that run actually read, and is loaded again at the start of the next run.

## Run
```powershell
npm test
```
```powershell
npm run report
```

`set-key-and-run.ps1` asks for the key, saves it to `.env` and runs the tests.

Clear the key from `.env`, and leave out `test-results/` and `playwright-report/`, before sharing the folder.

## Test data
Add photos in `plates.json`. The original `california.jpg` and `pennsylvania.png` are not
checked, because the API does not read them correctly. Only copies with a blank border are checked,
so a passing run does not mean that the originals are read correctly.
The test makes them from the original photo while it runs (`borderOf` in `plates.json`,
`lib/addBorder.js`), so no bordered image files are needed.
