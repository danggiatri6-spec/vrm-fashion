import { useMemo, useRef, useState } from "react";
import AvatarViewport from "./AvatarViewport";
import SkinTextureEditor from "./SkinTextureEditor";
import {
  controlsForStyle,
  groupControls,
  type AvatarStyle,
  type EditorWorkspace,
} from "../../../packages/editor-model/src/index";
import {
  createAvatarRecipe,
  parseAvatarRecipe,
  valuesFromRecipe,
} from "../../../packages/avatar-recipe/src/index";

const STORAGE_KEY = "vrm-fashion.avatar-recipe.v1";
function readStoredRecipe() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? parseAvatarRecipe(JSON.parse(raw)) : null;
  } catch {
    return null;
  }
}

const workspaceItems: { id: EditorWorkspace | "skin" | "hair" | "clothing" | "library" | "export"; label: string }[] = [
  { id: "face", label: "捏脸" }, { id: "body", label: "身材" }, { id: "skin", label: "皮肤" },
  { id: "hair", label: "头发" }, { id: "clothing", label: "服装" }, { id: "library", label: "资源库" }, { id: "export", label: "导出" },
];

export default function App() {
  const [initialRecipe] = useState(readStoredRecipe);
  const [style, setStyle] = useState<AvatarStyle>(initialRecipe?.variants[0]?.style ?? "realistic");
  const [workspace, setWorkspace] = useState<(typeof workspaceItems)[number]["id"]>("face");
  const [valuesByStyle, setValuesByStyle] = useState<Record<AvatarStyle, Record<string, number>>>(() => initialRecipe ? valuesFromRecipe(initialRecipe) : { realistic: {}, anime: {} });
  const [modelName, setModelName] = useState("");
  const [displayName, setDisplayName] = useState(initialRecipe?.displayName ?? "新角色");
  const [notice, setNotice] = useState(initialRecipe ? "已从本地浏览器恢复上次保存的 Avatar Recipe。" : "参数会分别保存在写实和动漫变体中。模型变形仍需等待经过验证的 Morph Profile。");
  const fileInput = useRef<HTMLInputElement>(null);
  const values = valuesByStyle[style];

  const controls = useMemo(
    () => workspace === "face" || workspace === "body" ? controlsForStyle(style, workspace) : [],
    [style, workspace],
  );
  const groups = useMemo(() => groupControls(controls), [controls]);

  const saveProject = () => {
    try {
      const recipe = createAvatarRecipe(valuesByStyle, displayName.trim() || "新角色");
      localStorage.setItem(STORAGE_KEY, JSON.stringify(recipe, null, 2));
      setNotice("项目已保存到此浏览器的本地存储。建议同时导出 JSON 作为备份。");
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "保存失败。");
    }
  };

  const exportProject = () => {
    const recipe = createAvatarRecipe(valuesByStyle, displayName.trim() || "新角色");
    const blob = new Blob([JSON.stringify(recipe, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "vrm-fashion-avatar-recipe.json";
    anchor.click();
    URL.revokeObjectURL(url);
    setNotice("Avatar Recipe JSON 已导出。");
  };

  const importProject = async (file?: File) => {
    if (!file) return;
    try {
      const parsed = parseAvatarRecipe(JSON.parse(await file.text()));
      setValuesByStyle(valuesFromRecipe(parsed));
      setDisplayName(parsed.displayName);
      setStyle(parsed.variants[0].style);
      localStorage.setItem(STORAGE_KEY, JSON.stringify(parsed, null, 2));
      setNotice(`已导入项目：${parsed.displayName}。模型资产引用会保留，但当前不会自动下载或替换模型。`);
    } catch (error) {
      setNotice(error instanceof Error ? `导入失败：${error.message}` : "导入失败：文件无法读取。");
    }
    if (fileInput.current) fileInput.current.value = "";
  };

  const resetWorkspace = () => {
    setValuesByStyle((current) => {
      const next = { ...current, [style]: { ...current[style] } };
      for (const control of controls) delete next[style][control.id];
      return next;
    });
  };

  return (
    <main className="app-shell">
      <header className="topbar">
        <div className="brand-mark">VF</div>
        <div className="brand-copy"><strong>VRM FASHION</strong><span>AVATAR STUDIO · WEB EDITION</span></div>
        <div className="topbar-spacer" />
        <div className="project-status"><i /> 本地编辑项目</div>
        <input ref={fileInput} type="file" accept=".json,application/json" hidden onChange={(event) => void importProject(event.target.files?.[0])} />
        <button className="quiet-button" onClick={() => fileInput.current?.click()}>导入项目</button>
        <button className="quiet-button" onClick={exportProject}>导出 JSON</button>
        <button className="quiet-button" onClick={saveProject}>保存项目</button>
      </header>

      <div className="stylebar">
        <div><span className="eyebrow">CHARACTER WORKFLOW</span><h1>角色创作工作室</h1></div>
        <div className="style-switch" role="group" aria-label="角色风格">
          <button className={style === "realistic" ? "selected" : ""} onClick={() => setStyle("realistic")}>写实 Realistic</button>
          <button className={style === "anime" ? "selected" : ""} onClick={() => setStyle("anime")}>动漫 Anime</button>
        </div>
      </div>

      <div className="workspace-tabs">
        {workspaceItems.map((item) => <button key={item.id} className={workspace === item.id ? "active" : ""} onClick={() => setWorkspace(item.id)}>{item.label}</button>)}
      </div>

      <div className="editor-layout">
        <aside className="control-panel">
          <div className="panel-heading">
            <div><span className="eyebrow">{workspace.toUpperCase()} EDITOR</span><h2>{workspaceItems.find((item) => item.id === workspace)?.label}</h2></div>
            {(workspace === "face" || workspace === "body") && <button className="text-button" onClick={resetWorkspace}>重置</button>}
          </div>
          <label className="slider-control project-name">
            <span>角色名称</span>
            <input type="text" value={displayName} maxLength={80} onChange={(event) => setDisplayName(event.target.value)} />
          </label>
          {(workspace === "face" || workspace === "body") ? (
            <>
              <div className="info-note">{notice}</div>
              {[...groups.entries()].map(([group, items]) => (
                <section className="control-group" key={group}>
                  <h3>{items[0]?.group.split(".").slice(1).join(" · ").toUpperCase()}</h3>
                  {items.map((control) => {
                    const value = values[control.id] ?? control.defaultValue;
                    return <label className="slider-control" key={control.id}>
                      <span>{control.label}</span><output>{value.toFixed(2)}</output>
                      <input type="range" min={control.min} max={control.max} step={control.step} value={value}
                        onChange={(event) => setValuesByStyle((current) => ({ ...current, [style]: { ...current[style], [control.id]: Number(event.target.value) } }))} />
                    </label>;
                  })}
                </section>
              ))}
            </>
          ) : workspace === "skin" ? <div className="empty-workspace skin-workspace-help">
            <span className="empty-icon">◈</span>
            <h3>UV 皮肤贴图检查</h3>
            <p>在中间工作区导入 BaseColor 和对应 UV Profile 的区域遮罩。可以逐区检查遮罩边界，并导出带叠加色的检查预览。</p>
          </div> : <div className="empty-workspace">
            <span className="empty-icon">{workspace === "hair" ? "⌁" : workspace === "clothing" ? "◇" : workspace === "library" ? "▦" : "⇧"}</span>
            <h3>{workspaceItems.find((item) => item.id === workspace)?.label}模块</h3>
            <p>此工作区已纳入产品结构，具体资产编辑、资源导入和导出功能将在后续阶段实现。</p>
          </div>}
        </aside>

        <section className="center-panel">
          {workspace === "skin" ? <SkinTextureEditor /> : <>
            <AvatarViewport onModelLoaded={setModelName} />
            <div className="model-footer"><span>{modelName || "未载入角色模型"}</span><span>{style === "realistic" ? "PBR · 写实风格" : "MToon · 动漫风格"}</span></div>
          </>}
        </section>

        <aside className="inspector-panel">
          <span className="eyebrow">AVATAR INSPECTOR</span><h2>角色信息</h2>
          <div className="inspector-card"><span className="muted-label">当前风格</span><strong>{style === "realistic" ? "写实 Realistic" : "动漫 Anime"}</strong></div>
          <div className="inspector-card"><span className="muted-label">当前模型</span><strong className="truncate">{modelName || "尚未导入"}</strong></div>
          <div className="inspector-card"><span className="muted-label">本风格参数</span><strong>{Object.keys(values).length} 项已调整</strong></div>
          <div className="inspector-card"><span className="muted-label">另一风格参数</span><strong>{Object.keys(valuesByStyle[style === "realistic" ? "anime" : "realistic"]).length} 项已调整</strong></div>
          <div className="inspector-card"><span className="muted-label">变形配置</span><strong className="warning-text">待绑定模型 Profile</strong></div>
          <div className="inspector-help"><strong>项目数据</strong><p>角色参数保存在 Avatar Recipe v1.0.0 中。当前保存不包含模型二进制文件。</p></div>
        </aside>
      </div>
      <footer className="app-footer"><span>VRM Fashion Studio · Development Preview</span><span>模型文件仅在当前浏览器会话中载入</span></footer>
    </main>
  );
}
