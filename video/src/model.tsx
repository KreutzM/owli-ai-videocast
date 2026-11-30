import React, {useLayoutEffect, useRef} from "react";
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import * as THREE from "three";
import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";
import type {Scene} from "./types";

// Plan view (URDF XY) using one common physical scale, no exaggerated curve.
// The numeric label reports the maximum *3D* distance to the finite LIN segment.
const PathComparison: React.FC<{paths: NonNullable<Scene["pathComparison"]>}> = ({paths}) => {
  const keys = ["ptp", "lin", "circ"] as const;
  const colors = ["#F5FAFF", "#68DCE5", "#FFC979"];
  const start = paths.lin[0], end = paths.lin[paths.lin.length - 1];
  const chord = end.map((v, i) => v - start[i]);
  const length2 = chord.reduce((sum, v) => sum + v*v, 0);
  const distance = (p: number[]) => {
    const t = Math.max(0, Math.min(1, p.reduce((sum, v, i) => sum + (v-start[i])*chord[i], 0)/length2));
    return Math.hypot(...p.map((v, i) => v - start[i] - t*chord[i]));
  };
  const all = keys.flatMap(k => paths[k]);
  // x on the vertical screen axis; y horizontal. Both axes have equal scale.
  const extentX = Math.max(...all.map(p => p[0])) - Math.min(...all.map(p => p[0]));
  const extentY = Math.max(...all.map(p => p[1])) - Math.min(...all.map(p => p[1]));
  const scale = Math.min(125/Math.max(extentX, 1e-6), 500/Math.max(extentY, 1e-6));
  const midX = (Math.max(...all.map(p => p[0]))+Math.min(...all.map(p => p[0])))/2;
  const midY = (Math.max(...all.map(p => p[1]))+Math.min(...all.map(p => p[1])))/2;
  const point = (p: number[]) => [290+(p[1]-midY)*scale, 106-(p[0]-midX)*scale];
  const points = (p: number[][]) => p.map(v => point(v).join(",")).join(" ");
  const a = point(start), b = point(end);
  return <div style={{position:"absolute", top:"61%", height:"23%", left:"3%", right:"3%", display:"flex", gap:16}}>
    {keys.map((key, index) => {
      const deviation = Math.max(...paths[key].map(distance))*1000;
      return <svg key={key} viewBox="0 0 580 235" style={{width:"33.33%", height:"100%", background:"#102632", borderRadius:8}}>
        <text x="20" y="28" fill={colors[index]} fontSize="27" fontWeight="bold">{key.toUpperCase()}</text>
        <text x="560" y="28" fill="#A5B7C7" fontSize="20" textAnchor="end">Draufsicht XY</text>
        <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke="#8195A1" strokeWidth="2" strokeDasharray="7 6"/>
        <polyline points={points(paths[key])} fill="none" stroke={colors[index]} strokeWidth="5" strokeLinejoin="round"/>
        <circle cx={a[0]} cy={a[1]} r="6" fill="#F5FAFF"/>
        <circle cx={b[0]} cy={b[1]} r="6" fill="#FFC979"/>
        <line x1="20" y1="191" x2={20+.1*scale} y2="191" stroke="#A5B7C7" strokeWidth="3"/>
        <text x="20" y="216" fill="#A5B7C7" fontSize="18">100 mm</text>
        <text x="560" y="216" textAnchor="end" fill="#F5FAFF" fontSize="22">Max. 3D-Abstand: {deviation < .01 ? "< 0,01" : deviation.toFixed(1).replace(".", ",")} mm</text>
      </svg>;
    })}
  </div>;
};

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
      const mainWidth = detail ? Math.round(width * .66) : width;
      camera.aspect = mainWidth / viewportHeight;
      camera.updateProjectionMatrix();
      const detailBox = {
        x: Math.round(width * .661), y: Math.round(viewportHeight * .115),
        width: Math.round(width * .299), height: Math.round(viewportHeight * .77),
      };
      if (detail) {
        detail.aspect = detailBox.width / detailBox.height;
        detail.updateProjectionMatrix();
      }
      root.add(new THREE.HemisphereLight(0xfff6df, 0x598494, 2.1));
      const light = new THREE.DirectionalLight(0xffedcb, 2.3);
      light.position.set(-3, 8, 6);
      root.add(light);
      const mixer = new THREE.AnimationMixer(root);
      for (const clip of gltf.animations) mixer.clipAction(clip).play();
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
        renderer.setViewport(0, 0, mainWidth, viewportHeight);
        renderer.setScissor(0, 0, mainWidth, viewportHeight);
        renderer.render(root, camera);
        renderer.setClearColor(0x587487);
        renderer.setScissor(detailBox.x, detailBox.y, detailBox.width, detailBox.height);
        renderer.clear();
        const {x, y, width, height} = detailBox;
        renderer.setViewport(x + 2, y + 2, width - 4, height - 4);
        renderer.setScissor(x + 2, y + 2, width - 4, height - 4);
        renderer.setClearColor(0x101e2b);
        renderer.render(root, detail);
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
    {scene.pathComparison && <PathComparison paths={scene.pathComparison}/>}
    {!teaching && scene.layout !== "full-bleed" && <div style={{position: "absolute", top: 44, left: 64, right: 64}}>
      <strong style={{background: "#132832ed", padding: "8px 16px", fontSize: 52}}>{scene.heading}</strong>
    </div>}
    {!teaching && scene.layout !== "full-bleed" && scene.subheading && <div style={{position: "absolute", bottom: 40, left: 64, background: "#132832ed", padding: "10px 16px", fontSize: 32}}>{scene.subheading}</div>}
  </AbsoluteFill>;
};
