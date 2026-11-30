import * as T from "three";
import {modelPanels, modelViewportHeight, panelAspect} from "../../../video/src/model-panels.ts";

// Conservative mesh-local bounds, projected after applying each animated transform.
function meshCorners(roots) {
  const meshes = new Map();
  for (const root of roots) root.traverse(mesh => {
    if ((!mesh.isMesh && !mesh.isLine) || meshes.has(mesh)) return;
    mesh.geometry.computeBoundingBox();
    const {min, max} = mesh.geometry.boundingBox;
    const corners = [];
    for (const x of [min.x, max.x]) for (const y of [min.y, max.y]) for (const z of [min.z, max.z]) {
      corners.push(new T.Vector3(x, y, z));
    }
    meshes.set(mesh, corners);
  });
  if (!meshes.size) throw new Error("Camera has no framing subjects");
  return meshes;
}

export function fitFraming(w, seconds, mode, comparison, subjects, keyTimes) {
  const boxes = modelPanels(1920, modelViewportHeight(1080, .84, comparison), mode);
  const cameras = w.scene.children.filter(object => object.isCamera);
  const checks = subjects.map(({roots, ...options}, i) => ({
    camera: cameras[i], aspect: panelAspect(boxes[i]), meshes: meshCorners(roots), ...options,
  }));
  const sampleTimes = [...new Set([0, ...keyTimes, ...w.tracks.flatMap(track => {
    if (!cameras.some(camera => track.name.startsWith(`${camera.name}.`))) return [];
    return Array.from(track.times);
  }), ...Array.from({length: Math.ceil(seconds * 4)}, (_, i) => i / 4)])]
    .filter(time => time <= seconds).sort((a, b) => a - b);
  const p = new T.Vector3(), scale = new T.Vector3();

  function measure() {
    const mixer = new T.AnimationMixer(w.scene);
    mixer.clipAction(new T.AnimationClip("framing", -1, w.tracks)).play();
    const state = checks.map(() => ({shift: -Infinity, maxX: 0, maxY: 0, minDepth: Infinity, frames: 0}));
    for (const time of sampleTimes) {
      mixer.setTime(time);
      w.scene.updateMatrixWorld(true);
      checks.forEach(({camera, aspect, meshes, margin}, i) => {
        const result = state[i];
        const tangent = Math.tan(T.MathUtils.degToRad(camera.fov) / 2);
        result.frames++;
        for (const [mesh, corners] of meshes) {
          mesh.getWorldScale(scale);
          if (Math.min(Math.abs(scale.x), Math.abs(scale.y), Math.abs(scale.z)) < .001) continue;
          for (const corner of corners) {
            p.copy(corner).applyMatrix4(mesh.matrixWorld).applyMatrix4(camera.matrixWorldInverse);
            const x = Math.abs(p.x) / (tangent * aspect), y = Math.abs(p.y) / tangent;
            result.shift = Math.max(result.shift, p.z + Math.max(x / margin, y / margin, .15));
            result.maxX = Math.max(result.maxX, x / Math.max(1e-8, -p.z));
            result.maxY = Math.max(result.maxY, y / Math.max(1e-8, -p.z));
            result.minDepth = Math.min(result.minDepth, -p.z);
          }
        }
      });
    }
    mixer.stopAllAction();
    return state;
  }

  const rotation = new T.Quaternion(), backward = new T.Vector3();
  function shiftCamera(camera, amount) {
    const position = w.tracks.find(track => track.name === `${camera.name}.position`);
    const quaternion = w.tracks.find(track => track.name === `${camera.name}.quaternion`);
    for (let i = 0; i < position.times.length; i++) {
      rotation.fromArray(quaternion.values, i * 4);
      backward.set(0, 0, amount).applyQuaternion(rotation);
      p.fromArray(position.values, i * 3).add(backward).toArray(position.values, i * 3);
    }
    camera.position.fromArray(position.values);
  }

  for (let pass = 0; pass < 3; pass++) {
    const measurements = measure();
    const commonShift = mode === "triple" ? Math.max(...measurements.map(state => state.shift)) : null;
    checks.forEach(({camera}, i) => {
      const shift = commonShift ?? measurements[i].shift;
      if (!Number.isFinite(shift)) throw new Error("No visible camera subjects");
      if (pass === 0 || shift > .002) shiftCamera(camera, shift + .025);
    });
  }
  return measure().map(({maxX, maxY, minDepth, frames}, i) => {
    const {kind, margin} = checks[i];
    if (maxX > margin + .01 || maxY > margin + .01 || minDepth < .12) {
      throw new Error(`${kind} framing exceeds its viewport (${maxX}, ${maxY}, depth ${minDepth})`);
    }
    return {kind, maxNdcX: maxX, maxNdcY: maxY, minDepth, samples: frames};
  });
}
