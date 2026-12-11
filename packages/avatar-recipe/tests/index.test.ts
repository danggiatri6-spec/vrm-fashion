import { describe, expect, it } from "vitest";
import { createAvatarRecipe, parseAvatarRecipe, valuesFromRecipe } from "../src/index";

describe("Avatar Recipe", () => {
  it("keeps realistic and anime morph values isolated", () => {
    const recipe = createAvatarRecipe({
      realistic: { "face.eye-size": 0.2 },
      anime: { "face.eye-size": 0.8 },
    });
    const restored = valuesFromRecipe(parseAvatarRecipe(recipe));
    expect(restored.realistic["face.eye-size"]).toBe(0.2);
    expect(restored.anime["face.eye-size"]).toBe(0.8);
  });

  it("rejects unsupported schema versions", () => {
    expect(() => parseAvatarRecipe({ schemaVersion: "9.0.0" })).toThrow("不支持的 Avatar Recipe 版本");
  });

  it("rejects non-finite morph values", () => {
    const recipe = createAvatarRecipe({ realistic: {}, anime: {} });
    recipe.variants[0].morphValues.bad = Number.NaN;
    expect(() => parseAvatarRecipe(recipe)).toThrow("必须是有限数字");
  });

  it("rejects duplicate variant IDs", () => {
    const recipe = createAvatarRecipe({ realistic: {}, anime: {} });
    recipe.variants[1].variantId = recipe.variants[0].variantId;
    expect(() => parseAvatarRecipe(recipe)).toThrow("无效或重复");
  });
});
