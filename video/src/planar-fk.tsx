import React from "react";
import {useCurrentFrame, useVideoConfig} from "remotion";
import type {PlanarFKData} from "./types";

const hues = ["#FFC295", "#68DCE5"] as const;
const degrees = Math.PI / 180;
const number = new Intl.NumberFormat("de-DE", {minimumFractionDigits: 3, maximumFractionDigits: 3});
const angle = new Intl.NumberFormat("de-DE", {maximumFractionDigits: 1});
const format = (value: number) => number.format(Math.abs(value) < .0005 ? 0 : value);
type Point = [number, number];

const pointAt = (o: Point, length: number, theta: number): Point =>
  [o[0] + length * Math.cos(theta), o[1] - length * Math.sin(theta)];
const arc = (o: Point, length: number, from: number, to: number) => {
  const a = pointAt(o, length, from), b = pointAt(o, length, to);
  return `M ${a.join(" ")} A ${length} ${length} 0 0 ${to < from ? 1 : 0} ${b.join(" ")}`;
};

export const PlanarFK: React.FC<{diagram: PlanarFKData}> = ({diagram}) => {
  const {fps} = useVideoConfig();
  const ms = useCurrentFrame() * 1000 / fps;
  const {lengths, keyframes, steps} = diagram;
  const next = keyframes.findIndex(frame => frame.atMs > ms);
  const a = keyframes[next === -1 ? keyframes.length - 1 : Math.max(0, next - 1)];
  const b = next === -1 ? a : keyframes[next];
  const fraction = a === b ? 0 : (ms - a.atMs) / (b.atMs - a.atMs);
  const angles = a.qDeg.map((q, i) => q + fraction * (b.qDeg[i] - q));
  const [q1, q2] = angles.map(q => q * degrees);
  const directions = [q1, q1 + q2];
  const dx = directions.map((q, i) => lengths[i] * Math.cos(q));
  const dy = directions.map((q, i) => lengths[i] * Math.sin(q));
  const showX = ms >= steps.xMs, showY = ms >= steps.yMs, showSum = ms >= steps.sumMs;
  const origin: Point = [292, 487], unit = 240;
  const elbow = pointAt(origin, unit * lengths[0], q1);
  const end = pointAt(elbow, unit * lengths[1], q1 + q2);
  const links: [Point, Point][] = [[origin, elbow], [elbow, end]];
  const q2Label = pointAt(elbow, 104, q1 + q2 / 2);
  const components = [
    {axis: "x", fn: "cos", values: dx, visible: showX, y: 215},
    {axis: "y", fn: "sin", values: dy, visible: showY, y: 348},
  ];
  const line = (from: Point, to: Point, color: string, width: number, dash?: string) =>
    <line x1={from[0]} y1={from[1]} x2={to[0]} y2={to[1]} stroke={color} strokeWidth={width} strokeDasharray={dash}/>;
  return <svg viewBox="0 0 1760 560" style={{position: "absolute", top: "16%", left: "4%", width: "92%", height: "66%"}}
    fontFamily="DejaVu Sans, sans-serif" fill="#F5FAFF">
    <rect x="55" y="12" width="830" height="532" rx="25" fill="#101F2C" stroke="#2A485D" strokeWidth="2"/>
    <rect x="930" y="12" width="785" height="532" rx="25" fill="#101F2C" stroke="#2A485D" strokeWidth="2"/>
    {line([105, origin[1]], [837, origin[1]], "#8198A5", 3)}
    {line(origin, [origin[0], 51], "#8198A5", 3)}
    <text x="829" y="521" fontSize="30">x</text><text x="255" y="59" fontSize="30">y</text>
    {links.map(([from, to], i) => <g key={i}>
      {line(from, to, hues[i], 20)}
      <circle cx={from[0]} cy={from[1]} r="12" fill="#F5FAFF"/>
      <text x={(from[0] + to[0]) / 2 - (i === 0 ? 44 : 84) * Math.sin(directions[i])}
        y={(from[1] + to[1]) / 2 - (i === 0 ? 44 : 84) * Math.cos(directions[i])} fill={hues[i]}
        fontSize="33" textAnchor="middle">{i === 0 ? "L₁" : "L₂"}</text>
      {showX && line([from[0], from[1] + 30], [to[0], from[1] + 30], hues[i], 4, "11 8")}
      {showY && line([from[0] - 25, from[1]], [from[0] - 25, to[1]], hues[i], 4, "11 8")}
    </g>)}
    <circle cx={end[0]} cy={end[1]} r="13" fill="#F5FAFF" stroke="#68DCE5" strokeWidth="6"/>
    <text x={end[0] + 25} y={end[1] + 5} fontSize="31">TCP</text>
    {ms >= steps.q1Ms && <g>
      <path d={arc(origin, 100, 0, q1)} stroke={hues[0]} strokeWidth="4" fill="none"/>
      <text x={origin[0] + 108} y={origin[1] - 28} fill={hues[0]} fontSize="27">q₁</text>
    </g>}
    {ms >= steps.q2Ms && <g>
      {line(elbow, pointAt(elbow, 138, q1), "#B1BEC9", 3, "8 6")}
      <path d={arc(elbow, 77, q1, q1 + q2)} stroke={hues[1]} strokeWidth="4" fill="none"/>
      <text x={q2Label[0] + 4} y={q2Label[1] - 3} fill={hues[1]} fontSize="27">q₂</text>
    </g>}
    <text x="970" y="72" fontSize="37" fontWeight="700">
      <tspan fill={hues[0]}>q₁ = {angle.format(angles[0])}°</tspan>
      <tspan dx="28" fill={hues[1]}>q₂ = {angle.format(angles[1])}°</tspan>
    </text>
    <text x="970" y="122" fontSize="32">q₁ + q₂ = {angle.format(angles[0] + angles[1])}°</text>
    <text x="970" y="167" fontSize="28">
      <tspan fill={hues[0]}>L₁ = {format(lengths[0])} m</tspan>
      <tspan dx="28" fill={hues[1]}>L₂ = {format(lengths[1])} m</tspan>
    </text>
    {components.map(({axis, fn, values, visible, y}) => visible &&
      <g key={axis} fontSize="38">
        <text x="970" y={y}>
          {axis} = <tspan fill={hues[0]}>L₁ {fn} q₁</tspan> + <tspan fill={hues[1]}>L₂ {fn}(q₁+q₂)</tspan>
        </text>
        <text x="970" y={y + 52} fontSize="32">
          <tspan fill={hues[0]}>{format(values[0])}</tspan> + <tspan fill={hues[1]}>{format(values[1])}</tspan>
          {showSum && ` ≈ ${format(values[0] + values[1])}`} m
        </text>
      </g>)}
    {showSum && <text x="970" y="490" fontSize="31">TCP ≈ ({format(dx[0] + dx[1])} m, {format(dy[0] + dy[1])} m)</text>}
  </svg>;
};
