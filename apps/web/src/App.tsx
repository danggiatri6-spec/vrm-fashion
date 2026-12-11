import { useMemo, useState } from "react";
import AvatarViewport from "./AvatarViewport";
import {
  controlsForStyle,
  groupControls,
  type AvatarStyle,
  type EditorWorkspace,
} from "../../../packages/editor-model/src/index";

const workspaceItems: { id: EditorWorkspace | "skin" | "hair" | "clothing" | "library" | "export"; label: string }[] = [
  { id: "face", label: "捏脸" },
  { id: "body", label: "身材" },
  { id: "skin", label: "皮肤" },
  { id: "hair", label: "头发" },
  { id: "clothing", label: "服装" },
  { id: "library", label: "资源库" },
  { id: "export", label: "导出" },
];

export default function App() {
  const [style, setStyle] = useState<AvatarStyle>("realistic");
  const [workspace, setWorkspace] = useState<(typeof workspaceItems)[number]["id"]>("face");
  const [values, setValues] = useState<Record<string, number>>({});
  const [modelName, setModelName] = useState("");
  const [notice, setNotice] = useState("请先导入模型。当前控制项用于编辑参数原型，尚未绑定经过验证的模型变形配置。");

  const controls = useMemo(
    () => workspace === "face" || workspace === "body" ? controlsForStyle(style, workspace) : [],
    [style, workspace],
  );
  const groups = useMemo(() => groupControls(controls), [controls]);

  const resetWorkspace = () => {
    const next = { ...values };
    for (const control of controls) delete next[control.id];
    setValues(next);
  };

  return (
    <main className="app-shell">
      <header className="topbar">
        <div className="brand-mark">VF</div>
        <div className="brand-copy">
          <strong>VRM FASHION</strong>
          <span>AVATAR STUDIO · WEB EDITION</span>
        </div>
        <div className="topbar-spacer" />
        <div className="project-status"><i /> 本地编辑项目</div>
        <button className="quiet-button" onClick={() => setNotice("项目保存功能正在开发；目前参数只保存在当前页面状态中。")}>保存项目</button>
      </header>

      <div className="stylebar">
        <div>
          <span className="eyebrow">CHARACTER WORKFLOW</span>
          <h1>角色创作工作室</h1>
        </div>
        <div className="style-switch" role="group" aria-label="角色风格">
          <button className={style === "realistic" ? "selected" : ""} onClick={() => setStyle("realistic")}>写实 Realistic</button>
          <button className={style === "anime" ? "selected" : ""} onClick={() => setStyle("anime")}>动漫 Anime</button>
        </div>
      </div>

      <div className="workspace-tabs">
        {workspaceItems.map((item) => (
          <button key={item.id} className={workspace === item.id ? "active" : ""} onClick={() => setWorkspace(item.id)}>
            {item.label}
          </button>
        ))}
      </div>

      <div className="editor-layout">
        <aside className="control-panel">
          <div className="panel-heading">
            <div>
              <span className="eyebrow">{workspace.toUpperCase()} EDITOR</span>
              <h2>{workspaceItems.find((item) => item.id === workspace)?.label}</h2>
            </div>
            {(workspace === "face" || workspace === "body") && <button className="text-button" onClick={resetWorkspace}>重置</button>}
          </div>

          {(workspace === "face" || workspace === "body") ? (
            <>
              <div className="info-note">{notice}</div>
              {[...groups.entries()].map(([group, items]) => (
                <section className="control-group" key={group}>
                  <h3>{items[0]?.group.split(".").slice(1).join(" · ").toUpperCase()}</h3>
                  {items.map((control) => {
                    const value = values[control.id] ?? control.defaultValue;
                    return (
                      <label className="slider-control" key={control.id}>
                        <span>{control.label}</span>
                        <output>{value.toFixed(2)}</output>
                        <input
                          type="range"
                          min={control.min}
                          max={control.max}
                          step={control.step}
                          value={value}
                          onChange={(event) => setValues((current) => ({ ...current, [control.id]: Number(event.target.value) }))}
                        />
                      </label>
                    );
                  })}
                </section>
              ))}
            </>
          ) : (
            <div className="empty-workspace">
              <span className="empty-icon">{workspace === "skin" ? "◈" : workspace === "hair" ? "⌁" : workspace === "clothing" ? "◇" : workspace === "library" ? "▦" : "⇧"}</span>
              <h3>{workspaceItems.find((item) => item.id === workspace)?.label}模块</h3>
              <p>此工作区已纳入产品结构，具体资产编辑、资源导入和导出功能将在后续阶段实现。</p>
            </div>
          )}
        </aside>

        <section className="center-panel">
          <AvatarViewport onModelLoaded={setModelName} />
          <div className="model-footer">
            <span>{modelName || "未载入角色模型"}</span>
            <span>{style === "realistic" ? "PBR · 写实风格" : "MToon · 动漫风格"}</span>
          </div>
        </section>

        <aside className="inspector-panel">
          <span className="eyebrow">AVATAR INSPECTOR</span>
          <h2>角色信息</h2>
          <div className="inspector-card">
            <span className="muted-label">当前风格</span>
            <strong>{style === "realistic" ? "写实 Realistic" : "动漫 Anime"}</strong>
          </div>
          <div className="inspector-card">
            <span className="muted-label">当前模型</span>
            <strong className="truncate">{modelName || "尚未导入"}</strong>
          </div>
          <div className="inspector-card">
            <span className="muted-label">参数数量</span>
            <strong>{Object.keys(values).length} 项已调整</strong>
          </div>
          <div className="inspector-card">
            <span className="muted-label">变形配置</span>
            <strong className="warning-text">待绑定模型 Profile</strong>
          </div>
          <div className="inspector-help">
            <strong>下一步</strong>
            <p>为每个基础模型制作独立 Morph Profile，完成后这些控制项才会直接改变角色外形。</p>
          </div>
        </aside>
      </div>
      <footer className="app-footer">
        <span>VRM Fashion Studio · Development Preview</span>
        <span>模型文件仅在当前浏览器会话中载入</span>
      </footer>
    </main>
  );
}
