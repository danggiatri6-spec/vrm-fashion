/**
 * Style-neutral editor control descriptors.
 *
 * These IDs describe user intent, not mesh morph-target names. A realistic
 * or anime asset profile maps the IDs to its own authored morph targets.
 * Keeping this layer independent prevents UI controls from depending on a
 * particular model's topology or blend-shape naming.
 */

export type AvatarStyle = "realistic" | "anime";
export type EditorWorkspace = "face" | "body";
export type ControlGroup =
  | "face.overall"
  | "face.eyes"
  | "face.brows"
  | "face.nose"
  | "face.mouth"
  | "face.cheeks"
  | "face.jaw"
  | "face.ears"
  | "body.proportions"
  | "body.upper"
  | "body.torso"
  | "body.lower"
  | "body.limbs"
  | "body.details";

export interface SemanticControl {
  id: string;
  workspace: EditorWorkspace;
  group: ControlGroup;
  label: string;
  min: number;
  max: number;
  defaultValue: number;
  step: number;
  symmetric?: boolean;
  advanced?: boolean;
}

export interface StyleCapabilities {
  style: AvatarStyle;
  face: boolean;
  body: boolean;
  skin: "pbr" | "mtoon";
  supportedControlIds: readonly string[];
}

export interface EditorControlValue {
  controlId: string;
  value: number;
}

const face = (
  id: string,
  group: ControlGroup,
  label: string,
  options: Partial<Pick<SemanticControl, "min" | "max" | "defaultValue" | "step" | "symmetric" | "advanced">> = {},
): SemanticControl => ({
  id,
  workspace: "face",
  group,
  label,
  min: options.min ?? -1,
  max: options.max ?? 1,
  defaultValue: options.defaultValue ?? 0,
  step: options.step ?? 0.01,
  symmetric: options.symmetric ?? false,
  advanced: options.advanced ?? false,
});

const body = (
  id: string,
  group: ControlGroup,
  label: string,
  options: Partial<Pick<SemanticControl, "min" | "max" | "defaultValue" | "step" | "symmetric" | "advanced">> = {},
): SemanticControl => ({
  id,
  workspace: "body",
  group,
  label,
  min: options.min ?? -1,
  max: options.max ?? 1,
  defaultValue: options.defaultValue ?? 0,
  step: options.step ?? 0.01,
  symmetric: options.symmetric ?? false,
  advanced: options.advanced ?? false,
});

/** Canonical intent vocabulary. Mesh-specific mappings live elsewhere. */
export const SEMANTIC_CONTROLS: readonly SemanticControl[] = [
  face("face.width", "face.overall", "Face width"),
  face("face.height", "face.overall", "Face height"),
  face("face.fullness", "face.overall", "Face fullness"),
  face("eyes.size", "face.eyes", "Eye size"),
  face("eyes.width", "face.eyes", "Eye width"),
  face("eyes.spacing", "face.eyes", "Eye spacing"),
  face("eyes.height", "face.eyes", "Eye height"),
  face("eyes.angle", "face.eyes", "Eye angle"),
  face("eyes.upperLid", "face.eyes", "Upper eyelid", { advanced: true }),
  face("brows.height", "face.brows", "Eyebrow height"),
  face("brows.angle", "face.brows", "Eyebrow angle"),
  face("nose.bridgeHeight", "face.nose", "Nose bridge height"),
  face("nose.bridgeWidth", "face.nose", "Nose bridge width"),
  face("nose.length", "face.nose", "Nose length"),
  face("nose.tipSize", "face.nose", "Nose tip size"),
  face("nose.nostrilWidth", "face.nose", "Nostril width", { advanced: true }),
  face("mouth.width", "face.mouth", "Mouth width"),
  face("mouth.upperLip", "face.mouth", "Upper lip fullness"),
  face("mouth.lowerLip", "face.mouth", "Lower lip fullness"),
  face("mouth.corners", "face.mouth", "Mouth corner angle"),
  face("cheeks.fullness", "face.cheeks", "Cheek fullness"),
  face("cheeks.height", "face.cheeks", "Cheekbone height"),
  face("jaw.width", "face.jaw", "Jaw width"),
  face("jaw.angle", "face.jaw", "Jaw angle"),
  face("chin.width", "face.jaw", "Chin width"),
  face("chin.height", "face.jaw", "Chin height"),
  face("ears.size", "face.ears", "Ear size"),
  face("ears.protrusion", "face.ears", "Ear protrusion", { advanced: true }),
  body("body.height", "body.proportions", "Overall height"),
  body("body.headRatio", "body.proportions", "Head-to-body ratio"),
  body("body.torsoLength", "body.proportions", "Torso length"),
  body("body.legLength", "body.proportions", "Leg length"),
  body("body.armLength", "body.proportions", "Arm length"),
  body("shoulders.width", "body.upper", "Shoulder width"),
  body("shoulders.slope", "body.upper", "Shoulder slope"),
  body("chest.width", "body.upper", "Chest width"),
  body("chest.volume", "body.upper", "Chest volume"),
  body("ribcage.width", "body.torso", "Ribcage width"),
  body("waist.width", "body.torso", "Waist width"),
  body("abdomen.fullness", "body.torso", "Abdomen fullness"),
  body("hips.width", "body.lower", "Hip width"),
  body("pelvis.width", "body.lower", "Pelvis width", { advanced: true }),
  body("buttocks.volume", "body.lower", "Buttocks volume"),
  body("thighs.width", "body.lower", "Thigh width"),
  body("calves.width", "body.lower", "Calf width"),
  body("hands.size", "body.limbs", "Hand size"),
  body("feet.size", "body.limbs", "Foot size"),
  body("neck.width", "body.details", "Neck width"),
  body("neck.length", "body.details", "Neck length"),
];

const controlsById = new Map(SEMANTIC_CONTROLS.map((control) => [control.id, control]));

export function getControls(workspace: EditorWorkspace): readonly SemanticControl[] {
  return SEMANTIC_CONTROLS.filter((control) => control.workspace === workspace);
}

export function getControl(controlId: string): SemanticControl | undefined {
  return controlsById.get(controlId);
}

/** Clamp untrusted/imported values before sending them to the morph runtime. */
export function normalizeControlValue(controlId: string, value: number): number {
  const control = getControl(controlId);
  if (!control) throw new Error(`Unknown semantic control: ${controlId}`);
  if (!Number.isFinite(value)) throw new TypeError(`Value for ${controlId} must be finite`);
  return Math.min(control.max, Math.max(control.min, value));
}

/** Drop unknown IDs and normalize known values for recipe persistence. */
export function normalizeControlValues(values: Record<string, number>): Record<string, number> {
  const normalized: Record<string, number> = {};
  for (const [controlId, value] of Object.entries(values)) {
    if (getControl(controlId)) normalized[controlId] = normalizeControlValue(controlId, value);
  }
  return normalized;
}

export function groupControls(controls: readonly SemanticControl[]): Map<ControlGroup, SemanticControl[]> {
  const groups = new Map<ControlGroup, SemanticControl[]>();
  for (const control of controls) {
    const group = groups.get(control.group) ?? [];
    group.push(control);
    groups.set(control.group, group);
  }
  return groups;
}

/** Capability defaults do not imply that any morph-ready mesh ships with the app. */
export const STYLE_CAPABILITIES: Readonly<Record<AvatarStyle, StyleCapabilities>> = {
  realistic: {
    style: "realistic",
    face: true,
    body: true,
    skin: "pbr",
    supportedControlIds: SEMANTIC_CONTROLS.map((control) => control.id),
  },
  anime: {
    style: "anime",
    face: true,
    body: true,
    skin: "mtoon",
    supportedControlIds: SEMANTIC_CONTROLS.map((control) => control.id),
  },
};

export function controlsForStyle(style: AvatarStyle, workspace: EditorWorkspace): readonly SemanticControl[] {
  const supported = new Set(STYLE_CAPABILITIES[style].supportedControlIds);
  return getControls(workspace).filter((control) => supported.has(control.id));
}
