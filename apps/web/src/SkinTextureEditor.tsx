import { useEffect, useMemo, useRef, useState } from "react";

const REGIONS = [
  { id: "face", label: "脸部" },
  { id: "neck", label: "颈部" },
  { id: "torso", label: "躯干" },
  { id: "arms", label: "手臂" },
  { id: "hands", label: "手部" },
  { id: "legs", label: "腿部" },
  { id: "feet", label: "脚部" },
] as const;

type RegionId = (typeof REGIONS)[number]["id"];

function loadImage(file: File): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const url = URL.createObjectURL(file);
    const image = new Image();
    image.onload = () => {
      URL.revokeObjectURL(url);
      resolve(image);
    };
    image.onerror = () => {
      URL.revokeObjectURL(url);
      reject(new Error(`无法读取图片：${file.name}`));
    };
    image.src = url;
  });
}

export default function SkinTextureEditor() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [texture, setTexture] = useState<File | null>(null);
  const [masks, setMasks] = useState<Partial<Record<RegionId, File>>>({});
  const [activeRegion, setActiveRegion] = useState<RegionId>("face");
  const [opacity, setOpacity] = useState(48);
  const [showMask, setShowMask] = useState(true);
  const [message, setMessage] = useState("请导入一张皮肤 BaseColor 贴图。");
  const [dimensions, setDimensions] = useState("");

  const activeMask = masks[activeRegion] ?? null;
  const loadedRegions = useMemo(() => REGIONS.filter((region) => masks[region.id]), [masks]);

  useEffect(() => {
    let cancelled = false;
    const render = async () => {
      const canvas = canvasRef.current;
      if (!canvas || !texture) {
        if (canvas) {
          const context = canvas.getContext("2d");
          context?.clearRect(0, 0, canvas.width, canvas.height);
        }
        setDimensions("");
        setMessage("请导入一张皮肤 BaseColor 贴图。");
        return;
      }
      try {
        const baseImage = await loadImage(texture);
        if (cancelled) return;
        const width = baseImage.naturalWidth;
        const height = baseImage.naturalHeight;
        if (!width || !height || width * height > 16_777_216) {
          setMessage("贴图尺寸无效或超过 4096 × 4096 的预览限制。");
          return;
        }
        canvas.width = width;
        canvas.height = height;
        const context = canvas.getContext("2d", { willReadFrequently: true });
        if (!context) throw new Error("浏览器无法创建 2D Canvas。");
        context.drawImage(baseImage, 0, 0);
        setDimensions(`${width} × ${height}`);

        if (showMask && activeMask) {
          const maskImage = await loadImage(activeMask);
          if (cancelled) return;
          if (maskImage.naturalWidth !== width || maskImage.naturalHeight !== height) {
            setMessage(`遮罩尺寸 ${maskImage.naturalWidth} × ${maskImage.naturalHeight} 与 BaseColor 不一致，未叠加。`);
            return;
          }
          const maskCanvas = document.createElement("canvas");
          maskCanvas.width = width;
          maskCanvas.height = height;
          const maskContext = maskCanvas.getContext("2d", { willReadFrequently: true });
          if (!maskContext) throw new Error("无法读取遮罩像素。");
          maskContext.drawImage(maskImage, 0, 0);
          const maskPixels = maskContext.getImageData(0, 0, width, height).data;
          const overlay = context.createImageData(width, height);
          const alphaScale = opacity / 100;
          for (let i = 0; i < maskPixels.length; i += 4) {
            const luminance = (maskPixels[i] * 0.2126 + maskPixels[i + 1] * 0.7152 + maskPixels[i + 2] * 0.0722) / 255;
            overlay.data[i] = 126;
            overlay.data[i + 1] = 93;
            overlay.data[i + 2] = 230;
            overlay.data[i + 3] = Math.round(luminance * alphaScale * 255);
          }
          context.putImageData(overlay, 0, 0);
          setMessage(`正在预览「${REGIONS.find((item) => item.id === activeRegion)?.label}」遮罩；紫色区域代表非零权重。`);
        } else {
          setMessage(activeMask ? "遮罩已载入，当前隐藏叠加层。" : "BaseColor 已载入；为当前区域导入对应的灰度 PNG 遮罩。");
        }
      } catch (error) {
        if (!cancelled) setMessage(error instanceof Error ? error.message : "贴图预览失败。");
      }
    };
    void render();
    return () => { cancelled = true; };
  }, [texture, activeMask, activeRegion, opacity, showMask]);

  const downloadPreview = () => {
    const canvas = canvasRef.current;
    if (!canvas || !texture) return;
    canvas.toBlob((blob) => {
      if (!blob) {
        setMessage("无法生成预览 PNG。");
        return;
      }
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = "vrm-fashion-uv-mask-preview.png";
      anchor.click();
      URL.revokeObjectURL(url);
    }, "image/png");
  };

  return (
    <div className="skin-editor">
      <div className="skin-editor-heading">
        <div><span className="eyebrow">UV TEXTURE WORKSPACE</span><h3>皮肤贴图与区域遮罩</h3></div>
        <span className="skin-local-badge">本地处理</span>
      </div>
      <div className="skin-upload-row">
        <label className="skin-file-button">导入 BaseColor<input type="file" accept="image/png,image/jpeg,image/webp" onChange={(event) => setTexture(event.target.files?.[0] ?? null)} /></label>
        <label className="skin-file-button secondary">导入「{REGIONS.find((item) => item.id === activeRegion)?.label}」遮罩<input type="file" accept="image/png" onChange={(event) => {
          const file = event.target.files?.[0];
          if (file) setMasks((current) => ({ ...current, [activeRegion]: file }));
          event.currentTarget.value = "";
        }} /></label>
      </div>
      <div className="skin-region-list" role="group" aria-label="UV语义区域">
        {REGIONS.map((region) => <button key={region.id} className={activeRegion === region.id ? "active" : ""} onClick={() => setActiveRegion(region.id)}>
          {region.label}<small>{masks[region.id] ? "已载入" : "未载入"}</small>
        </button>)}
      </div>
      <div className="skin-preview-toolbar">
        <span>{texture?.name ?? "未选择贴图"}{dimensions ? ` · ${dimensions}` : ""}</span>
        <label><input type="checkbox" checked={showMask} onChange={(event) => setShowMask(event.target.checked)} />显示遮罩</label>
      </div>
      <div className="skin-canvas-wrap">
        <canvas ref={canvasRef} aria-label="皮肤 BaseColor 与 UV 区域遮罩叠加预览" />
        {!texture && <div className="skin-canvas-empty">导入 BaseColor 贴图以开始检查</div>}
      </div>
      <label className="skin-opacity-control"><span>遮罩显示强度</span><output>{opacity}%</output><input type="range" min="10" max="100" step="1" value={opacity} onChange={(event) => setOpacity(Number(event.target.value))} /></label>
      <div className="skin-editor-actions">
        <span>{loadedRegions.length}/7 个区域遮罩已载入</span>
        <button disabled={!texture} onClick={downloadPreview}>导出当前预览 PNG</button>
      </div>
      <div className="skin-editor-message">{message}</div>
      <div className="skin-editor-warning">
        当前是 2D UV 贴图检查器。它不会自动识别人体部位、修复 UV 接缝或修改原始 BaseColor；遮罩必须来自同一 UV Profile 且尺寸一致。导出的图片包含预览叠加层，不是可直接用于 Avatar 的皮肤贴图。
      </div>
    </div>
  );
}
