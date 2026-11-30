import React, {useLayoutEffect, useRef} from "react";
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import * as THREE from "three";
import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";
import type {Scene} from "./types";

export const ModelScene: React.FC<{scene: Scene}> = ({scene}) => {
  const canvas = useRef<HTMLCanvasElement>(null);
  const draw = useRef<(time: number) => void>(() => {});
  const frame = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();
  const playback = scene.modelPlayback;
  const time = playback ? Math.min(playback.endMs, playback.startMs + frame * 1000 / fps) / 1000 : frame / fps;
  const currentTime = useRef(time);
  currentTime.current = time;

  useLayoutEffect(() => {
    const handle = delayRender("Loading 3D scene");
    let disposed = false;
    let release = () => {};
    const renderer = new THREE.WebGLRenderer({canvas: canvas.current!, antialias: true, preserveDrawingBuffer: true});
    renderer.setSize(width, height, false);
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
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
      root.add(new THREE.HemisphereLight(0xfff6df, 0x598494, 2.1));
      const light = new THREE.DirectionalLight(0xffedcb, 2.3);
      light.position.set(-3, 8, 6);
      root.add(light);
      const mixer = new THREE.AnimationMixer(root);
      for (const clip of gltf.animations) mixer.clipAction(clip).play();
      draw.current = (seconds) => {
        mixer.setTime(seconds);
        renderer.render(root, camera);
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
  }, [scene.asset, width, height]);
  useLayoutEffect(() => { draw.current(time); }, [time]);
  return <AbsoluteFill style={{background: "#132832", color: "#fff", fontFamily: "DejaVu Sans, sans-serif"}}>
    <canvas ref={canvas} style={{width: "100%", height: "100%"}}/>
    {scene.layout !== "full-bleed" && <div style={{position: "absolute", top: 44, left: 64, right: 64}}>
      <strong style={{background: "#132832ed", padding: "8px 16px", fontSize: 52}}>{scene.heading}</strong>
    </div>}
    {scene.layout !== "full-bleed" && scene.subheading && <div style={{position: "absolute", bottom: 40, left: 64, background: "#132832ed", padding: "10px 16px", fontSize: 32}}>{scene.subheading}</div>}
  </AbsoluteFill>;
};
