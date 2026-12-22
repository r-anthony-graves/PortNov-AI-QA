const fs = require('fs');
const path = require('path');
const { test, expect } = require('@playwright/test');
const { readPlate } = require('../lib/readPlate');
const { addBorder } = require('../lib/addBorder');
const plates = require('../plates.json');

const apiKey = process.env.PLATE_API_KEY;
const minConfidence = Number(process.env.PLATE_MIN_CONFIDENCE || 90);
const photoDir = path.resolve(__dirname, '..', process.env.PLATE_PHOTO_DIR || '../data');

const toBase64 = (value) => Buffer.from(value).toString('base64');

test.beforeAll(() => {
  if (!apiKey) throw new Error('PLATE_API_KEY is empty. Set it in .env or in your shell.');
});

for (const { photo, borderOf, expected, condition } of plates) {
  test(`${photo} (${condition}) reads ${expected}`, async ({ request }) => {
    // Bordered cases are made from the original photo during the test.
    const image = borderOf
      ? await test.step('add border to photo', () => addBorder(path.join(photoDir, borderOf)))
      : fs.readFileSync(path.join(photoDir, photo));
    const base64Image = await test.step('convert photo to base64', () => toBase64(image));

    const response = await request.post('/api/Image/detect-text', {
      headers: { 'X-API-Key': apiKey },
      data: { base64Image },
    });
    expect(response.status(), 'HTTP status').toBe(200);

    const plate = readPlate(await response.json());
    const summary = `read ${plate.number || 'nothing'}, confidence ${plate.confidence.toFixed(2)}`;
    test.info().annotations.push({ type: 'plate', description: summary });
    // Picked up by lib/platesReporter.js, which saves the PLATES environment variable.
    test.info().annotations.push({ type: 'plate-read', description: JSON.stringify([photo, plate.number]) });
    console.log(`${photo}: ${summary} | lines: ${plate.lines}`);

    const actualBase64 = toBase64(plate.number);
    const expectedBase64 = toBase64(expected);
    console.log(`${photo}: base64 read ${actualBase64 || '(empty)'} | expected ${expectedBase64}`);

    await test.step('compare plate numbers in base64', () => {
      expect(
        actualBase64,
        `read "${plate.number}", expected "${expected}" (lines returned: ${plate.lines})`,
      ).toBe(expectedBase64);
    });
    expect(plate.confidence, 'plate confidence').toBeGreaterThanOrEqual(minConfidence);
  });
}
