/**
 * Dependency-light morph adapter contract for the browser runtime.
 * A Three.js adapter can pass mesh.morphTargetDictionary and
 * mesh.morphTargetInfluences directly.
 */

export type MorphMapping = {
  morphTarget: string;
  weightScale: number;
  weightOffset?: number;
};

export type MorphControl = {
  controlId: string;
  group: string;
  labelKey: string;
  step?: number;
  symmetric?: boolean;
  unit?: string;
  supportedBodyProfiles?: string[];
  min: number;
  max: number;
  default: number;
  mappings: MorphMapping[];
};

export type MorphProfile = {
  profileId: string;
  schemaVersion: string;
  style: "realistic" | "anime";
  assetProfile: string;
  controls: MorphControl[];
};

export type MorphTargetHost = {
  morphTargetDictionary?: Record<string, number>;
  morphTargetInfluences?: number[];
};

export type MorphApplyReport = {
  appliedControls: string[];
  unsupportedControls: string[];
  missingTargets: string[];
  profileErrors: string[];
};

export type MorphValues = Record<string, number>;

const clamp = (value: number, min: number, max: number): number =>
  Math.min(max, Math.max(min, value));

export type MorphProfileValidation = {
  valid: boolean;
  errors: string[];
};

/**
 * Validate an asset-authored profile before it is trusted by the runtime.
 * This checks the profile contract only; mesh/topology compatibility must
 * still be verified against the actual avatar asset manifest.
 */
export function validateMorphProfile(profile: MorphProfile): MorphProfileValidation {
  const errors: string[] = [];
  if (!profile.profileId.trim()) errors.push("profileId must not be empty");
  if (!profile.assetProfile.trim()) errors.push("assetProfile must not be empty");
  if (profile.schemaVersion !== "1.0.0") errors.push("unsupported schemaVersion");
  if (profile.style !== "realistic" && profile.style !== "anime") errors.push("style must be realistic or anime");
  if (!Array.isArray(profile.controls)) errors.push("controls must be an array");

  const controlIds = new Set<string>();
  const targetNames = new Set<string>();
  for (const [index, control] of (Array.isArray(profile.controls) ? profile.controls : []).entries()) {
    const prefix = `controls[${index}]`;
    if (!control.controlId.trim()) errors.push(`${prefix}.controlId must not be empty`);
    if (!control.group.trim()) errors.push(`${prefix}.group must not be empty`);
    if (!control.labelKey.trim()) errors.push(`${prefix}.labelKey must not be empty`);
    if (control.step !== undefined && (!Number.isFinite(control.step) || control.step <= 0)) {
      errors.push(`${prefix}.step must be a positive finite number`);
    }
    if (controlIds.has(control.controlId)) errors.push(`duplicate controlId: ${control.controlId}`);
    controlIds.add(control.controlId);
    if (![control.min, control.max, control.default].every(Number.isFinite)) {
      errors.push(`${prefix} range and default must be finite`);
    } else {
      if (control.min >= control.max) errors.push(`${prefix} min must be less than max`);
      if (control.default < control.min || control.default > control.max) {
        errors.push(`${prefix} default must be within min/max`);
      }
    }
    if (!Array.isArray(control.mappings) || control.mappings.length === 0) {
      errors.push(`${prefix} must define at least one mapping`);
      continue;
    }
    for (const [mappingIndex, mapping] of control.mappings.entries()) {
      const mappingPrefix = `${prefix}.mappings[${mappingIndex}]`;
      if (!mapping.morphTarget.trim()) errors.push(`${mappingPrefix}.morphTarget must not be empty`);
      if (targetNames.has(mapping.morphTarget)) errors.push(`duplicate morphTarget mapping: ${mapping.morphTarget}`);
      targetNames.add(mapping.morphTarget);
      if (!Number.isFinite(mapping.weightScale)) errors.push(`${mappingPrefix}.weightScale must be finite`);
      if (mapping.weightOffset !== undefined && !Number.isFinite(mapping.weightOffset)) {
        errors.push(`${mappingPrefix}.weightOffset must be finite`);
      }
    }
  }
  return { valid: errors.length === 0, errors };
}


/**
 * Applies a complete semantic value snapshot. Controlled morph targets are
 * reset to zero first, so repeated slider updates never accumulate offsets.
 * Unrelated expression morph targets are not touched.
 */
export function applyMorphValues(
  host: MorphTargetHost,
  profile: MorphProfile,
  values: MorphValues,
): MorphApplyReport {
  const validation = validateMorphProfile(profile);
  if (!validation.valid) {
    return {
      appliedControls: [],
      unsupportedControls: Object.keys(values),
      missingTargets: [],
      profileErrors: validation.errors,
    };
  }
  const dictionary = host.morphTargetDictionary ?? {};
  const influences = host.morphTargetInfluences;
  if (!influences) {
    return {
      appliedControls: [],
      unsupportedControls: Object.keys(values),
      missingTargets: [],
      profileErrors: [],
    };
  }

  const controlledIndices = new Set<number>();
  for (const control of profile.controls) {
    for (const mapping of control.mappings) {
      const index = dictionary[mapping.morphTarget];
      if (Number.isInteger(index) && index >= 0 && index < influences.length) {
        controlledIndices.add(index);
      }
    }
  }
  for (const index of controlledIndices) influences[index] = 0;

  const appliedControls: string[] = [];
  const unsupportedControls: string[] = [];
  const missingTargets: string[] = [];

  const knownControlIds = new Set(profile.controls.map((control) => control.controlId));
  for (const controlId of Object.keys(values)) {
    if (!knownControlIds.has(controlId)) unsupportedControls.push(controlId);
  }

  for (const control of profile.controls) {
    const controlId = control.controlId;
    const rawValue = values[controlId] ?? control.default;
    const value = clamp(rawValue, control.min, control.max);
    let mappedAny = false;
    for (const mapping of control.mappings) {
      const index = dictionary[mapping.morphTarget];
      if (!Number.isInteger(index) || index < 0 || index >= influences.length) {
        missingTargets.push(mapping.morphTarget);
        continue;
      }
      const weight = (mapping.weightOffset ?? 0) + value * mapping.weightScale;
      influences[index] = clamp(influences[index] + weight, -1, 1);
      mappedAny = true;
    }
    if (mappedAny) appliedControls.push(controlId);
    else unsupportedControls.push(controlId);
  }

  return {
    appliedControls,
    unsupportedControls: [...new Set(unsupportedControls)],
    missingTargets: [...new Set(missingTargets)],
    profileErrors: [],
  };
}

export class MorphHistory {
  private past: MorphValues[] = [];
  private future: MorphValues[] = [];
  private current: MorphValues;
  private pendingBefore: MorphValues | null = null;

  constructor(initial: MorphValues = {}) {
    this.current = { ...initial };
  }

  get values(): MorphValues {
    return { ...this.current };
  }

  get canUndo(): boolean {
    return this.past.length > 0;
  }

  get canRedo(): boolean {
    return this.future.length > 0;
  }

  /** Start one gesture so many pointer updates become one undo step. */
  beginEdit(): void {
    if (this.pendingBefore === null) this.pendingBefore = this.values;
  }

  /** Update live preview during a drag without adding history entries. */
  preview(controlId: string, value: number): MorphValues {
    if (this.pendingBefore === null) this.beginEdit();
    this.current = { ...this.current, [controlId]: value };
    return this.values;
  }

  /** Commit the current gesture as one undoable edit. */
  commitEdit(): MorphValues {
    if (this.pendingBefore !== null && JSON.stringify(this.pendingBefore) !== JSON.stringify(this.current)) {
      this.past.push(this.pendingBefore);
      this.future = [];
    }
    this.pendingBefore = null;
    return this.values;
  }

  /** Cancel a gesture and restore the state from before it began. */
  cancelEdit(): MorphValues {
    if (this.pendingBefore !== null) this.current = this.pendingBefore;
    this.pendingBefore = null;
    return this.values;
  }

  /** Apply a single atomic edit outside a pointer gesture. */
  set(controlId: string, value: number): MorphValues {
    if (this.pendingBefore !== null) this.commitEdit();
    if (this.current[controlId] === value) return this.values;
    this.past.push(this.values);
    this.future = [];
    this.current = { ...this.current, [controlId]: value };
    return this.values;
  }

  reset(controlIds?: string[]): MorphValues {
    if (this.pendingBefore !== null) this.commitEdit();
    const next = { ...this.current };
    if (controlIds) {
      for (const id of controlIds) delete next[id];
    } else {
      for (const id of Object.keys(next)) delete next[id];
    }
    if (JSON.stringify(next) !== JSON.stringify(this.current)) {
      this.past.push(this.values);
      this.future = [];
      this.current = next;
    }
    return this.values;
  }

  undo(): MorphValues {
    if (this.pendingBefore !== null) this.commitEdit();
    const previous = this.past.pop();
    if (!previous) return this.values;
    this.future.push(this.values);
    this.current = previous;
    return this.values;
  }

  redo(): MorphValues {
    if (this.pendingBefore !== null) this.commitEdit();
    const next = this.future.pop();
    if (!next) return this.values;
    this.past.push(this.values);
    this.current = next;
    return this.values;
  }
}
