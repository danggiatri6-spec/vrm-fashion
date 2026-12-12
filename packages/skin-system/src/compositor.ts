import type { SkinOverlayBlendMode, SkinOverlayLayer } from "./overlay-stack.js";

export interface RgbaOverlayPixels {
  layerId: string;
  pixels: Uint8ClampedArray;
  mask?: Uint8ClampedArray;
  opacity: number;
  blendMode: SkinOverlayBlendMode;
  enabled?: boolean;
}

function blendChannel(base: number, source: number, mode: SkinOverlayBlendMode): number {
  switch (mode) {
    case "multiply": return base * source / 255;
    case "screen": return 255 - (255 - base) * (255 - source) / 255;
    case "add": return Math.min(255, base + source);
    case "normal": return source;
  }
}

function assertRgba(name: string, pixels: Uint8ClampedArray, expectedLength: number): void {
  if (pixels.length !== expectedLength || pixels.length % 4 !== 0) {
    throw new Error(name + " must have the same RGBA buffer length as the base texture.");
  }
}

/**
 * Composite one straight-alpha RGBA overlay over a copied base buffer.
 * The base buffer and overlay buffers are never mutated. Mask is opaque grayscale;
 * its red channel is the per-pixel coverage weight.
 */
export function compositeRgbaOverlay(
  base: Uint8ClampedArray,
  overlay: RgbaOverlayPixels,
): Uint8ClampedArray {
  if (base.length % 4 !== 0) throw new Error("Base texture must contain RGBA pixels.");
  assertRgba("Overlay", overlay.pixels, base.length);
  if (overlay.mask) assertRgba("Mask", overlay.mask, base.length);
  if (overlay.mask) {
    for (let i = 0; i < overlay.mask.length; i += 4) {
      if (overlay.mask[i] !== overlay.mask[i + 1] || overlay.mask[i + 1] !== overlay.mask[i + 2] || overlay.mask[i + 3] !== 255) {
        throw new Error("Overlay mask must be opaque grayscale RGBA.");
      }
    }
  }
  if (!Number.isFinite(overlay.opacity) || overlay.opacity < 0 || overlay.opacity > 1) {
    throw new Error("Overlay opacity must be between 0 and 1.");
  }
  if (!["normal", "multiply", "screen", "add"].includes(overlay.blendMode)) {
    throw new Error("Unsupported overlay blend mode.");
  }

  const output = new Uint8ClampedArray(base);
  if (overlay.enabled === false || overlay.opacity === 0) return output;

  for (let i = 0; i < base.length; i += 4) {
    const maskWeight = overlay.mask ? overlay.mask[i] / 255 : 1;
    const sourceAlpha = (overlay.pixels[i + 3] / 255) * overlay.opacity * maskWeight;
    if (sourceAlpha <= 0) continue;

    const destinationAlpha = base[i + 3] / 255;
    const outputAlpha = sourceAlpha + destinationAlpha * (1 - sourceAlpha);
    if (outputAlpha <= 0) continue;

    for (let channel = 0; channel < 3; channel++) {
      const blended = blendChannel(base[i + channel], overlay.pixels[i + channel], overlay.blendMode);
      const premultiplied = blended * sourceAlpha + base[i + channel] * destinationAlpha * (1 - sourceAlpha);
      output[i + channel] = Math.round(premultiplied / outputAlpha);
    }
    output[i + 3] = Math.round(outputAlpha * 255);
  }
  return output;
}

/** Apply enabled layers in ascending order without changing the source BaseColor. */
export function compositeSkinOverlayStack(
  base: Uint8ClampedArray,
  layers: readonly RgbaOverlayPixels[],
): Uint8ClampedArray {
  if (base.length % 4 !== 0) throw new Error("Base texture must contain RGBA pixels.");
  let output: Uint8ClampedArray<ArrayBufferLike> = new Uint8ClampedArray(base);
  for (const layer of layers) output = compositeRgbaOverlay(output, layer);
  return output;
}

/** Convert validated manifest entries to render order; pixel buffers must be supplied by the caller. */
export function orderOverlayLayers<T extends Pick<SkinOverlayLayer, "order" | "enabled" | "opacity">>(layers: readonly T[]): T[] {
  return [...layers].sort((a, b) => a.order - b.order);
}
