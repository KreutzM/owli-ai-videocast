import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {Vector3} from "three";
import {boardProjection, evaluateBoardMotion, normalState, postLabelBox} from "../src/board-motion-math.ts";

const manifest = JSON.parse(readFileSync(process.argv[2], "utf8"));
const near = (a, b, delta = 1e-8) => assert.ok(Math.abs(a - b) < delta, `${a} vs ${b}`);
const degrees = Math.PI / 180;
let planarSamples = 0;
let allMotions = 0;
let normalSamples = 0;
for (const scene of manifest.scenes) {
  for (const step of scene.mathBoard.steps) {
    const view = step.motionView;
    if (!view) continue;
    allMotions += 1;
    const sceneStart = scene.startMs;
    const first = Math.ceil((sceneStart + step.atMs) * 30 / 1000);
    const last = Math.ceil((sceneStart + view.endMs) * 30 / 1000);
    for (let frame = first; frame <= last; frame++) {
      const ms = frame * 1000 / 30 - sceneStart;
      const state = evaluateBoardMotion(view, step.atMs, ms);
      if (frame % 2 === 0) {
        const preview = evaluateBoardMotion(view, step.atMs, (frame / 2) * 1000 / 15 - sceneStart);
        assert.equal(preview.phase, state.phase);
        if (state.type === "rigid") assert.deepEqual(preview.rows, state.rows);
      }
      if (state.type === "construction") {
        const {distance, orthogonal} = normalState(state.feet, step.segments);
        for (const [i, line] of step.segments.entries()) {
          const start = new Vector3(...line.from);
          const axis = new Vector3(...line.to).sub(start).normalize();
          near(state.feet[i].clone().sub(start).cross(axis).length(), 0);
        }
        if (distance < 1e-8) assert.equal(orthogonal, false);
        else if (frame === last) assert.equal(orthogonal, true);
        else if (view.solutionDetail && state.phase < .999) assert.equal(orthogonal, false);
        normalSamples += 1;
        continue;
      }
      if (!view.postCallout) continue;
      const second = view.valueLabel === "q₂";
      const base = second ? 30 * degrees : 0;
      const q = state.value;
      const length = second ? .7 : 1;
      const joint = new Vector3(second ? Math.cos(base) : 0, second ? Math.sin(base) : 0, 0);
      const tcp = joint.clone().add(new Vector3(length * Math.cos(base + q), length * Math.sin(base + q), 0));
      near(state.planarAngle, base + q);
      near(state.rows[0][3], tcp.x);
      near(state.rows[1][3], tcp.y);
      near(state.rows[0][0], Math.cos(base + q));
      near(state.rows[1][0], Math.sin(base + q));
      assert.ok(view.showTarget);
      if (frame === last) near(q, (second ? 60 : 30) * degrees);

      // Every line endpoint, arc and projected local axis has clearance from the
      // constant label lane. A straight stroke between two cleared points stays clear.
      const box = postLabelBox(view.postCallout);
      const project = boardProjection(view.camera);
      const points = [new Vector3(), joint, tcp, new Vector3(tcp.x, 0, 0), new Vector3(0, tcp.y, 0)];
      for (let i = 0; i <= 24; i++) {
        const angle = base + q * i / 24;
        points.push(joint.clone().add(new Vector3(.42 * Math.cos(angle), .42 * Math.sin(angle), 0)));
      }
      for (let i = 0; i < 2; i++) {
        const angle = base + q + i * Math.PI / 2;
        points.push(tcp.clone().add(new Vector3(.29 * Math.cos(angle), .29 * Math.sin(angle), 0)));
      }
      assert.equal(view.postCallout, "left");
      for (const point of points) {
        const [x,y] = project(point);
        assert.ok(x > box.x + box.width + 32, `Label clearance: ${x} at ${scene.id}/${frame}`);
        assert.ok(x < 900 && y > 0 && y < 535, `Panel framing: ${x},${y} at ${scene.id}/${frame}`);
      }
      planarSamples += 1;
    }
  }
}
assert.ok(planarSamples > 1_000 && normalSamples > 900 && allMotions > 20);
console.log(`${planarSamples} planar motion/label frames, ${normalSamples} normal construction frames, ${allMotions} motion views checked against the shared clock`);
