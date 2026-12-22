// Border conversion: places the photo, pixels unchanged, in the middle of a blank canvas
// that is `factor` times wider and taller. The canvas takes the colour of the top-left pixel.
const sharp = require('sharp');

async function addBorder(file, factor = 3) {
  const flat = () => sharp(file).flatten({ background: '#ffffff' }).toColourspace('srgb');
  const { data, info } = await flat().raw().toBuffer({ resolveWithObject: true });
  const [r, g, b] = data;
  const side = Math.round((info.width * (factor - 1)) / 2);
  const edge = Math.round((info.height * (factor - 1)) / 2);

  return flat()
    .extend({ left: side, right: side, top: edge, bottom: edge, background: { r, g, b } })
    .png()
    .toBuffer();
}

module.exports = { addBorder };
