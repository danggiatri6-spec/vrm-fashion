export type AvatarStyle = "realistic" | "anime";

export interface AvatarVariantRecipe {
  variantId: string;
  style: AvatarStyle;
  bodyAssetId: string;
  morphValues: Record<string, number>;
  equippedAssets: Array<{ assetId: string; slot: string; enabled?: boolean }>;
  materialWorkflow: "pbr-metallic-roughness" | "mtoon" | "custom";
  faceAssetId?: string;
  skinAssetId?: string;
  skeletonProfile?: string;
  bodyProfile?: string;
  morphProfileId?: string;
  morphProfileVersion?: string;
  morphPresetId?: string;
  expressionPreset?: string;
  posePreset?: string;
  exportSettings?: { format?: "vrm-1.0" | "glb"; includeExpressions?: boolean; includeSpringBones?: boolean };
}

export interface AvatarRecipe {
  schemaVersion: "1.0.0";
  characterId: string;
  displayName: string;
  description: string;
  sharedDesign?: Record<string, unknown>;
  variants: AvatarVariantRecipe[];
}

export function createAvatarRecipe(
  values: Record<AvatarStyle, Record<string, number>>,
  displayName = "新角色",
): AvatarRecipe {
  return {
    schemaVersion: "1.0.0",
    characterId: "my-character",
    displayName,
    description: "Created with VRM Fashion Studio.",
    variants: (["realistic", "anime"] as const).map((style) => ({
      variantId: `my-character-${style}`,
      style,
      bodyAssetId: "unassigned",
      morphValues: { ...values[style] },
      equippedAssets: [],
      materialWorkflow: style === "realistic" ? "pbr-metallic-roughness" : "mtoon",
    })),
  };
}

export function parseAvatarRecipe(input: unknown): AvatarRecipe {
  if (!input || typeof input !== "object" || Array.isArray(input)) {
    throw new Error("项目文件必须是 JSON 对象。");
  }
  const value = input as Record<string, unknown>;
  if (value.schemaVersion !== "1.0.0") throw new Error("不支持的 Avatar Recipe 版本。");
  if (typeof value.characterId !== "string" || !/^[a-z0-9][a-z0-9-]*$/.test(value.characterId)) {
    throw new Error("characterId 格式无效。");
  }
  if (typeof value.displayName !== "string" || !value.displayName.trim()) {
    throw new Error("displayName 不能为空。");
  }
  if (!Array.isArray(value.variants) || value.variants.length === 0) {
    throw new Error("项目至少需要一个风格变体。");
  }
  const seen = new Set<string>();
  const variants = value.variants.map((entry): AvatarVariantRecipe => {
    if (!entry || typeof entry !== "object" || Array.isArray(entry)) throw new Error("变体格式无效。");
    const item = entry as Record<string, unknown>;
    if (typeof item.variantId !== "string" || !/^[a-z0-9][a-z0-9-]*$/.test(item.variantId) || seen.has(item.variantId)) {
      throw new Error("variantId 无效或重复。");
    }
    seen.add(item.variantId);
    if (item.style !== "realistic" && item.style !== "anime") throw new Error("变体 style 必须是 realistic 或 anime。");
    if (typeof item.bodyAssetId !== "string") throw new Error("变体缺少 bodyAssetId。");
    if (!item.morphValues || typeof item.morphValues !== "object" || Array.isArray(item.morphValues)) {
      throw new Error("morphValues 必须是对象。");
    }
    const morphValues: Record<string, number> = {};
    for (const [key, raw] of Object.entries(item.morphValues as Record<string, unknown>)) {
      if (typeof raw !== "number" || !Number.isFinite(raw)) throw new Error(`变形参数 ${key} 必须是有限数字。`);
      morphValues[key] = raw;
    }
    if (!Array.isArray(item.equippedAssets)) throw new Error("equippedAssets 必须是数组。");
    for (const equipped of item.equippedAssets) {
      if (!equipped || typeof equipped !== "object" || Array.isArray(equipped)) throw new Error("equippedAssets 项格式无效。");
      const asset = equipped as Record<string, unknown>;
      const allowedSlots = ["hair", "headwear", "face-accessory", "neck", "upper-body", "lower-body", "dress", "underwear", "shoes", "socks", "gloves", "back", "other"];
      if (typeof asset.assetId !== "string" || typeof asset.slot !== "string" || !allowedSlots.includes(asset.slot)) throw new Error("equippedAssets 项缺少有效的 assetId 或 slot。");
      if (asset.enabled !== undefined && typeof asset.enabled !== "boolean") throw new Error("equippedAssets.enabled 必须是布尔值。");
      if (asset.materialVariant !== undefined && typeof asset.materialVariant !== "string") throw new Error("equippedAssets.materialVariant 必须是字符串。");
    }
    const materialWorkflow = item.materialWorkflow ?? (item.style === "realistic" ? "pbr-metallic-roughness" : "mtoon");
    if (materialWorkflow !== "pbr-metallic-roughness" && materialWorkflow !== "mtoon" && materialWorkflow !== "custom") {
      throw new Error("materialWorkflow 无效。");
    }
    if (item.exportSettings !== undefined) {
      if (!item.exportSettings || typeof item.exportSettings !== "object" || Array.isArray(item.exportSettings)) throw new Error("exportSettings 格式无效。");
      const settings = item.exportSettings as Record<string, unknown>;
      if (settings.format !== undefined && settings.format !== "vrm-1.0" && settings.format !== "glb") throw new Error("exportSettings.format 无效。");
      for (const key of ["includeExpressions", "includeSpringBones"]) {
        if (settings[key] !== undefined && typeof settings[key] !== "boolean") throw new Error(`exportSettings.${key} 必须是布尔值。`);
      }
    }
    return {
      ...item,
      variantId: item.variantId,
      style: item.style,
      bodyAssetId: item.bodyAssetId,
      morphValues,
      equippedAssets: item.equippedAssets as AvatarVariantRecipe["equippedAssets"],
      materialWorkflow,
    } as AvatarVariantRecipe;
  });
  if (value.sharedDesign !== undefined && (!value.sharedDesign || typeof value.sharedDesign !== "object" || Array.isArray(value.sharedDesign))) {
    throw new Error("sharedDesign 必须是对象。");
  }
  return {
    ...value,
    schemaVersion: "1.0.0",
    characterId: value.characterId,
    displayName: value.displayName,
    description: typeof value.description === "string" ? value.description : "",
    sharedDesign: value.sharedDesign as Record<string, unknown> | undefined,
    variants,
  } as AvatarRecipe;
}

export function valuesFromRecipe(recipe: AvatarRecipe): Record<AvatarStyle, Record<string, number>> {
  return {
    realistic: { ...(recipe.variants.find((item) => item.style === "realistic")?.morphValues ?? {}) },
    anime: { ...(recipe.variants.find((item) => item.style === "anime")?.morphValues ?? {}) },
  };
}
