import React, {useLayoutEffect, useRef} from "react";
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import * as THREE from "three";
import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";
import type {Scene} from "./types";
import {PathComparisonPanel} from "./path-comparison";

export const ModelScene: React.FC<{scene: Scene; heightScale: number}> = ({scene, heightScale}) => {
  const canvas = useRef<HTMLCanvasElement>(null);
  const labels = useRef<HTMLDivElement>(null);
  const draw = useRef<(time: number) => void>(() => {});
  const frame = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();
  const teaching = scene.layout === "teaching";
  const viewportHeight = Math.round(height * heightScale * (teaching ? (scene.pathComparison ? .43 : .66) : 1));
  const playback = scene.modelPlayback;
  const time = playback ? Math.min(playback.endMs, playback.startMs + frame * 1000 / fps) / 1000 : frame / fps;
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
          if (object instanceof THREE.Mesh) {
            object.geometry.dispose();
            for (const material of [object.material].flat()) material.dispose();
          }
        });
      };
      if (disposed) { release(); return; }
      const camera = gltf.cameras[0];
      if (!(camera instanceof THREE.PerspectiveCamera)) {
        cancelRender(new Error("3D asset requires a perspective camera"));
        return;
      }
      const candidate = gltf.cameras[1];
      const detail = teaching && candidate instanceof THREE.PerspectiveCamera ? candidate : undefined;
      const split = detail && root.userData.splitView === true;
      const mainBox = split
        ? {x: Math.round(width * .04), y: Math.round(viewportHeight * .04),
            width: Math.round(width * .45), height: Math.round(viewportHeight * .92)}
        : {x: 0, y: 0, width: detail ? Math.round(width * .66) : width, height: viewportHeight};
      const detailBox = split ? {...mainBox, x: Math.round(width * .51)} : {
        x: Math.round(width * .661), y: Math.round(viewportHeight * .115),
        width: Math.round(width * .299), height: Math.round(viewportHeight * .77),
      };
      if (split) {
        // Only the identified subject groups are view-specific. The floor and lights are shared.
        root.traverse((node) => {
          const view = node.userData.view;
          if (view === "left" || view === "right") {
            node.traverse(child => child.layers.set(view === "left" ? 1 : 2));
          }
        });
        camera.layers.enable(1);
        detail.layers.enable(2);
      }
      camera.aspect = (mainBox.width - (split ? 4 : 0)) / (mainBox.height - (split ? 4 : 0));
      camera.updateProjectionMatrix();
      if (detail) {
        detail.aspect = (detailBox.width - 4) / (detailBox.height - 4);
        detail.updateProjectionMatrix();
      }
      const anchors: {node: THREE.Object3D; element: HTMLSpanElement}[] = [];
      root.traverse(node => {
        const label = node.userData.projectedLabel as {text?: string; color?: string} | undefined;
        if (!label?.text || !labels.current) return;
        const element = document.createElement("span");
        element.textContent = label.text;
        Object.assign(element.style, {
          position: "absolute", padding: "2px 5px", borderRadius: "4px",
          color: label.color ?? "#F5FAFF", background: "#101e2be6",
          fontSize: "22px", fontWeight: "700", whiteSpace: "nowrap",
        });
        labels.current.append(element);
        anchors.push({node, element});
      });
      const disposeScene = release;
      release = () => {
        anchors.forEach(anchor => anchor.element.remove());
        disposeScene();
      };
      const scale = new THREE.Vector3(), point = new THREE.Vector3();
      const positionLabels = () => {
        const placed: {text: string; x: number; y: number; halfWidth: number}[] = [];
        for (const {node, element} of anchors) {
          const onRight = split && node.layers.isEnabled(2);
          const view = onRight ? detail : camera;
          const box = onRight ? detailBox : mainBox;
          node.getWorldScale(scale);
          node.getWorldPosition(point).project(view ?? camera);
          const inside = scale.lengthSq() > .1 && Math.abs(point.x) < .94
            && Math.abs(point.y) < .92 && Math.abs(point.z) < 1;
          if (!inside) {
            element.style.display = "none";
            continue;
          }
          const text = element.textContent ?? "";
          const halfWidth = text.length * 6 + 7;
          const x = box.x + box.width * (1 + point.x) / 2;
          const top = viewportHeight - box.y - box.height;
          const y = top + box.height * (1 - point.y) / 2;
          const offsets = placed.some(p => p.text === text && Math.hypot(p.x-x, p.y-y) < 32)
            ? [] : [0, -28, 28, -56, 56];
          const offset = offsets.find(shift => y + shift > top + 13 && y + shift < top + box.height - 13
            && placed.every(p => Math.abs(y + shift - p.y) >= 27 || Math.abs(x - p.x) > halfWidth + p.halfWidth));
          element.style.display = offset === undefined ? "none" : "block";
          if (offset === undefined) continue;
          placed.push({text, x, y: y + offset, halfWidth});
          element.style.left = `${x}px`;
          element.style.top = `${y + offset}px`;
          element.style.transform = "translate(-50%, -50%)";
        }
      };
      root.add(new THREE.HemisphereLight(0xfff6df, 0x598494, 2.1));
      const light = new THREE.DirectionalLight(0xffedcb, 2.3);
      light.position.set(-3, 8, 6);
      root.add(light);
      const mixer = new THREE.AnimationMixer(root);
      for (const clip of gltf.animations) mixer.clipAction(clip).play();
      const renderPanel = (view: THREE.Camera, box: typeof mainBox, border: boolean) => {
        const {x, y, width, height} = box;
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
        if (!detail) {
          renderer.render(root, camera);
          positionLabels();
          return;
        }
        renderer.setScissorTest(false);
        renderer.setClearColor(0x132832);
        renderer.clear();
        renderer.setScissorTest(true);
        renderPanel(camera, mainBox, Boolean(split));
        renderPanel(detail, detailBox, true);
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
    <canvas ref={canvas} style={{position:"absolute", top: teaching ? "18%" : 0,
      width: "100%", height: teaching ? (scene.pathComparison ? "43%" : "66%") : "100%"}}/>
    <div ref={labels} style={{position:"absolute", top: teaching ? "18%" : 0,
      width: "100%", height: viewportHeight, overflow: "hidden", pointerEvents: "none"}}/>
    {scene.pathComparison && <PathComparisonPanel paths={scene.pathComparison} timeMs={time * 1000}/>}
    {!teaching && scene.layout !== "full-bleed" && <div style={{position: "absolute", top: 44, left: 64, right: 64}}>
      <strong style={{background: "#132832ed", padding: "8px 16px", fontSize: 52}}>{scene.heading}</strong>
    </div>}
    {!teaching && scene.layout !== "full-bleed" && scene.subheading && <div style={{position: "absolute", bottom: 40, left: 64, background: "#132832ed", padding: "10px 16px", fontSize: 32}}>{scene.subheading}</div>}
  </AbsoluteFill>;
};
