import { describe, expect, it } from "vitest";
import {
  SEMANTIC_CONTROLS,
  STYLE_CAPABILITIES,
  controlsForStyle,
  getControls,
  normalizeControlValue,
  normalizeControlValues,
} from "../src/index.js";

describe("semantic editor controls", () => {
  it("provides substantial face and body control groups", () => {
    expect(getControls("face").length).toBeGreaterThanOrEqual(25);
    expect(getControls("body").length).toBeGreaterThanOrEqual(18);
    expect(new Set(SEMANTIC_CONTROLS.map((item) => item.id)).size).toBe(SEMANTIC_CONTROLS.length);
  });

  it("uses the same semantic IDs for realistic and anime workspaces", () => {
    for (const workspace of ["face", "body"] as const) {
      expect(controlsForStyle("realistic", workspace).map((x) => x.id))
        .toEqual(controlsForStyle("anime", workspace).map((x) => x.id));
    }
    expect(STYLE_CAPABILITIES.realistic.skin).toBe("pbr");
    expect(STYLE_CAPABILITIES.anime.skin).toBe("mtoon");
  });

  it("clamps values to the semantic control range", () => {
    expect(normalizeControlValue("face.width", 8)).toBe(1);
    expect(normalizeControlValue("body.height", -8)).toBe(-1);
  });

  it("rejects non-finite values and unknown direct control requests", () => {
    expect(() => normalizeControlValue("face.width", Number.NaN)).toThrow();
    expect(() => normalizeControlValue("not.a.control", 0)).toThrow();
  });

  it("drops unknown IDs when normalizing imported recipe values", () => {
    expect(normalizeControlValues({ "face.width": 0.4, "old.mesh.target": 0.8 }))
      .toEqual({ "face.width": 0.4 });
  });
});
