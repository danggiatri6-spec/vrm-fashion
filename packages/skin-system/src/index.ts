export type SkinStylizeOptions = {
  levels: number;
  saturation: number;
  contrast: number;
};

function luminance(r: number, g: number, b: number): number {
  return (r * 0.2126 + g * 0.7152 + b * 0.0722) / 255;
}

/**
 * Create a non-destructive, mask-weighted tonal stylization.
 * The caller supplies an optionally smoothed source buffer; the original and
 * mask buffers are never mutated. Alpha is copied from the original pixels.
 */
export function stylizeMaskedPixels(
  original: Uint8ClampedArray,
  stylizedSource: Uint8ClampedArray,
  mask: Uint8ClampedArray,
  options: SkinStylizeOptions,
): Uint8ClampedArray {
  if (original.length !== stylizedSource.length || original.length !== mask.length || original.length % 4 !== 0) {
    throw new Error("Pixel buffers must have identical RGBA lengths.");
  }
  if (!Number.isInteger(options.levels) || options.levels < 2 || options.levels > 16) {
    throw new Error("levels must be an integer from 2 to 16.");
  }
  if (!Number.isFinite(options.saturation) || options.saturation < 0 || options.saturation > 2) {
    throw new Error("saturation must be between 0 and 2.");
  }
  if (!Number.isFinite(options.contrast) || options.contrast < 0.5 || options.contrast > 2) {
    throw new Error("contrast must be between 0.5 and 2.");
  }

  const output = new Uint8ClampedArray(original.length);
  const step = 255 / (options.levels - 1);
  for (let i = 0; i < original.length; i += 4) {
    const influence = luminance(mask[i], mask[i + 1], mask[i + 2]);
    if (influence <= 0) {
      output[i] = original[i];
      output[i + 1] = original[i + 1];
      output[i + 2] = original[i + 2];
      output[i + 3] = original[i + 3];
      continue;
    }

    const gray = luminance(stylizedSource[i], stylizedSource[i + 1], stylizedSource[i + 2]) * 255;
    for (let channel = 0; channel < 3; channel++) {
      let value = gray + (stylizedSource[i + channel] - gray) * options.saturation;
      value = (value - 128) * options.contrast + 128;
      value = Math.max(0, Math.min(255, value));
      value = Math.round(value / step) * step;
      output[i + channel] = Math.round(original[i + channel] * (1 - influence) + value * influence);
    }
    output[i + 3] = original[i + 3];
  }
  return output;
}
