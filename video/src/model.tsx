import React, {useLayoutEffect, useRef} from "react";
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import * as THREE from "three";
import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";
import type {Scene} from "./types";
import {modelPanels, modelViewportHeight, panelAspect} from "./model-panels";
import {PathComparisonPanel} from "./path-comparison";

export const ModelScene: React.FC<{scene: Scene; heightScale: number; panelSize?: {width:number;height:number}}> = ({scene, heightScale, panelSize}) => {
  const canvas = useRef<HTMLCanvasElement>(null);
  const labels = useRef<HTMLDivElement>(null);
  const draw = useRef<(time: number) => void>(() => {});
  const frame = useCurrentFrame();
  const {width:compositionWidth, height, fps} = useVideoConfig();
  const width=panelSize?.width??compositionWidth;
  const teaching = scene.layout === "teaching";
  const viewportTop = teaching && !panelSize ? "18%" : 0;
  const viewportHeight = panelSize?.height ?? (teaching ? modelViewportHeight(height, heightScale, Boolean(scene.pathComparison)) : Math.round(height * heightScale));
  const playback = scene.modelPlayback;
  const sceneTime = scene.mathBoard ? (frame+Math.ceil(scene.startMs*fps/1000))*1000/fps-scene.startMs : frame*1000/fps;
  const time = playback ? Math.min(playback.endMs, playback.startMs + frame * 1000 / fps) / 1000 : sceneTime / 1000;
  const currentTime = useRef(time);
  currentTime.current = time;

  useLayoutEffect(() => {
    const handle = delayRender("Loading 3D scene");
    let disposed = false;
    let release = () => {};
    const renderer = new THREE.WebGLRenderer({canvas: canvas.current!, antialias: true, preserveDrawingBuffer: true});
    // Lower-rate review exports use a smaller framebuffer, while the layout stays in composition pixels.
    if (fps < 24) renderer.setPixelRatio(2 / 3);
    renderer.setSize(width, viewportHeight, false);
    renderer.setClearColor(0x132832);
    new GLTFLoader().load(staticFile(scene.asset!), (gltf) => {
      const root = gltf.scene;
      release = () => {
        root.traverse((object) => {
          if (object instanceof THREE.Mesh || object instanceof THREE.Line) {
            object.geometry.dispose();
            for (const material of [object.material].flat()) material.dispose();
          }
        });
      };
      if (disposed) { release(); return; }
      root.traverse(object => {
        if (object instanceof THREE.Mesh && object.userData.lessonOverlay === true) {
          for (const material of [object.material].flat()) {
            material.depthTest = false;
            material.depthWrite = false;
          }
          object.renderOrder = 30;
        }
      });
      const mode = !teaching || gltf.cameras.length < 2 ? "single"
        : root.userData.panelLayout === "triple" ? "triple"
        : root.userData.splitView === true ? "split" : "inset";
      const boxes = modelPanels(width, viewportHeight, mode);
      const cameras = gltf.cameras.slice(0, boxes.length)
        .filter(camera => camera instanceof THREE.PerspectiveCamera);
      if (cameras.length !== boxes.length) {
        cancelRender(new Error("3D asset requires a perspective camera for every panel"));
        return;
      }
      if (mode === "split" || mode === "triple") {
        root.traverse(node => {
          const view = node.userData.view;
          const layer = mode === "split" ? ["left", "right"].indexOf(view) + 1 : Number(view);
          if (layer >= 1 && layer <= cameras.length) node.traverse(child => child.layers.set(layer));
        });
        cameras.forEach((camera, i) => camera.layers.enable(i + 1));
      }
      cameras.forEach((camera, i) => {
        camera.aspect = panelAspect(boxes[i]);
        camera.updateProjectionMatrix();
      });
      const anchors: {node: THREE.Object3D; element: HTMLSpanElement; panel?: number; halfWidth: number;
        halfHeight: number; required?: boolean; below?: boolean; screenOffset?: [number, number]}[] = [];
      root.traverse(node => {
        const label = node.userData.projectedLabel as
          {text?: string; color?: string; required?: boolean; below?: boolean; fontSize?: number;
            screenOffset?: [number, number]} | undefined;
        if (!label?.text || !labels.current) return;
        const element = document.createElement("span");
        element.textContent = label.text;
        Object.assign(element.style, {
          position: "absolute", padding: "2px 5px", borderRadius: "4px",
          color: label.color ?? "#F5FAFF", background: "#101e2be6",
          fontSize: (label.fontSize ?? 22) + "px", fontWeight: "700", whiteSpace: "nowrap",
        });
        labels.current.append(element);
        const anchor = {node, element, halfWidth: element.offsetWidth / 2 + 3,
          halfHeight: element.offsetHeight / 2 + 2, required: label.required, below: label.below, screenOffset: label.screenOffset};
        anchors.push(anchor);
        if (mode === "inset" && root.userData.detailLabels === true) {
          const detail = element.cloneNode(true) as HTMLSpanElement;
          labels.current.append(detail);
          anchors.push({...anchor, element: detail, panel: 1});
        }
      });
      anchors.sort((a, b) => Number(Boolean(b.required)) - Number(Boolean(a.required)));
      const advancedLabels = anchors.some(anchor => anchor.required);
      const disposeScene = release;
      release = () => {
        anchors.forEach(anchor => anchor.element.remove());
        disposeScene();
      };
      const scale = new THREE.Vector3(), point = new THREE.Vector3();
      const positionLabels = () => {
        const placed: {text: string; x: number; y: number; halfWidth: number; halfHeight: number}[] = [];
        for (const {node, element, panel, halfWidth, halfHeight, required, below, screenOffset} of anchors) {
          const index = panel ?? Math.max(0, boxes.findIndex((_, i) => node.layers.isEnabled(i + 1)));
          const view = cameras[index];
          const box = boxes[index];
          node.getWorldScale(scale);
          node.getWorldPosition(point).project(view);
          const inside = scale.lengthSq() > .1 && Math.abs(point.z) < 1
            && (required || (Math.abs(point.x) < .94 && Math.abs(point.y) < .92));
          if (!inside) {
            element.style.display = "none";
            continue;
          }
          const text = element.textContent ?? "";
          let x = box.x + box.width * (1 + point.x) / 2;
          const top = viewportHeight - box.y - box.height;
          let y = top + box.height * (1 - point.y) / 2;
          const pad = 4;
          if (required) {
            const [dx, dy] = screenOffset ?? [0, below ? 42 : -35];
            x = Math.max(box.x + halfWidth + pad, Math.min(box.x + box.width - halfWidth - pad, x + dx));
            y = Math.max(top + halfHeight + pad, Math.min(top + box.height - halfHeight - pad, y + dy));
          }
          const offsets = placed.some(p => p.text === text && Math.hypot(p.x-x, p.y-y) < 32)
            ? [] : advancedLabels ? [0, -32, 32, -64, 64] : [0, -28, 28, -56, 56];
          const verticalPadding = advancedLabels ? halfHeight + 3 : 13;
          const offset = offsets.find(shift => x - halfWidth >= box.x + 3 && x + halfWidth <= box.x + box.width - 3
            && y + shift > top + verticalPadding && y + shift < top + box.height - verticalPadding
            && placed.every(p => Math.abs(y + shift - p.y) >= (advancedLabels ? halfHeight + p.halfHeight : 27)
              || Math.abs(x - p.x) > halfWidth + p.halfWidth));
          element.style.display = offset === undefined ? "none" : "block";
          if (offset === undefined) continue;
          placed.push({text, x, y: y + offset, halfWidth, halfHeight});
          element.style.left = `${x}px`;
          element.style.top = `${y + offset}px`;
          element.style.transform = "translate(-50%, -50%)";
        }
      };
      const studio = root.userData.studioLight === true;
      root.add(new THREE.HemisphereLight(0xfff6df, 0x598494, studio ? 1.65 : 2.1));
      const light = new THREE.DirectionalLight(0xffedcb, studio ? 2.65 : 2.3);
      light.position.set(-3, 8, 6);
      root.add(light);
      if (studio) {
        const rim = new THREE.DirectionalLight(0x9edbff, 1.35);
        rim.position.set(1, 4, -5);
        root.add(rim);
      }
      const mixer = new THREE.AnimationMixer(root);
      for (const clip of gltf.animations) mixer.clipAction(clip).play();
      const renderPanel = (view: THREE.Camera, box: typeof boxes[number]) => {
        const {x, y, width, height, border} = box;
        const pad = border ? 2 : 0;
        if (border) {
          renderer.setClearColor(0x587487);
          renderer.setScissor(x, y, width, height);
          renderer.clear();
        }
        renderer.setViewport(x + pad, y + pad, width - 2 * pad, height - 2 * pad);
        renderer.setScissor(x + pad, y + pad, width - 2 * pad, height - 2 * pad);
        renderer.setClearColor(border ? 0x101e2b : 0x132832);
        renderer.render(root, view);
      };
      draw.current = (seconds) => {
        mixer.setTime(seconds);
        if (cameras.length === 1) {
          renderer.render(root, cameras[0]);
          positionLabels();
          return;
        }
        renderer.setScissorTest(false);
        renderer.setClearColor(0x132832);
        renderer.clear();
        renderer.setScissorTest(true);
        cameras.forEach((camera, i) => renderPanel(camera, boxes[i]));
        positionLabels();
      };
      draw.current(currentTime.current);
      continueRender(handle);
    }, undefined, (error) => { if (!disposed) cancelRender(error instanceof Error ? error : new Error(String(error))); });
    return () => {
      disposed = true;
      continueRender(handle);
      draw.current = () => {};
      release();
      renderer.dispose();
      renderer.forceContextLoss();
    };
  }, [scene.asset, teaching, width, viewportHeight, fps]);
  useLayoutEffect(() => { draw.current(time); }, [time]);
  return <AbsoluteFill style={{background: "#132832", color: "#fff", fontFamily: "DejaVu Sans, sans-serif"}}>
    <canvas ref={canvas} style={{position:"absolute", top: viewportTop,
      width: "100%", height: panelSize ? "100%" : teaching ? (scene.pathComparison ? "43%" : "66%") : "100%"}}/>
    <div ref={labels} style={{position:"absolute", top: viewportTop,
      width: "100%", height: viewportHeight, overflow: "hidden", pointerEvents: "none"}}/>
    {scene.pathComparison && <PathComparisonPanel paths={scene.pathComparison} timeMs={time * 1000}/>}
    {!teaching && scene.layout !== "full-bleed" && <div style={{position: "absolute", top: 44, left: 64, right: 64}}>
      <strong style={{background: "#132832ed", padding: "8px 16px", fontSize: 52}}>{scene.heading}</strong>
    </div>}
    {!teaching && scene.layout !== "full-bleed" && scene.subheading && <div style={{position: "absolute", bottom: 40, left: 64, background: "#132832ed", padding: "10px 16px", fontSize: 32}}>{scene.subheading}</div>}
  </AbsoluteFill>;
};
