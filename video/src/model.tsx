import React, {useLayoutEffect, useRef} from "react";
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import * as THREE from "three";
import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";
import type {Scene} from "./types";
import {PathComparisonPanel} from "./path-comparison";

export const ModelScene: React.FC<{scene: Scene}> = ({scene}) => {
  const canvas = useRef<HTMLCanvasElement>(null);
  const draw = useRef<(time: number) => void>(() => {});
  const frame = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();
  const teaching = scene.layout === "teaching";
  const viewportHeight = teaching ? Math.round(height * (scene.pathComparison ? .43 : .66)) : height;
  const playback = scene.modelPlayback;
  const time = playback ? Math.min(playback.endMs, playback.startMs + frame * 1000 / fps) / 1000 : frame / fps;
  const currentTime = useRef(time);
  currentTime.current = time;

  useLayoutEffect(() => {
    const handle = delayRender("Loading 3D scene");
    let disposed = false;
    let release = () => {};
    const renderer = new THREE.WebGLRenderer({canvas: canvas.current!, antialias: true, preserveDrawingBuffer: true});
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
          return;
        }
        renderer.setScissorTest(false);
        renderer.setClearColor(0x132832);
        renderer.clear();
        renderer.setScissorTest(true);
        renderPanel(camera, mainBox, Boolean(split));
        renderPanel(detail, detailBox, true);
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
  }, [scene.asset, teaching, width, viewportHeight]);
  useLayoutEffect(() => { draw.current(time); }, [time]);
  return <AbsoluteFill style={{background: "#132832", color: "#fff", fontFamily: "DejaVu Sans, sans-serif"}}>
    <canvas ref={canvas} style={{position:"absolute", top: teaching ? "18%" : 0,
      width: "100%", height: teaching ? (scene.pathComparison ? "43%" : "66%") : "100%"}}/>
    {scene.pathComparison && <PathComparisonPanel paths={scene.pathComparison} timeMs={time * 1000}/>}
    {!teaching && scene.layout !== "full-bleed" && <div style={{position: "absolute", top: 44, left: 64, right: 64}}>
      <strong style={{background: "#132832ed", padding: "8px 16px", fontSize: 52}}>{scene.heading}</strong>
    </div>}
    {!teaching && scene.layout !== "full-bleed" && scene.subheading && <div style={{position: "absolute", bottom: 40, left: 64, background: "#132832ed", padding: "10px 16px", fontSize: 32}}>{scene.subheading}</div>}
  </AbsoluteFill>;
};
