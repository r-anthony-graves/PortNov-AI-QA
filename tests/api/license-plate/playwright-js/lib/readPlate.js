// Reads the plate number from a detect-text response without knowing the expected value.
// The plate characters are the tallest text: take the tallest line, then drop any word
// in it that is much smaller than its tallest word.

const height = (d) => d.geometry?.boundingBox?.height ?? 0;
const typeOf = (d) => String(d.type?.value ?? d.type).toUpperCase();

// Only spaces, dashes and dots are ignored. Characters such as I/1 or O/0 must match.
const clean = (text) => text.toUpperCase().replace(/[\s\-.·•]/g, '');

function readPlate(detections) {
  const lines = detections.filter((d) => typeOf(d) === 'LINE');
  const plateLine = [...lines].sort((a, b) => height(b) - height(a))[0];
  const words = detections.filter((d) => typeOf(d) === 'WORD' && d.parentId === plateLine?.id);
  const tallest = Math.max(0, ...words.map(height));
  const plateWords = words.filter((w) => height(w) >= 0.75 * tallest);

  return {
    number: clean(plateWords.map((w) => w.detectedText).join('')),
    confidence: plateWords.length ? Math.min(...plateWords.map((w) => w.confidence)) : 0,
    lines: lines.map((l) => `${l.detectedText} (${l.confidence.toFixed(2)})`).join(' | '),
  };
}

module.exports = { readPlate };
