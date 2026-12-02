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

export function fitFraming(w, seconds, mode, comparison, subjects, keyTimes, size) {
  const boxes = modelPanels(size?.width??1920, size?.height??modelViewportHeight(1080, .84, comparison), mode);
  const cameras = w.scene.children.filter(object => object.isCamera);
  const checks = subjects.map(({roots, independentShots, ...options}, i) => {
    const camera = cameras[i];
    const shotStarts = independentShots
      ? Array.from(w.tracks.find(track => track.name === `${camera.name}.position`).times).slice(0, -1) : [0];
    return {camera, shotStarts, aspect: panelAspect(boxes[i]), meshes: meshCorners(roots), ...options};
  });
  const shotIndex = (starts, time) => starts.findLastIndex(start => start <= time);
  const sampleTimes = [...new Set([0, ...keyTimes, ...w.tracks.flatMap(track => {
    if (!cameras.some(camera => track.name.startsWith(`${camera.name}.`))) return [];
    return Array.from(track.times);
  }), ...Array.from({length: Math.ceil(seconds * 4)}, (_, i) => i / 4)])]
    .filter(time => time <= seconds).sort((a, b) => a - b);
  const p = new T.Vector3(), scale = new T.Vector3();

  function measure() {
    const mixer = new T.AnimationMixer(w.scene);
    mixer.clipAction(new T.AnimationClip("framing", -1, w.tracks)).play();
    const state = checks.map(({shotStarts}) => shotStarts.map(
      () => ({shift: -Infinity, maxX: 0, maxY: 0, minDepth: Infinity, frames: 0})));
    for (const time of sampleTimes) {
      mixer.setTime(time);
      w.scene.updateMatrixWorld(true);
      checks.forEach(({camera, aspect, meshes, margin, shotStarts}, i) => {
        const result = state[i][shotIndex(shotStarts, time)];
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
  function shiftCamera(camera, shotStarts, shifts) {
    const position = w.tracks.find(track => track.name === `${camera.name}.position`);
    const quaternion = w.tracks.find(track => track.name === `${camera.name}.quaternion`);
    for (let i = 0; i < position.times.length; i++) {
      rotation.fromArray(quaternion.values, i * 4);
      backward.set(0, 0, shifts[shotIndex(shotStarts,position.times[i])]).applyQuaternion(rotation);
      p.fromArray(position.values, i * 3).add(backward).toArray(position.values, i * 3);
    }
    camera.position.fromArray(position.values);
  }

  for (let pass = 0; pass < 3; pass++) {
    const measurements = measure();
    const commonShift = mode === "triple" ? Math.max(...measurements.map(state => state[0].shift)) : null;
    checks.forEach(({camera, shotStarts}, i) => {
      const shifts = measurements[i].map(state => {
        const shift = commonShift ?? state.shift;
        if (!Number.isFinite(shift)) throw new Error("No visible camera subjects");
        return pass === 0 || shift > .002 ? shift + .025 : 0;
      });
      shiftCamera(camera, shotStarts, shifts);
    });
  }
  return measure().map((shots, i) => {
    const maxX = Math.max(...shots.map(shot => shot.maxX));
    const maxY = Math.max(...shots.map(shot => shot.maxY));
    const minDepth = Math.min(...shots.map(shot => shot.minDepth));
    const frames = shots.reduce((count, shot) => count + shot.frames, 0);
    const {kind, margin} = checks[i];
    if (maxX > margin + .01 || maxY > margin + .01 || minDepth < .12) {
      throw new Error(`${kind} framing exceeds its viewport (${maxX}, ${maxY}, depth ${minDepth})`);
    }
    return {kind, maxNdcX: maxX, maxNdcY: maxY, minDepth, samples: frames};
  });
}
