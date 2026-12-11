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
  min: number;
  max: number;
  default: number;
  mappings: MorphMapping[];
};

export type MorphProfile = {
  profileId: string;
  schemaVersion: string;
  style: "realistic" | "anime";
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
};

export type MorphValues = Record<string, number>;

const clamp = (value: number, min: number, max: number): number =>
  Math.min(max, Math.max(min, value));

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
  const dictionary = host.morphTargetDictionary ?? {};
  const influences = host.morphTargetInfluences;
  if (!influences) {
    return {
      appliedControls: [],
      unsupportedControls: Object.keys(values),
      missingTargets: [],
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
