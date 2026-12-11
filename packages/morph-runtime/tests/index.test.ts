import { describe, expect, it } from "vitest";
import { applyMorphValues, MorphHistory, validateMorphProfile, type MorphProfile } from "../src/index.js";

const profile: MorphProfile = {
  profileId: "test-realistic",
  schemaVersion: "1.0.0",
  style: "realistic",
  assetProfile: "test-human-v1",
  controls: [
    { controlId: "face.jaw.width", group: "jaw-chin", labelKey: "face.jaw.width", step: 0.01, min: -1, max: 1, default: 0, mappings: [{ morphTarget: "JawWide", weightScale: 1 }] },
    { controlId: "body.waist.width", group: "midsection", labelKey: "body.waist.width", step: 0.01, min: 0, max: 1, default: 0.25, mappings: [{ morphTarget: "WaistWide", weightScale: 1 }] }
  ]
};

describe("applyMorphValues", () => {
  it("applies values and profile defaults without touching expression morphs", () => {
    const host = {
      morphTargetDictionary: { JawWide: 0, WaistWide: 1, Happy: 2 },
      morphTargetInfluences: [0, 0, 0.7]
    };
    const report = applyMorphValues(host, profile, { "face.jaw.width": 0.6 });
    expect(host.morphTargetInfluences).toEqual([0.6, 0.25, 0.7]);
    expect(report.appliedControls).toEqual(["face.jaw.width", "body.waist.width"]);
    expect(report.missingTargets).toEqual([]);
  });

  it("clamps values to profile bounds", () => {
    const host = {
      morphTargetDictionary: { JawWide: 0, WaistWide: 1 },
      morphTargetInfluences: [0, 0]
    };
    applyMorphValues(host, profile, { "face.jaw.width": 8, "body.waist.width": -2 });
    expect(host.morphTargetInfluences).toEqual([1, 0]);
  });

  it("reports unknown controls and missing morph targets", () => {
    const incomplete: MorphProfile = {
      ...profile,
      controls: [{ ...profile.controls[0], mappings: [{ morphTarget: "NotInMesh", weightScale: 1 }] }]
    };
    const host = { morphTargetDictionary: {}, morphTargetInfluences: [0] };
    const report = applyMorphValues(host, incomplete, { "face.jaw.width": 0.5, "face.unknown": 0.2 });
    expect(report.missingTargets).toEqual(["NotInMesh"]);
    expect(report.unsupportedControls).toContain("face.jaw.width");
    expect(report.unsupportedControls).toContain("face.unknown");
  });

  it("does not accumulate values across repeated snapshots", () => {
    const host = {
      morphTargetDictionary: { JawWide: 0, WaistWide: 1 },
      morphTargetInfluences: [0, 0]
    };
    applyMorphValues(host, profile, { "face.jaw.width": 0.3 });
    applyMorphValues(host, profile, { "face.jaw.width": 0.3 });
    expect(host.morphTargetInfluences[0]).toBe(0.3);
  });
});

describe("MorphHistory", () => {
  it("supports undo and redo snapshots", () => {
    const history = new MorphHistory({ "face.jaw.width": 0 });
    history.set("face.jaw.width", 0.4);
    history.set("body.waist.width", 0.2);
    expect(history.undo()).toEqual({ "face.jaw.width": 0.4 });
    expect(history.redo()).toEqual({ "face.jaw.width": 0.4, "body.waist.width": 0.2 });
  });

  it("resets selected controls and all values", () => {
    const history = new MorphHistory({ a: 0.1, b: 0.2 });
    expect(history.reset(["a"])).toEqual({ b: 0.2 });
    expect(history.reset()).toEqual({});
  });

  it("clears redo history after a new edit", () => {
    const history = new MorphHistory({ a: 0 });
    history.set("a", 1);
    history.undo();
    history.set("a", 0.5);
    expect(history.canRedo).toBe(false);
  });

  it("groups many slider previews into one undo step", () => {
    const history = new MorphHistory({ "face.eye.size": 0 });
    history.beginEdit();
    history.preview("face.eye.size", 0.2);
    history.preview("face.eye.size", 0.5);
    history.preview("face.eye.size", 0.8);
    expect(history.values["face.eye.size"]).toBe(0.8);
    history.commitEdit();
    expect(history.undo()).toEqual({ "face.eye.size": 0 });
    expect(history.redo()).toEqual({ "face.eye.size": 0.8 });
  });

  it("can cancel a slider gesture without adding history", () => {
    const history = new MorphHistory({ "body.waist.width": 0.3 });
    history.beginEdit();
    history.preview("body.waist.width", 0.9);
    expect(history.cancelEdit()).toEqual({ "body.waist.width": 0.3 });
    expect(history.canUndo).toBe(false);
  });

});
describe("validateMorphProfile", () => {
  it("accepts a well-formed profile", () => {
    expect(validateMorphProfile(profile)).toEqual({ valid: true, errors: [] });
  });

  it("rejects duplicate controls and targets", () => {
    const invalid: MorphProfile = {
      ...profile,
      controls: [
        profile.controls[0],
        { ...profile.controls[0], mappings: [{ morphTarget: "JawWide", weightScale: Number.NaN }] }
      ]
    };
    const result = validateMorphProfile(invalid);
    expect(result.valid).toBe(false);
    expect(result.errors).toContain("duplicate controlId: face.jaw.width");
    expect(result.errors).toContain("duplicate morphTarget mapping: JawWide");
    expect(result.errors).toContain("controls[1].mappings[0].weightScale must be finite");
  });

  it("rejects invalid ranges, defaults, and unsupported versions", () => {
    const invalid: MorphProfile = {
      ...profile,
      schemaVersion: "2.0.0",
      controls: [{ ...profile.controls[0], min: 1, max: 1, default: 2 }]
    };
    const result = validateMorphProfile(invalid);
    expect(result.valid).toBe(false);
    expect(result.errors).toContain("unsupported schemaVersion");
    expect(result.errors).toContain("controls[0] min must be less than max");
    expect(result.errors).toContain("controls[0] default must be within min/max");
  });
});

it("does not mutate a mesh when the supplied profile is invalid", () => {
  const invalid: MorphProfile = {
    ...profile,
    controls: [{ ...profile.controls[0], min: 1, max: 0 }]
  };
  const host = {
    morphTargetDictionary: { JawWide: 0, WaistWide: 1, Happy: 2 },
    morphTargetInfluences: [0.2, 0.3, 0.7]
  };
  const before = [...host.morphTargetInfluences];
  const report = applyMorphValues(host, invalid, { "face.jaw.width": 0.8 });
  expect(host.morphTargetInfluences).toEqual(before);
  expect(report.profileErrors).toContain("controls[0] min must be less than max");
});
