import { describe, expect, it } from "vitest";
import { stylizeMaskedPixels } from "../src/index.js";

describe("mask-weighted skin stylization", () => {
  it("preserves pixels outside the selected mask", () => {
    const original = new Uint8ClampedArray([120, 80, 60, 255]);
    const source = new Uint8ClampedArray([220, 190, 170, 255]);
    const mask = new Uint8ClampedArray([0, 0, 0, 255]);
    const output = stylizeMaskedPixels(original, source, mask, { levels: 6, saturation: 1.1, contrast: 1.05 });
    expect([...output]).toEqual([...original]);
    expect([...original]).toEqual([120, 80, 60, 255]);
  });

  it("changes fully selected pixels and preserves alpha", () => {
    const original = new Uint8ClampedArray([120, 80, 60, 123]);
    const source = new Uint8ClampedArray([220, 190, 170, 255]);
    const mask = new Uint8ClampedArray([255, 255, 255, 255]);
    const output = stylizeMaskedPixels(original, source, mask, { levels: 4, saturation: 1, contrast: 1 });
    expect([...output]).not.toEqual([...original]);
    expect(output[3]).toBe(123);
  });

  it("blends partial grayscale mask weights with the source pixels", () => {
    const original = new Uint8ClampedArray([100, 100, 100, 255]);
    const source = new Uint8ClampedArray([200, 200, 200, 255]);
    const mask = new Uint8ClampedArray([128, 128, 128, 255]);
    const output = stylizeMaskedPixels(original, source, mask, { levels: 2, saturation: 1, contrast: 1 });
    expect(output[0]).toBeGreaterThan(100);
    expect(output[0]).toBeLessThan(200);
  });

  it("rejects mismatched buffers and invalid options", () => {
    const pixels = new Uint8ClampedArray([1, 2, 3, 4]);
    expect(() => stylizeMaskedPixels(pixels, new Uint8ClampedArray(8), pixels, { levels: 6, saturation: 1, contrast: 1 })).toThrow();
    expect(() => stylizeMaskedPixels(pixels, pixels, pixels, { levels: 1, saturation: 1, contrast: 1 })).toThrow();
  });
});
