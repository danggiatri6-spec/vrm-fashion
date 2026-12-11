export type SkinOverlayKind = "makeup" | "freckles" | "tattoo" | "scar" | "detail" | "custom";
export type SkinOverlayBlendMode = "normal" | "multiply" | "screen" | "add";
export type SkinOverlayReviewStatus = "NOT_REVIEWED" | "TECHNICAL_REVIEWED" | "LICENSE_REVIEW_REQUIRED" | "APPROVED_FOR_PROJECT_USE";

export interface SkinOverlayLayer {
  layerId: string;
  name: string;
  kind: SkinOverlayKind;
  file: string;
  maskFile?: string;
  sha256: string;
  maskSha256?: string;
  enabled: boolean;
  opacity: number;
  blendMode: SkinOverlayBlendMode;
  order: number;
  regionMaskIds?: string[];
  licenseId: string;
  sourceUrl?: string;
  attribution?: string;
  modificationAllowed: boolean;
  redistributionAllowed: boolean;
  reviewStatus: SkinOverlayReviewStatus;
}

export interface SkinOverlayStack {
  schemaVersion: "1.0.0";
  stackId: string;
  bodyProfileId: string;
  bodyProfileVersion: string;
  uvProfileId: string;
  uvProfileVersion: string;
  resolution: [number, number];
  colorSpace: "sRGB";
  layers: SkinOverlayLayer[];
  provenance: { sourceDescription: string; sourceUrl?: string };
  reviewStatus: "GENERATED_REQUIRES_REVIEW" | "READY_FOR_HUMAN_REVIEW" | "APPROVED_FOR_PROJECT_USE";
}

export interface OverlayValidationResult {
  valid: boolean;
  errors: string[];
  warnings: string[];
  orderedLayers: SkinOverlayLayer[];
  effectiveLayers: SkinOverlayLayer[];
}

const ID_PATTERN = /^[a-z0-9][a-z0-9._-]*$/;
const SHA256_PATTERN = /^[a-f0-9]{64}$/;
const BLEND_MODES = new Set<SkinOverlayBlendMode>(["normal", "multiply", "screen", "add"]);
const KINDS = new Set<SkinOverlayKind>(["makeup", "freckles", "tattoo", "scar", "detail", "custom"]);

function safeRelativePath(value: string): boolean {
  if (!value || value.includes("\\\\") || value.startsWith("/") || /^[a-zA-Z]:/.test(value)) return false;
  const parts = value.split("/");
  return parts.every((part) => part.length > 0 && part !== "." && part !== "..");
}

/** Validate stack metadata only. File bytes, image dimensions and UV semantics need separate asset validation. */
export function validateSkinOverlayStack(stack: SkinOverlayStack): OverlayValidationResult {
  const errors: string[] = [];
  const warnings: string[] = [];
  const layers = Array.isArray(stack?.layers) ? stack.layers : [];
  const ids = new Set<string>();
  const orders = new Set<number>();

  if (stack?.schemaVersion !== "1.0.0") errors.push("schemaVersion must be 1.0.0.");
  if (!ID_PATTERN.test(stack?.stackId ?? "")) errors.push("stackId must be a safe lowercase identifier.");
  for (const [field, value] of [["bodyProfileId", stack?.bodyProfileId], ["bodyProfileVersion", stack?.bodyProfileVersion], ["uvProfileId", stack?.uvProfileId], ["uvProfileVersion", stack?.uvProfileVersion]] as const) {
    if (typeof value !== "string" || value.trim().length === 0) errors.push(field + " is required.");
  }
  if (!Array.isArray(stack?.resolution) || stack.resolution.length !== 2 || stack.resolution.some((n) => !Number.isInteger(n) || n < 1 || n > 8192)) {
    errors.push("resolution must contain two integers from 1 to 8192.");
  }
  if (stack?.colorSpace !== "sRGB") errors.push("Overlay color textures must declare sRGB.");
  if (!stack?.provenance || typeof stack.provenance.sourceDescription !== "string" || !stack.provenance.sourceDescription.trim()) {
    errors.push("provenance.sourceDescription is required.");
  }
  if (!layers.length) warnings.push("The overlay stack contains no layers.");

  for (const layer of layers) {
    if (!layer || !ID_PATTERN.test(layer.layerId ?? "")) errors.push("Each layer needs a safe layerId.");
    else if (ids.has(layer.layerId)) errors.push("Duplicate layerId: " + layer.layerId);
    else ids.add(layer.layerId);

    if (!layer || typeof layer.name !== "string" || !layer.name.trim()) errors.push("Each layer needs a name.");
    if (!layer || !KINDS.has(layer.kind)) errors.push("Layer kind is unsupported.");
    if (!layer || !safeRelativePath(layer.file)) errors.push("Layer file must be a safe relative path.");
    if (layer?.maskFile !== undefined && !safeRelativePath(layer.maskFile)) errors.push("maskFile must be a safe relative path.");
    if (!layer || !SHA256_PATTERN.test(layer.sha256 ?? "")) errors.push("Layer sha256 must be lowercase SHA-256.");
    if (layer?.maskFile && !SHA256_PATTERN.test(layer.maskSha256 ?? "")) errors.push("A maskFile requires a valid maskSha256.");
    if (!layer || typeof layer.enabled !== "boolean") errors.push("Layer enabled must be boolean.");
    if (!layer || !Number.isFinite(layer.opacity) || layer.opacity < 0 || layer.opacity > 1) errors.push("Layer opacity must be between 0 and 1.");
    if (!layer || !BLEND_MODES.has(layer.blendMode)) errors.push("Layer blendMode is unsupported.");
    if (!layer || !Number.isInteger(layer.order) || layer.order < 0) errors.push("Layer order must be a non-negative integer.");
    else if (orders.has(layer.order)) errors.push("Layer order values must be unique.");
    else orders.add(layer.order);
    if (!layer || typeof layer.licenseId !== "string" || !layer.licenseId.trim()) errors.push("Layer licenseId is required.");
    if (!layer || typeof layer.modificationAllowed !== "boolean" || typeof layer.redistributionAllowed !== "boolean") errors.push("Layer modification and redistribution rights must be explicit.");
    if (layer && layer.redistributionAllowed && !layer.modificationAllowed) warnings.push("Layer " + layer.layerId + " allows redistribution but not modification; verify the declared rights.");
    if (layer && layer.reviewStatus !== "APPROVED_FOR_PROJECT_USE") warnings.push("Layer " + layer.layerId + " is not approved for project use.");
  }

  const orderedLayers = [...layers].sort((a, b) => a.order - b.order);
  const effectiveLayers = orderedLayers.filter((layer) => layer.enabled && layer.opacity > 0);
  if (stack?.reviewStatus !== "APPROVED_FOR_PROJECT_USE") warnings.push("Stack is not approved for project use.");
  if (stack?.reviewStatus === "APPROVED_FOR_PROJECT_USE" && layers.some((layer) => layer.redistributionAllowed && layer.reviewStatus !== "APPROVED_FOR_PROJECT_USE")) {
    warnings.push("Stack approval does not override an individual layer's review status.");
  }

  return { valid: errors.length === 0, errors, warnings, orderedLayers, effectiveLayers };
}
