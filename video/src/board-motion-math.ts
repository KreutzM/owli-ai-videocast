import {Matrix3, Matrix4, Vector3} from "three";
import type {BoardMotionView} from "./types";

const axis = (i: number) => new Vector3().setComponent(i,1);
const matrix = (rows: number[][]) => new Matrix4().fromArray(rows.flat()).transpose();

export function evaluateBoardMotion(view: BoardMotionView, startMs: number, ms: number) {
  const phase = Math.max(0, Math.min(1, (ms-startMs)/(view.endMs-startMs)));
  const progress = phase*phase*(3-2*phase);
  if (view.type==="construction") {
    const feet = view.from.map((point,i)=>new Vector3(...point).lerp(new Vector3(...view.to[i]),progress));
    return {type:"construction" as const, feet, phase, distance:feet[0].distanceTo(feet[1])};
  }
  const {kind,axis:dimension,base,amount,space,post} = view.primitive;
  const start = matrix(base);
  const value = amount*progress;
  const op = kind==="rotate"
    ? new Matrix4().makeRotationAxis(axis(dimension), value)
    : new Matrix4().makeTranslation(axis(dimension).multiplyScalar(value));
  const moving = space==="local" ? start.clone().multiply(op) : op.multiply(start);
  const final = post ? moving.clone().multiply(matrix(post)) : moving;
  const vector = view.probe && new Vector3(...view.probe.vector);
  const output = vector && (view.probe!.fixed
    ? vector.clone().applyMatrix4(final.clone().invert())
    : vector.clone().applyMatrix3(rotationBlock(final))
      .addScaledVector(new Vector3().setFromMatrixPosition(final),view.probe!.w));
  const entries = final.clone().transpose().toArray();
  return {type:"rigid" as const, start, moving, final, value, phase, output,
    rows: [0,4,8,12].map(i=>entries.slice(i,i+4))};
}

function rotationBlock(mat: Matrix4) {
  // The upper-left rotation block applies to both points and free vectors.
  return new Matrix3().setFromMatrix4(mat);
}
