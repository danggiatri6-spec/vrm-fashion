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

function luminance(r: number, g: number, b: number): number {
  return (r * 0.2126 + g * 0.7152 + b * 0.0722) / 255;
}

export default function SkinTextureEditor() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [texture, setTexture] = useState<File | null>(null);
  const [masks, setMasks] = useState<Partial<Record<RegionId, File>>>({});
  const [activeRegion, setActiveRegion] = useState<RegionId>("face");
  const [opacity, setOpacity] = useState(48);
  const [showMask, setShowMask] = useState(true);
  const [animePreview, setAnimePreview] = useState(false);
  const [levels, setLevels] = useState(6);
  const [saturation, setSaturation] = useState(110);
  const [contrast, setContrast] = useState(105);
  const [smoothing, setSmoothing] = useState(0.8);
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

        const needsMask = animePreview || (showMask && Boolean(activeMask));
        let maskPixels: Uint8ClampedArray | null = null;
        if (needsMask && activeMask) {
          const maskImage = await loadImage(activeMask);
          if (cancelled) return;
          if (maskImage.naturalWidth !== width || maskImage.naturalHeight !== height) {
            setMessage(`遮罩尺寸 ${maskImage.naturalWidth} × ${maskImage.naturalHeight} 与 BaseColor 不一致，未应用。`);
            return;
          }
          const maskCanvas = document.createElement("canvas");
          maskCanvas.width = width;
          maskCanvas.height = height;
          const maskContext = maskCanvas.getContext("2d", { willReadFrequently: true });
          if (!maskContext) throw new Error("无法读取遮罩像素。");
          maskContext.drawImage(maskImage, 0, 0);
          maskPixels = maskContext.getImageData(0, 0, width, height).data;
        } else if (animePreview) {
          setMessage("动漫风格预览需要先为当前区域导入对应的灰度 PNG 遮罩。");
          return;
        }

        if (animePreview && maskPixels) {
          const original = context.getImageData(0, 0, width, height);
          const sourceCanvas = document.createElement("canvas");
          sourceCanvas.width = width;
          sourceCanvas.height = height;
          const sourceContext = sourceCanvas.getContext("2d", { willReadFrequently: true });
          if (!sourceContext) throw new Error("无法创建风格转换缓冲区。");
          sourceContext.filter = smoothing > 0 ? `blur(${smoothing}px)` : "none";
          sourceContext.drawImage(baseImage, 0, 0);
          sourceContext.filter = "none";
          const styledSource = sourceContext.getImageData(0, 0, width, height);
          const output = context.createImageData(width, height);
          const step = 255 / Math.max(2, levels - 1);
          const saturationFactor = saturation / 100;
          const contrastFactor = contrast / 100;
          for (let i = 0; i < original.data.length; i += 4) {
            const influence = luminance(maskPixels[i], maskPixels[i + 1], maskPixels[i + 2]);
            if (influence <= 0) {
              output.data[i] = original.data[i];
              output.data[i + 1] = original.data[i + 1];
              output.data[i + 2] = original.data[i + 2];
              output.data[i + 3] = original.data[i + 3];
              continue;
            }
            const gray = luminance(styledSource.data[i], styledSource.data[i + 1], styledSource.data[i + 2]) * 255;
            for (let channel = 0; channel < 3; channel++) {
              let value = gray + (styledSource.data[i + channel] - gray) * saturationFactor;
              value = (value - 128) * contrastFactor + 128;
              value = Math.max(0, Math.min(255, value));
              value = Math.round(value / step) * step;
              output.data[i + channel] = Math.round(original.data[i + channel] * (1 - influence) + value * influence);
            }
            output.data[i + 3] = original.data[i + 3];
          }
          context.putImageData(output, 0, 0);
        }

        if (showMask && maskPixels) {
          const preview = context.getImageData(0, 0, width, height);
          const alphaScale = opacity / 100;
          for (let i = 0; i < maskPixels.length; i += 4) {
            const alpha = luminance(maskPixels[i], maskPixels[i + 1], maskPixels[i + 2]) * alphaScale;
            if (alpha <= 0) continue;
            preview.data[i] = Math.round(preview.data[i] * (1 - alpha) + 126 * alpha);
            preview.data[i + 1] = Math.round(preview.data[i + 1] * (1 - alpha) + 93 * alpha);
            preview.data[i + 2] = Math.round(preview.data[i + 2] * (1 - alpha) + 230 * alpha);
          }
          context.putImageData(preview, 0, 0);
        }

        const regionLabel = REGIONS.find((item) => item.id === activeRegion)?.label;
        if (animePreview) {
          setMessage(`「${regionLabel}」区域风格预览已生成。源贴图未修改；请检查边界与色阶。`);
        } else if (showMask && maskPixels) {
          setMessage(`正在预览「${regionLabel}」遮罩；紫色区域代表非零权重。`);
        } else {
          setMessage(activeMask ? "遮罩已载入，当前隐藏叠加层。" : "BaseColor 已载入；为当前区域导入对应的灰度 PNG 遮罩。");
        }
      } catch (error) {
        if (!cancelled) setMessage(error instanceof Error ? error.message : "贴图预览失败。");
      }
    };
    void render();
    return () => { cancelled = true; };
  }, [texture, activeMask, activeRegion, opacity, showMask, animePreview, levels, saturation, contrast, smoothing]);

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
      anchor.download = animePreview ? "vrm-fashion-anime-skin-preview.png" : "vrm-fashion-uv-mask-preview.png";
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
      <div className="skin-style-controls">
        <label className="skin-toggle"><input type="checkbox" checked={animePreview} onChange={(event) => setAnimePreview(event.target.checked)} />启用局部动漫风格预览</label>
        <div className="skin-style-grid">
          <label><span>色阶</span><output>{levels}</output><input type="range" min="3" max="12" step="1" value={levels} onChange={(event) => setLevels(Number(event.target.value))} disabled={!animePreview} /></label>
          <label><span>饱和度</span><output>{saturation}%</output><input type="range" min="50" max="160" step="5" value={saturation} onChange={(event) => setSaturation(Number(event.target.value))} disabled={!animePreview} /></label>
          <label><span>对比度</span><output>{contrast}%</output><input type="range" min="70" max="140" step="5" value={contrast} onChange={(event) => setContrast(Number(event.target.value))} disabled={!animePreview} /></label>
          <label><span>平滑</span><output>{smoothing.toFixed(1)}</output><input type="range" min="0" max="2" step="0.2" value={smoothing} onChange={(event) => setSmoothing(Number(event.target.value))} disabled={!animePreview} /></label>
        </div>
      </div>
      <div className="skin-preview-toolbar">
        <span>{texture?.name ?? "未选择贴图"}{dimensions ? ` · ${dimensions}` : ""}</span>
        <label><input type="checkbox" checked={showMask} onChange={(event) => setShowMask(event.target.checked)} />显示遮罩</label>
      </div>
      <div className="skin-canvas-wrap">
        <canvas ref={canvasRef} aria-label="皮肤 BaseColor、动漫风格与 UV 区域遮罩预览" />
        {!texture && <div className="skin-canvas-empty">导入 BaseColor 贴图以开始检查</div>}
      </div>
      <label className="skin-opacity-control"><span>遮罩显示强度</span><output>{opacity}%</output><input type="range" min="10" max="100" step="1" value={opacity} onChange={(event) => setOpacity(Number(event.target.value))} /></label>
      <div className="skin-editor-actions">
        <span>{loadedRegions.length}/7 个区域遮罩已载入</span>
        <button disabled={!texture} onClick={downloadPreview}>导出当前检查预览 PNG</button>
      </div>
      <div className="skin-editor-message">{message}</div>
      <div className="skin-editor-warning">
        动漫预览使用浏览器端平滑、饱和度/对比度调整和色阶量化，并按当前遮罩权重混合；它不是 AI 皮肤重绘，也不能从烘焙光照中恢复 Albedo。导出 PNG 是检查预览，可能含紫色遮罩叠加层，不是可直接用于 Avatar 的生产贴图。原始 BaseColor 文件始终不被覆盖。
      </div>
    </div>
  );
}
