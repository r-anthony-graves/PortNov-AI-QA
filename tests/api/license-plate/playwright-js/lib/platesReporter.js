// Saves the number read from every photo as the environment variable PLATES (in plates.env).
// This is a reporter because Playwright restarts its worker after a failed test, which
// would lose anything kept inside the test process.
const fs = require('fs');
const path = require('path');

class PlatesReporter {
  plates = {};

  onTestEnd(test, result) {
    for (const { type, description } of result.annotations) {
      if (type !== 'plate-read') continue;
      const [photo, number] = JSON.parse(description);
      this.plates[photo] = number;
    }
  }

  onEnd() {
    // Nothing was read (for example, no API key): keep the previous file.
    if (!Object.keys(this.plates).length) return;
    const value = JSON.stringify(this.plates);
    fs.writeFileSync(path.join(__dirname, '..', 'plates.env'), `PLATES='${value}'\n`);
    console.log(`\nenvironment variable PLATES = ${value}`);
  }
}

module.exports = PlatesReporter;
