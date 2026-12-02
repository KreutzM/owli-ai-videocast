import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {evaluateBoardMotion} from "../src/board-motion-math.ts";

const manifest = JSON.parse(readFileSync(process.argv[2], "utf8"));
assert.equal(manifest.variant, "demonstrator");
const dot = (a,b) => a.reduce((s,v,i)=>s+v*b[i],0);
const near = (a,b) => assert.ok(Math.abs(a-b)<1e-8, `${a} vs ${b}`);
const compare = (actual,expected) => actual.flat().forEach((value,i)=>near(value,expected.flat()[i]));
const canonicalDh = (theta,d,a,alpha) => {
  const c=Math.cos(theta),s=Math.sin(theta),C=Math.cos(alpha),S=Math.sin(alpha);
  return [[c,-s*C,s*S,a*c],[s,c*C,-c*S,a*s],[0,S,C,d],[0,0,0,1]];
};

const [probe,dh,arm] = manifest.scenes;
const construction = dh.mathBoard.steps[0];
let count = 0;
for (const scene of [probe,dh,arm]) {
  for (const step of scene.mathBoard.steps) {
    const view=step.motionView;
    if (!view) continue;
    for (let i=0;i<=24;i++) {
      const ms=step.atMs+(view.endMs-step.atMs)*i/24;
      const sample=evaluateBoardMotion(view,step.atMs,ms);
      count++;
      if (sample.type==="construction") {
        assert.equal(step,construction);
        sample.feet.forEach((point,index)=>{
          const line=step.segments[index];
          const direction=line.to.map((v,j)=>v-line.from[j]);
          const diff=point.toArray().map((v,j)=>v-line.from[j]);
          near(dot(direction,direction)*dot(diff,diff)-dot(diff,direction)**2,0);
        });
        if(i===24) near(sample.distance,.65);
        continue;
      }
      const rotation=sample.rows.slice(0,3).map(row=>row.slice(0,3));
      rotation.forEach((r,j)=>rotation.forEach((q,k)=>near(dot(r,q),Number(j===k))));
      compare([sample.rows[3]],[[0,0,0,1]]);
      const v=sample.value;
      if(scene===probe) {
        const rotate=view.primitive.kind==="rotate";
        const theta=rotate?v:Math.PI/2, travel=rotate?0:v;
        const c=Math.cos(theta),s=Math.sin(theta);
        compare(sample.rows,[[c,-s,0,travel],[s,c,0,0],[0,0,1,0],[0,0,0,1]]);
        compare([sample.output.toArray()],[[c+view.probe.w*travel,s,0]]);
      } else if (scene===dh) {
        const idx=dh.mathBoard.steps.indexOf(step)-1;
        const spec=[35*Math.PI/180,.38,.65,65*Math.PI/180];
        compare(sample.rows,canonicalDh(...spec.map((n,j)=>j<idx?n:j===idx?v:0)));
      } else {
        const q1=Math.PI/6, angle=q1+v;
        const x=Math.cos(q1)+.7*Math.cos(angle), y=Math.sin(q1)+.7*Math.sin(angle);
        compare(sample.rows,[[Math.cos(angle),-Math.sin(angle),0,x],[Math.sin(angle),Math.cos(angle),0,y],[0,0,1,0],[0,0,0,1]]);
      }
    }
  }
}
console.log(`${count} numerische Render-Zwischenproben gegen unabhängige Formeln bestanden.`);
