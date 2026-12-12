import { describe, expect, it } from "vitest";
import { compositeRgbaOverlay, compositeSkinOverlayStack, orderOverlayLayers } from "../src/compositor.js";

describe("skin overlay compositor", () => {
  it("composites normal layers with opacity while preserving the base input", () => {
    const base = new Uint8ClampedArray([100, 100, 100, 255]);
    const overlay = new Uint8ClampedArray([200, 0, 0, 255]);
    const result = compositeRgbaOverlay(base, { layerId: "blush", pixels: overlay, opacity: 0.5, blendMode: "normal" });
    expect([...result]).toEqual([150, 50, 50, 255]);
    expect([...base]).toEqual([100, 100, 100, 255]);
    expect([...overlay]).toEqual([200, 0, 0, 255]);
  });

  it("uses grayscale mask coverage and skips disabled layers", () => {
    const base = new Uint8ClampedArray([100, 100, 100, 255, 100, 100, 100, 255]);
    const pixels = new Uint8ClampedArray([200, 0, 0, 255, 200, 0, 0, 255]);
    const mask = new Uint8ClampedArray([0, 0, 0, 255, 255, 255, 255, 255]);
    const result = compositeRgbaOverlay(base, { layerId: "mask", pixels, mask, opacity: 1, blendMode: "normal" });
    expect([...result.slice(0, 4)]).toEqual([100, 100, 100, 255]);
    expect([...result.slice(4, 8)]).toEqual([200, 0, 0, 255]);
    const disabled = compositeRgbaOverlay(base, { layerId: "off", pixels, opacity: 1, blendMode: "normal", enabled: false });
    expect([...disabled]).toEqual([...base]);
  });

  it("rejects colored or transparent masks", () => {
    const base = new Uint8ClampedArray([100, 100, 100, 255]);
    const overlay = new Uint8ClampedArray([200, 0, 0, 255]);
    const colored = new Uint8ClampedArray([255, 0, 0, 255]);
    const transparent = new Uint8ClampedArray([128, 128, 128, 128]);
    expect(() => compositeRgbaOverlay(base, { layerId: "bad-mask", pixels: overlay, mask: colored, opacity: 1, blendMode: "normal" })).toThrow("opaque grayscale");
    expect(() => compositeRgbaOverlay(base, { layerId: "bad-alpha", pixels: overlay, mask: transparent, opacity: 1, blendMode: "normal" })).toThrow("opaque grayscale");
  });

  it("supports multiply, screen and add blend modes", () => {
    const base = new Uint8ClampedArray([100, 100, 100, 255]);
    const overlay = new Uint8ClampedArray([200, 200, 200, 255]);
    expect(compositeRgbaOverlay(base, { layerId: "m", pixels: overlay, opacity: 1, blendMode: "multiply" })[0]).toBe(78);
    expect(compositeRgbaOverlay(base, { layerId: "s", pixels: overlay, opacity: 1, blendMode: "screen" })[0]).toBe(222);
    expect(compositeRgbaOverlay(base, { layerId: "a", pixels: overlay, opacity: 1, blendMode: "add" })[0]).toBe(255);
  });

  it("preserves transparent destination alpha correctly", () => {
    const base = new Uint8ClampedArray([0, 0, 0, 0]);
    const overlay = new Uint8ClampedArray([240, 20, 30, 128]);
    const result = compositeRgbaOverlay(base, { layerId: "detail", pixels: overlay, opacity: 1, blendMode: "normal" });
    expect([...result]).toEqual([...overlay]);
  });

  it("composites in supplied order and returns a fresh buffer", () => {
    const base = new Uint8ClampedArray([0, 0, 0, 255]);
    const red = new Uint8ClampedArray([255, 0, 0, 255]);
    const blue = new Uint8ClampedArray([0, 0, 255, 255]);
    const result = compositeSkinOverlayStack(base, [
      { layerId: "red", pixels: red, opacity: 1, blendMode: "normal" },
      { layerId: "blue", pixels: blue, opacity: 0.5, blendMode: "normal" },
    ]);
    expect([...result]).toEqual([128, 0, 128, 255]);
    expect(result).not.toBe(base);
    expect(orderOverlayLayers([{ order: 2 }, { order: 0 }, { order: 1 }]).map((item) => item.order)).toEqual([0, 1, 2]);
  });

  it("rejects mismatched buffers and invalid opacity", () => {
    const base = new Uint8ClampedArray([0, 0, 0, 255]);
    expect(() => compositeRgbaOverlay(base, { layerId: "bad", pixels: new Uint8ClampedArray(8), opacity: 1, blendMode: "normal" })).toThrow();
    expect(() => compositeRgbaOverlay(base, { layerId: "bad", pixels: base, opacity: 2, blendMode: "normal" })).toThrow();
  });
});
