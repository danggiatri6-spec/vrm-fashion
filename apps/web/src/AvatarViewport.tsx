import { useEffect, useRef, useState } from "react";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { VRMUtils, VRMLoaderPlugin, type VRM } from "@pixiv/three-vrm";

type Props = { onModelLoaded: (name: string) => void };

export default function AvatarViewport({ onModelLoaded }: Props) {
  const mountRef = useRef<HTMLDivElement>(null);
  const [message, setMessage] = useState("导入 VRM 或 GLB 文件开始预览");
  const sceneRef = useRef<THREE.Scene | null>(null);
  const rendererRef = useRef<THREE.WebGLRenderer | null>(null);
  const modelRef = useRef<THREE.Object3D | null>(null);
  const vrmRef = useRef<VRM | null>(null);
  const loaderRef = useRef<GLTFLoader | null>(null);
  const controlsRef = useRef<OrbitControls | null>(null);

  useEffect(() => {
    const mount = mountRef.current;
    if (!mount) return;
    const scene = new THREE.Scene();
    scene.background = new THREE.Color("#171a23");
    const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 100);
    camera.position.set(0, 1.35, 3.8);
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    mount.appendChild(renderer.domElement);

    scene.add(new THREE.HemisphereLight(0xffffff, 0x5b6070, 2.0));
    const key = new THREE.DirectionalLight(0xffffff, 2.5);
    key.position.set(2, 4, 3);
    scene.add(key);
    const fill = new THREE.DirectionalLight(0xb8c8ff, 0.8);
    fill.position.set(-3, 2, -2);
    scene.add(fill);
    const floor = new THREE.GridHelper(8, 32, 0x454b5b, 0x2b303b);
    floor.position.y = -0.02;
    scene.add(floor);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.target.set(0, 0.85, 0);
    controls.enableDamping = true;
    controls.dampingFactor = 0.07;
    controls.minDistance = 1.0;
    controls.maxDistance = 9;
    controls.maxPolarAngle = Math.PI * 0.92;

    const loader = new GLTFLoader();
    loader.register((parser) => new VRMLoaderPlugin(parser));
    sceneRef.current = scene;
    rendererRef.current = renderer;
    loaderRef.current = loader;
    controlsRef.current = controls;

    const resize = () => {
      const width = Math.max(1, mount.clientWidth);
      const height = Math.max(1, mount.clientHeight);
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
      renderer.setSize(width, height, false);
    };
    const observer = new ResizeObserver(resize);
    observer.observe(mount);
    resize();

    const clock = new THREE.Clock();
    let frame = 0;
    const animate = () => {
      frame = requestAnimationFrame(animate);
      vrmRef.current?.update(clock.getDelta());
      controls.update();
      renderer.render(scene, camera);
    };
    animate();

    return () => {
      cancelAnimationFrame(frame);
      observer.disconnect();
      controls.dispose();
      if (modelRef.current) {
        scene.remove(modelRef.current);
        modelRef.current = null;
      }
      vrmRef.current = null;
      renderer.dispose();
      mount.removeChild(renderer.domElement);
      sceneRef.current = null;
      rendererRef.current = null;
      loaderRef.current = null;
      controlsRef.current = null;
    };
  }, []);

  const loadFile = async (file: File) => {
    const loader = loaderRef.current;
    const scene = sceneRef.current;
    const controls = controlsRef.current;
    if (!loader || !scene || !controls) return;
    setMessage("正在加载模型…");
    const url = URL.createObjectURL(file);
    try {
      const gltf = await loader.loadAsync(url);
      const vrm = gltf.userData.vrm as VRM | undefined;
      if (vrm) {
        VRMUtils.removeUnnecessaryVertices(gltf.scene);
        VRMUtils.combineSkeletons(gltf.scene);
        vrm.scene.rotation.y = Math.PI;
      }
      const object = gltf.scene;
      const box = new THREE.Box3().setFromObject(object);
      const size = box.getSize(new THREE.Vector3());
      const center = box.getCenter(new THREE.Vector3());
      object.position.x -= center.x;
      object.position.z -= center.z;
      object.position.y -= box.min.y;
      object.scale.setScalar(1.65 / Math.max(size.y, 0.1));
      if (modelRef.current) scene.remove(modelRef.current);
      modelRef.current = object;
      vrmRef.current = vrm ?? null;
      scene.add(object);
      controls.target.set(0, 0.85, 0);
      controls.update();
      setMessage(vrm ? "VRM 模型已载入 · 可拖动旋转" : "GLB 模型已载入 · 可拖动旋转");
      onModelLoaded(file.name);
    } catch (error) {
      console.error(error);
      setMessage("加载失败：请确认文件是有效的 VRM 1.0 或 GLB");
    } finally {
      URL.revokeObjectURL(url);
    }
  };

  return (
    <section className="viewport">
      <div className="viewport-toolbar">
        <span className="eyebrow">3D VIEWPORT</span>
        <span className="viewport-message">{message}</span>
      </div>
      <div className="viewport-canvas" ref={mountRef} />
      <label className="import-button">
        导入 VRM / GLB
        <input type="file" accept=".vrm,.glb" onChange={(event) => {
          const file = event.target.files?.[0];
          if (file) void loadFile(file);
          event.currentTarget.value = "";
        }} />
      </label>
    </section>
  );
}
