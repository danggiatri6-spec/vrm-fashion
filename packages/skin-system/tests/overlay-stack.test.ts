import { describe, expect, it } from "vitest";
import { validateSkinOverlayStack, type SkinOverlayStack } from "../src/overlay-stack.js";

const hash = "a".repeat(64);
const base: SkinOverlayStack = {
  schemaVersion: "1.0.0",
  stackId: "character.skin",
  bodyProfileId: "canonical-human",
  bodyProfileVersion: "1.0.0",
  uvProfileId: "canonical-human-uv",
  uvProfileVersion: "1.0.0",
  resolution: [2048, 2048],
  colorSpace: "sRGB",
  layers: [
    { layerId: "freckles", name: "Freckles", kind: "freckles", file: "layers/freckles.png", sha256: hash, enabled: true, opacity: 0.7, blendMode: "normal", order: 1, licenseId: "CC0-1.0", modificationAllowed: true, redistributionAllowed: true, reviewStatus: "NOT_REVIEWED" },
    { layerId: "lip-tint", name: "Lip tint", kind: "makeup", file: "layers/lips.png", sha256: hash, enabled: false, opacity: 1, blendMode: "multiply", order: 0, licenseId: "PROJECT_CREATED", modificationAllowed: true, redistributionAllowed: false, reviewStatus: "APPROVED_FOR_PROJECT_USE" }
  ],
  provenance: { sourceDescription: "Synthetic test fixture" },
  reviewStatus: "READY_FOR_HUMAN_REVIEW"
};

describe("skin overlay stack", () => {
  it("sorts layers and excludes disabled or transparent layers", () => {
    const result = validateSkinOverlayStack(base);
    expect(result.valid).toBe(true);
    expect(result.orderedLayers.map((layer) => layer.layerId)).toEqual(["lip-tint", "freckles"]);
    expect(result.effectiveLayers.map((layer) => layer.layerId)).toEqual(["freckles"]);
    expect(result.warnings.length).toBeGreaterThan(0);
  });

  it("rejects duplicate ids, duplicate order and unsafe paths", () => {
    const invalid = structuredClone(base);
    invalid.layers[1] = { ...invalid.layers[1], layerId: "freckles", order: 1, file: "../outside.png" };
    const result = validateSkinOverlayStack(invalid);
    expect(result.valid).toBe(false);
    expect(result.errors.some((error) => error.includes("Duplicate layerId"))).toBe(true);
    expect(result.errors.some((error) => error.includes("unique"))).toBe(true);
    expect(result.errors.some((error) => error.includes("safe relative path"))).toBe(true);
    const windowsPath = structuredClone(base);
    windowsPath.layers[0] = { ...windowsPath.layers[0], file: "layers\\\\..\\\\outside.png" };
    expect(validateSkinOverlayStack(windowsPath).errors.some((error) => error.includes("safe relative path"))).toBe(true);
  });

  it("requires a mask hash when a mask file is supplied", () => {
    const invalid = structuredClone(base);
    invalid.layers[0] = { ...invalid.layers[0], maskFile: "masks/face.png" };
    expect(validateSkinOverlayStack(invalid).errors.some((error) => error.includes("maskSha256"))).toBe(true);
  });

  it("rejects invalid opacity and incomplete license declarations", () => {
    const invalid = structuredClone(base);
    invalid.layers[0] = { ...invalid.layers[0], opacity: 1.5, modificationAllowed: undefined as unknown as boolean };
    const result = validateSkinOverlayStack(invalid);
    expect(result.valid).toBe(false);
    expect(result.errors.some((error) => error.includes("opacity"))).toBe(true);
    expect(result.errors.some((error) => error.includes("rights must be explicit"))).toBe(true);
  });
});
